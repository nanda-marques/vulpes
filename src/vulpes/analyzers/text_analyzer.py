import re
from vulpes.models.analysis import Signal

PATTERNS = [
    ("urgency", "Linguagem de urgência", r"\b(urgente|imediatamente|agora|última chance|expira hoje)\b", "A mensagem tenta apressar uma decisão.", 18, "Pressão psicológica"),
    ("credential_request", "Solicitação de dados ou códigos", r"\b(senha|token|código de segurança|código de verificação|cvv|dados do cartão)\b", "Há referência a credenciais, códigos ou dados financeiros.", 28, "Coleta de dados"),
    ("payment_request", "Solicitação de pagamento", r"\b(pix|pagamento|transferência|boleto|taxa de entrega|taxa de liberação)\b", "A mensagem menciona pagamento ou transferência.", 18, "Solicitação financeira"),
    ("threat", "Ameaça de bloqueio ou penalidade", r"\b(bloquead[oa]|suspens[oa]|cancelad[oa]|multa|penalidade|regularize)\b", "A mensagem usa ameaça de bloqueio, cancelamento ou penalidade.", 20, "Intimidação"),
    ("prize", "Promessa de prêmio ou benefício", r"\b(prêmio|ganhou|ganhador|sorteio|resgate|benefício exclusivo)\b", "A mensagem promete prêmio ou benefício inesperado.", 16, "Promessa de vantagem"),
    ("impersonation", "Possível personificação de instituição", r"\b(banco|central de atendimento|receita federal|correios|transportadora|suporte oficial)\b", "A mensagem menciona uma instituição ou serviço que pode estar sendo personificado.", 8, "Possível personificação"),
]

def analyze_text(text: str) -> list[Signal]:
    if not text or not text.strip():
        return []
    normalized = re.sub(r"\s+", " ", text.lower())
    signals = []
    for code, title, pattern, description, weight, category in PATTERNS:
        if re.search(pattern, normalized, flags=re.IGNORECASE):
            signals.append(Signal(code, title, description, weight, category))
    return signals
