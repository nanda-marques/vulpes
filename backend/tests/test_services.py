import cv2
import numpy as np
import pytest
from app.modules.intelligence import consolidate
from app.modules.message_analyzer import analyze_message
from app.modules.url_analyzer import analyze_url
from app.schemas.analysis import Finding
from app.services import analysis_service as svc
from app.services.uploads import InvalidUpload, validate_image


def codes(findings):
    return {f.code for f in findings}


# --- Link Shield ---------------------------------------------------------
def test_url_ip_punycode_and_subdomains():
    assert "ip_host" in codes(analyze_url("http://192.168.0.1/login"))
    assert "punycode" in codes(analyze_url("https://xn--pypal-4ve.com/"))
    assert "many_subdomains" in codes(analyze_url("https://a.b.c.d.example.com/"))


def test_url_without_scheme_is_normalized():
    result = svc.run_url("www.banco-seguro.com/login")
    assert result.metadata["host"] == "www.banco-seguro.com"
    assert "sensitive_terms" in {f.code for f in result.findings}


def test_url_without_evidence_is_low_not_critical():
    result = svc.run_url("https://example.com/")
    assert result.risk_level == "low"


def test_invalid_url_is_inconclusive():
    assert svc.run_url("javascript:alert(1)").risk_level == "inconclusive"


# --- Message Shield ------------------------------------------------------
def test_message_categories():
    found = codes(analyze_message(
        "URGENTE! Sua conta será bloqueada. Informe a senha. Você ganhou um prêmio. Sou do suporte do Nubank. "
        "Faça um Pix. Não conte a ninguém."))
    assert {"urgency", "threat", "credential_request", "too_good_offer", "institution_impersonation",
            "payment_request", "emotional_manipulation"} <= found


def test_message_with_link_runs_link_shield_statically():
    found = codes(analyze_message("Veja http://bit.ly/abc para validar"))
    assert {"message_contains_link", "shortener", "no_https"} <= found


def test_benign_message_is_inconclusive():
    assert svc.run_message("Oi, tudo bem? Vamos almoçar amanhã?").risk_level == "inconclusive"


def test_scam_message_is_high_or_critical():
    result = svc.run_message("URGENTE: informe sua senha e o código de verificação agora mesmo ou sua conta será bloqueada")
    assert result.risk_level in {"high", "critical"}
    assert result.recommendations and result.explanation


# --- Fraud Intelligence --------------------------------------------------
def test_consolidation_does_not_count_same_indicator_twice():
    f = Finding(code="urgency", title="U", description="d", severity="medium", source="a")
    once = consolidate("message", [f])
    thrice = consolidate("message", [f, f.model_copy(), f.model_copy()])
    assert once.risk_score == thrice.risk_score
    assert len(thrice.findings) == 1


def test_consolidation_levels():
    def f(code, sev):
        return Finding(code=code, title=code, description="d", severity=sev, source="t")
    assert consolidate("x", [f("a", "low")]).risk_level == "low"
    assert consolidate("x", [f("a", "medium"), f("b", "low")]).risk_level == "moderate"
    assert consolidate("x", [f("a", "high"), f("b", "medium")]).risk_level == "high"
    assert consolidate("x", [f("a", "high"), f("b", "high"), f("c", "medium")]).risk_level == "critical"


# --- QR Shield / Image Shield -------------------------------------------
def test_qr_url_flow(make_qr):
    result = svc.run_qr(make_qr("http://bit.ly/volupes-login"))
    assert result.content_type == "qr_code"
    assert result.metadata["qr_payload_type"] == "url"
    assert result.metadata["destination_host"] == "bit.ly"
    assert {"shortener", "no_https"} <= {f.code for f in result.findings}
    assert result.risk_level in {"moderate", "high", "critical"}


def test_qr_pix_flow_does_not_validate_beneficiary(make_qr):
    result = svc.run_qr(make_qr("000201010212"))
    assert result.metadata["qr_payload_type"] == "pix_emv"
    assert any("não valida" in r for r in result.recommendations)


def test_qr_text_is_forwarded_to_message_shield(make_qr):
    result = svc.run_qr(make_qr("Informe sua senha agora"))
    assert result.metadata["forwarded_to"] == "message_shield"
    assert "credential_request" in {f.code for f in result.findings}


def test_image_without_qr_is_inconclusive_with_clear_message():
    blank = np.full((200, 200, 3), 255, dtype=np.uint8)
    _, png = cv2.imencode(".png", blank)
    result = svc.run_image(png.tobytes())
    assert result.risk_level == "inconclusive"
    assert "Nenhum QR Code" in result.findings[0].title


@pytest.mark.parametrize("ext", [".png", ".jpg", ".webp"])
def test_image_formats_with_qr(make_qr, ext):
    result = svc.run_image(make_qr("https://example.com/ok", ext))
    assert result.metadata["decoded_content"] == "https://example.com/ok"
    assert result.metadata["forwarded_to"] == "link_shield"


def test_upload_validation():
    with pytest.raises(InvalidUpload) as exc:
        validate_image(b"")
    assert exc.value.status_code == 400
    with pytest.raises(InvalidUpload) as exc:
        validate_image(b"GIF89a...")
    assert exc.value.status_code == 415
    with pytest.raises(InvalidUpload) as exc:
        validate_image(b"\x89PNG\r\n\x1a\n" + b"0" * 100, max_bytes=50)
    assert exc.value.status_code == 413


def test_corrupted_png_is_rejected_with_422():
    with pytest.raises(InvalidUpload) as exc:
        svc.run_image(b"\x89PNG\r\n\x1a\n" + b"garbage")
    assert exc.value.status_code == 422
