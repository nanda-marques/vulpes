from app.modules.url_analyzer import analyze_url
from app.modules.message_analyzer import analyze_message
from app.modules.intelligence import consolidate

def test_http_url_has_warning():
    findings = analyze_url("http://example.com/login")
    assert any(item.code == "no_https" for item in findings)

def test_message_detects_credential_request():
    findings = analyze_message("Informe sua senha e código de segurança imediatamente")
    codes = {item.code for item in findings}
    assert "credential_request" in codes
    assert "urgency" in codes

def test_empty_findings_are_inconclusive():
    result = consolidate("test", [])
    assert result.risk_level == "inconclusive"

def test_consolidation_returns_score_range():
    result = consolidate("message", analyze_message("Faça um Pix urgente agora"))
    assert 0 <= result.risk_score <= 100

def test_url_detects_credentials_before_host():
    findings = analyze_url("https://trusted.example@fraud.example/login")
    assert any(item.code == "userinfo" and item.severity == "high" for item in findings)


def test_url_detects_shortener_without_following_redirect():
    findings = analyze_url("https://bit.ly/example")
    assert any(item.code == "shortener" for item in findings)


def test_url_detects_non_standard_port():
    findings = analyze_url("https://example.com:8443/path")
    assert any(item.code == "unusual_port" for item in findings)


def test_url_rejects_non_http_scheme():
    findings = analyze_url("javascript:alert(1)")
    assert findings[0].code == "invalid_url"


def test_qr_decoder_classifies_url_and_analyzes_it():
    import cv2
    from app.modules.qr_analyzer import decode_qr

    encoder = cv2.QRCodeEncoder_create()
    image = encoder.encode("https://bit.ly/volupes-login")
    image = cv2.copyMakeBorder(image, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
    image = cv2.resize(image, None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST)
    ok, encoded = cv2.imencode(".png", image)
    assert ok
    value, findings, metadata = decode_qr(encoded.tobytes())
    codes = {item.code for item in findings}
    assert value == "https://bit.ly/volupes-login"
    assert metadata["qr_payload_type"] == "url"
    assert metadata["destination_host"] == "bit.ly"
    assert {"qr_contains_url", "shortener", "sensitive_terms"}.issubset(codes)


def test_qr_decoder_marks_pix_without_claiming_validation():
    import cv2
    from app.modules.qr_analyzer import decode_qr

    encoder = cv2.QRCodeEncoder_create()
    image = encoder.encode("000201010212")
    image = cv2.copyMakeBorder(image, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
    image = cv2.resize(image, None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST)
    ok, encoded = cv2.imencode(".png", image)
    assert ok
    value, findings, metadata = decode_qr(encoded.tobytes())
    assert value.startswith("000201")
    assert metadata["qr_payload_type"] == "pix_emv"
    pix_finding = next(item for item in findings if item.code == "pix_payload")
    assert "não valida" in pix_finding.description


def test_qr_decoder_rejects_invalid_image_bytes():
    from app.modules.qr_analyzer import decode_qr

    value, findings, metadata = decode_qr(b"not-an-image")
    assert value is None
    assert findings[0].code == "invalid_image"
    assert metadata["qr_payload_type"] is None


def test_qr_pix_recommendations_warn_about_beneficiary_validation():
    result = consolidate("qr_code", [
        __import__("app.schemas.analysis", fromlist=["Finding"]).Finding(
            code="pix_payload", title="Pix", description="Possível payload", severity="info", source="qr_shield"
        )
    ])
    assert any("beneficiário" in item for item in result.recommendations)
    assert any("não valida" in item for item in result.recommendations)
