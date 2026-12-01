import re
import unicodedata
from app.modules.url_analyzer import analyze_url, normalize_url
from app.schemas.analysis import Finding

INSTITUTIONS = (r"banco|nubank|itau|bradesco|santander|caixa|receita federal|correios|detran|inss|gov\.br|"
                r"mercado livre|amazon|paypal|netflix|google|apple|microsoft|whatsapp|instagram|facebook")
CLAIMS = r"equipe|central|suporte|atendimento|seguranca|departamento|comunicado|notificacao|aviso|setor"

# (todos os padrões precisam casar, código, título, descrição, severidade). Texto sem acentos e em minúsculas.
RULES = [
    ([r"urgente|imediatamente|ultima chance|ultimo aviso|agora mesmo|nas proximas \d+ horas|expira hoje|prazo final"],
     "urgency", "Senso de urgência", "A mensagem pressiona por uma ação rápida, o que reduz o tempo para verificar.", "medium"),
    ([r"conta (sera |ficara )?(bloquead|suspens|cancelad)|bloqueio da (sua )?conta|regularize sua|nome negativad|"
      r"processo judicial|sob pena de|multa|sera preso|acao judicial"],
     "threat", "Ameaça ou consequência negativa", "A mensagem ameaça bloqueio, multa ou outras consequências para forçar uma reação.", "medium"),
    ([r"senha|codigo de seguranca|\btoken\b|codigo sms|codigo de verificacao|codigo de autenticacao|"
      r"codigo (que )?(recebeu|enviamos|enviado)|\bcvv\b|numero do cartao|dados do cartao|\b2fa\b"],
     "credential_request", "Solicitação de senhas ou códigos", "Não compartilhe senhas, tokens, dados de cartão ou códigos de autenticação.", "high"),
    ([r"\bpix\b|transferencia|transferir|pagamento|deposito|depositar|boleto|chave pix|taxa de (liberacao|desbloqueio)"],
     "payment_request", "Pedido de pagamento ou transferência", "A mensagem menciona pagamento, Pix ou transferência; confirme por outro canal.", "medium"),
    ([r"troquei de numero|numero novo|novo numero|meu celular quebrou|perdi meu celular|novo whatsapp"],
     "identity_impersonation", "Possível troca de identidade", "Golpistas fingem ser conhecidos com um número novo. Confirme por um contato já conhecido.", "medium"),
    ([rf"\b({INSTITUTIONS})\b", rf"\b({CLAIMS})\b"],
     "institution_impersonation", "Possível falso representante de instituição",
     "A mensagem cita uma empresa ou órgão conhecido em tom oficial. Verifique pelo app ou site oficial.", "medium"),
    ([r"premio|ganhou|sorteio|brinde|renda garantida|lucro garantido|retorno garantido|ganhos? garantidos?|"
      r"renda extra|dobrar (seu )?dinheiro|heranca"],
     "too_good_offer", "Promessa de prêmio ou ganho", "Desconfie de prêmios inesperados ou ganhos garantidos, sobretudo se exigirem pagamento antecipado.", "medium"),
    ([r"nao (conte|conta|fale)( a| pra| para)? (com )?ninguem|segredo|sigilo|desesperad|emergencia|hospital|acidente|sequestr|"
      r"me ajud[ae]|preciso muito|confie em mim|voce vai se arrepender"],
     "emotional_manipulation", "Manipulação emocional ou pedido de sigilo", "A mensagem explora medo, urgência emocional ou pede segredo para impedir que você verifique.", "medium"),
]

URL_RE = re.compile(r"(?:https?://|www\.)[^\s<>\"']+", re.IGNORECASE)


def _normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.lower())
    stripped = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", stripped)


def extract_urls(text: str, limit: int = 3) -> list[str]:
    urls = [match.group(0).rstrip(".,;:!?)]}") for match in URL_RE.finditer(text)]
    return list(dict.fromkeys(urls))[:limit]


def analyze_message(text: str) -> list[Finding]:
    """Heurísticas baseadas em regras. Links dentro da mensagem são analisados estaticamente (sem acesso)."""
    normalized = _normalize(text)
    findings: list[Finding] = []
    for patterns, code, title, description, severity in RULES:
        if all(re.search(p, normalized) for p in patterns):
            findings.append(Finding(code=code, title=title, description=description,
                                    severity=severity, source="message_shield"))
    urls = extract_urls(text)
    if urls:
        findings.append(Finding(code="message_contains_link", title="A mensagem contém link",
                                description="Não clique no link antes de verificar o remetente e o domínio. Os endereços foram analisados sem serem acessados.",
                                severity="low", source="message_shield"))
        for url in urls:
            findings.extend(f for f in analyze_url(normalize_url(url)) if f.code != "no_obvious_signal")
    if not findings:
        findings.append(Finding(code="no_pattern_found", title="Nenhum padrão conhecido identificado",
                                description="As regras atuais não encontraram padrões cadastrados nesta mensagem. Isso não garante legitimidade.",
                                severity="info", source="message_shield"))
    return findings
