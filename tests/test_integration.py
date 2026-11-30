from vulpes.engine.risk_engine import analyze

def test_combines_text_and_url_analysis():
    result = analyze(
        "URGENTE: pague a taxa de entrega via Pix para evitar bloqueio.",
        "https://bit.ly/entrega"
    )
    assert result.score > 0
    assert result.analyzed_text and result.analyzed_url
    assert result.signals and result.recommendations
