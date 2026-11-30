from vulpes.analyzers.text_analyzer import analyze_text

def test_detects_urgency_and_credentials():
    signals = analyze_text("URGENTE! Informe sua senha e código de verificação agora.")
    codes = {signal.code for signal in signals}
    assert "urgency" in codes
    assert "credential_request" in codes

def test_empty_text_returns_no_signals():
    assert analyze_text("   ") == []
