from vulpes.engine.scoring import calculate_score, classify_score
from vulpes.models.analysis import Signal

def test_score_is_capped_at_100():
    signals = [Signal(str(i), "x", "x", 40, "x") for i in range(4)]
    assert calculate_score(signals) == 100

def test_duplicate_signal_is_counted_once():
    signal = Signal("same", "x", "x", 20, "x")
    assert calculate_score([signal, signal]) == 20

def test_score_classification():
    assert classify_score(0) == "Baixo"
    assert classify_score(25) == "Atenção"
    assert classify_score(50) == "Elevado"
    assert classify_score(75) == "Muito alto"
