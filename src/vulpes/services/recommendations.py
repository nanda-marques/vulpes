from vulpes.models.analysis import Signal

BASE = [
    "Não clique em links nem baixe anexos enquanto não confirmar a origem.",
    "Não informe senhas, tokens ou códigos recebidos por SMS ou aplicativo.",
    "Confirme a solicitação por um canal oficial, acessado independentemente da mensagem.",
]

def build_recommendations(signals: list[Signal]) -> list[str]:
    if not signals:
        return [
            "Nenhum indicador conhecido foi identificado nesta análise.",
            "Isso não garante que a mensagem ou o endereço sejam legítimos.",
            "Confirme a origem por um canal oficial antes de compartilhar dados ou realizar pagamentos.",
        ]
    recommendations = list(BASE)
    codes = {signal.code for signal in signals}
    if {"shortener", "punycode", "ip_host"} & codes:
        recommendations.append("Evite acessar o endereço; procure o site oficial digitando o domínio no navegador.")
    if "payment_request" in codes:
        recommendations.append("Antes de pagar, confira beneficiário, valor e contexto da cobrança.")
    if "credential_request" in codes:
        recommendations.append("Nunca compartilhe códigos de autenticação ou senhas, mesmo com alguém que afirma ser do suporte.")
    return list(dict.fromkeys(recommendations))
