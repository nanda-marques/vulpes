from uuid import uuid4
from app.schemas.analysis import AnalysisResponse, Finding

def consolidate(content_type: str, findings: list[Finding], metadata: dict | None = None) -> AnalysisResponse:
    # Heurística inicial: usa a maior severidade, evitando somar achados correlacionados.
    weights = {"info": 0, "low": 10, "medium": 25, "high": 45}
    score = min(100, max((weights.get(item.severity, 0) for item in findings), default=0)
                + min(30, max(0, len(findings) - 1) * 5))
    if not findings:
        level = "inconclusive"
        summary = "Não foram encontrados indicadores suficientes para uma conclusão."
        recommendations = ["Verifique o conteúdo por canais oficiais antes de agir."]
    elif score >= 60:
        level = "high"
        summary = "Foram encontrados indicadores relevantes de possível fraude."
        recommendations = ["Não clique, não pague e não compartilhe dados.", "Confirme a solicitação por um canal oficial independente."]
    elif score >= 25:
        level = "attention"
        summary = "Foram encontrados sinais que merecem verificação adicional."
        recommendations = ["Não prossiga antes de confirmar a origem.", "Consulte o site ou aplicativo oficial digitando o endereço manualmente."]
    else:
        level = "low"
        summary = "Poucos indicadores suspeitos foram encontrados nesta análise."
        recommendations = ["A ausência de alertas não garante que o conteúdo seja seguro."]
    return AnalysisResponse(
        analysis_id=str(uuid4()), content_type=content_type, risk_level=level,
        risk_score=score, summary=summary, findings=findings,
        recommendations=recommendations, metadata=metadata or {}
    )
