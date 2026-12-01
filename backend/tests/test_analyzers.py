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
