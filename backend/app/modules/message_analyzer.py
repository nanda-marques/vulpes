import re
from app.schemas.analysis import Finding

PATTERNS = [
    (r"urgente|imediatamente|última chance|agora mesmo", "urgency", "Linguagem de urgência",
     "A mensagem pressiona por uma ação rápida.", "medium"),
    (r"pix|transferência|transferir|pagamento|depósito", "payment_request", "Solicitação financeira",
     "A mensagem menciona pagamento ou transferência; confirme a solicitação por outro canal.", "medium"),
    (r"senha|código de segurança|token|código sms|código de verificação", "credential_request",
     "Solicitação de credenciais ou códigos", "Não compartilhe senhas, tokens ou códigos de autenticação.", "high"),
    (r"troquei de número|número novo|meu celular quebrou", "identity_impersonation",
     "Possível troca de identidade", "Confirme a identidade por um contato já conhecido.", "medium"),
    (r"conta será bloqueada|conta bloqueada|regularize sua conta", "account_threat",
     "Ameaça relacionada à conta", "Não use links recebidos; acesse o aplicativo oficial diretamente.", "medium"),
    (r"prêmio|ganhou|sorteio|brinde|renda garantida", "too_good_offer", "Oferta ou prêmio",
     "Desconfie de ofertas que exigem pagamento antecipado ou prometem retorno garantido.", "low"),
]

def analyze_message(text: str) -> list[Finding]:
    normalized = re.sub(r"\s+", " ", text.lower())
    findings = []
    for pattern, code, title, description, severity in PATTERNS:
        if re.search(pattern, normalized):
            findings.append(Finding(code=code, title=title, description=description,
                                    severity=severity, source="message_shield"))
    if not findings:
        findings.append(Finding(code="no_pattern_found", title="Nenhum padrão conhecido identificado",
                                description="As regras iniciais não encontraram padrões cadastrados. Isso não garante legitimidade.",
                                severity="info", source="message_shield"))
    return findings
