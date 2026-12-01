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
    if content_type == "qr_code":
        recommendations = [
            "Não abra o endereço nem informe dados pessoais antes de confirmar o domínio por um canal oficial.",
            "Se o QR Code solicitar pagamento, confira o nome do beneficiário e o valor no aplicativo do banco antes de confirmar.",
            "A ausência de alertas não garante que o conteúdo seja seguro.",
        ]
        if any(item.code == "shortener" for item in findings):
            recommendations.insert(0, "Evite prosseguir por links encurtados; procure o endereço oficial digitando-o diretamente no navegador.")
        if any(item.code == "pix_payload" for item in findings):
            recommendations = [
                "Antes de pagar, confira no aplicativo do banco o nome/CPF ou CNPJ do beneficiário e o valor.",
                "Não confirme a transação se os dados exibidos forem diferentes do esperado.",
                "A decodificação do QR Code não valida a cobrança nem o recebedor.",
            ]

    return AnalysisResponse(
        analysis_id=str(uuid4()), content_type=content_type, risk_level=level,
        risk_score=score, summary=summary, findings=findings,
        recommendations=recommendations, metadata=metadata or {}
    )
