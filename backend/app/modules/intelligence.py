"""Fraud Intelligence: consolida os achados dos detectores em uma resposta padronizada."""
from uuid import uuid4
from app.schemas.analysis import AnalysisResponse, Finding

# Pesos por severidade. Cada indicador (code) é contabilizado uma única vez.
WEIGHTS = {"info": 0, "low": 8, "medium": 18, "high": 35}
SEVERITY_ORDER = {"high": 0, "medium": 1, "low": 2, "info": 3}

# Achados que indicam que a análise não conseguiu produzir evidências (não são sinais de risco).
NON_EVIDENCE_CODES = {"qr_not_found", "no_qr_found", "invalid_image", "no_pattern_found",
                      "invalid_url", "parse_error"}

LEVEL_LABELS = {"low": "baixo", "moderate": "moderado", "high": "alto", "critical": "crítico"}

LEVEL_SUMMARY = {
    "low": "Poucos indicadores de risco foram encontrados nesta análise.",
    "moderate": "Foram encontrados sinais que merecem verificação antes de qualquer ação.",
    "high": "Foram encontrados vários indicadores relevantes de possível fraude.",
    "critical": "Foram encontrados indicadores graves e combinados de possível fraude.",
}

LEVEL_RECOMMENDATIONS = {
    "low": ["A ausência de alertas não garante que o conteúdo seja seguro; confirme a origem em caso de dúvida."],
    "moderate": ["Não prossiga antes de confirmar a origem por um canal oficial.",
                 "Digite o endereço oficial manualmente no navegador em vez de usar links recebidos."],
    "high": ["Não clique, não pague e não compartilhe dados pessoais ou códigos.",
             "Confirme a solicitação por um canal oficial e independente."],
    "critical": ["Não interaja com este conteúdo: não clique, não pague e não responda.",
                 "Confirme por um canal oficial e, se já agiu, avise seu banco e troque senhas."],
}

CODE_RECOMMENDATIONS = {
    "shortener": "Evite links encurtados; procure o endereço oficial digitando-o diretamente no navegador.",
    "userinfo": "Ignore o texto antes do símbolo @ na URL: o destino real é o domínio depois dele.",
    "ip_host": "Desconfie de links que apontam para números IP em vez de nomes de sites conhecidos.",
    "punycode": "Compare letra a letra o domínio com o site oficial; caracteres parecidos podem enganar.",
    "no_https": "Evite informar dados em páginas sem HTTPS.",
    "credential_request": "Nunca informe senhas, tokens ou códigos de verificação a quem os solicitar por mensagem.",
    "payment_request": "Antes de qualquer pagamento ou Pix, confirme o pedido por ligação ou contato já conhecido.",
    "identity_impersonation": "Confirme a identidade por um contato já conhecido antes de atender o pedido.",
    "institution_impersonation": "Instituições legítimas não pedem dados sensíveis por mensagem; use o app ou site oficial.",
    "emotional_manipulation": "Golpistas exploram emoção e segredo; pare, respire e verifique com outra pessoa.",
    "pix_payload": "Antes de pagar, confira no aplicativo do banco o nome/CPF ou CNPJ do beneficiário e o valor.",
    "dangerous_scheme": "Não abra este conteúdo: ele usa um formato que pode executar ações no dispositivo.",
}

PIX_NOTE = "A decodificação do QR Code não valida a cobrança nem o recebedor."


def _dedupe(findings: list[Finding]) -> list[Finding]:
    """Mantém um único achado por indicador (o de maior severidade)."""
    best: dict[str, Finding] = {}
    for item in findings:
        current = best.get(item.code)
        if current is None or SEVERITY_ORDER[item.severity] < SEVERITY_ORDER[current.severity]:
            best[item.code] = item
    return sorted(best.values(), key=lambda f: SEVERITY_ORDER[f.severity])


def level_for(score: int) -> str:
    if score >= 70:
        return "critical"
    if score >= 45:
        return "high"
    if score >= 20:
        return "moderate"
    return "low"


def consolidate(content_type: str, findings: list[Finding], metadata: dict | None = None) -> AnalysisResponse:
    unique = _dedupe(findings)
    scoring = [f for f in unique if f.code not in NON_EVIDENCE_CODES and WEIGHTS[f.severity] > 0]
    score = min(100, sum(WEIGHTS[f.severity] for f in scoring))
    has_non_evidence = any(f.code in NON_EVIDENCE_CODES for f in unique)

    if not unique or (has_non_evidence and not scoring):
        level = "inconclusive"
        score = 0
        reason = next((f.description for f in unique if f.code in NON_EVIDENCE_CODES), None)
        summary = reason or "Não há evidências suficientes para uma conclusão."
        explanation = ("Nenhum indicador de risco pôde ser avaliado. Isso não significa que o conteúdo seja "
                       "seguro nem que seja fraudulento.")
        recommendations = ["Verifique o conteúdo por canais oficiais antes de agir."]
    else:
        level = level_for(score)
        summary = LEVEL_SUMMARY[level]
        if scoring:
            titles = "; ".join(f.title for f in scoring[:5])
            more = f" e mais {len(scoring) - 5}" if len(scoring) > 5 else ""
            explanation = (f"Classificação {LEVEL_LABELS[level]} com pontuação indicativa {score}/100, "
                           f"somando {len(scoring)} indicador(es) distinto(s): {titles}{more}.")
        else:
            explanation = ("Nenhum dos indicadores implementados foi encontrado. Isso não confirma que o "
                           "conteúdo seja legítimo.")
        recommendations = list(LEVEL_RECOMMENDATIONS[level])
        for item in unique:
            extra = CODE_RECOMMENDATIONS.get(item.code)
            if extra and extra not in recommendations:
                recommendations.append(extra)

    if any(f.code == "pix_payload" for f in unique):
        recommendations = [CODE_RECOMMENDATIONS["pix_payload"],
                           "Não confirme a transação se os dados exibidos forem diferentes do esperado.",
                           PIX_NOTE] + [r for r in recommendations if r not in CODE_RECOMMENDATIONS.values()
                                        and r not in LEVEL_RECOMMENDATIONS["low"]]
    if content_type in ("qr_code", "image") and level != "inconclusive":
        recommendations.append("Não abra o endereço do QR Code nem informe dados antes de confirmar o domínio.")

    return AnalysisResponse(
        analysis_id=str(uuid4()), content_type=content_type, risk_level=level, risk_score=score,
        summary=summary, explanation=explanation, findings=unique,
        recommendations=recommendations, metadata=metadata or {},
    )
