from vulpes.models.analysis import Signal

def calculate_score(signals: list[Signal]) -> int:
    unique = {}
    for signal in signals:
        unique.setdefault(signal.code, signal)
    return min(100, sum(max(0, item.weight) for item in unique.values()))

def classify_score(score: int) -> str:
    if score < 25:
        return "Baixo"
    if score < 50:
        return "Atenção"
    if score < 75:
        return "Elevado"
    return "Muito alto"
