import ipaddress
import re
from urllib.parse import urlparse
from vulpes.models.analysis import Signal

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly", "rb.gy"}
SUSPICIOUS_TLDS = {".zip", ".mov", ".click", ".top", ".xyz"}

def analyze_url(value: str) -> list[Signal]:
    if not value or not value.strip():
        return []
    raw = value.strip()
    candidate = raw if "://" in raw else f"https://{raw}"
    try:
        parsed = urlparse(candidate)
        host = (parsed.hostname or "").lower().rstrip(".")
        if not host or " " in host:
            return [Signal("invalid_url", "URL inválida ou incompleta", "Não foi possível interpretar o endereço informado.", 10, "Estrutura da URL")]
    except ValueError:
        return [Signal("invalid_url", "URL inválida ou incompleta", "O endereço contém uma estrutura inválida.", 10, "Estrutura da URL")]

    signals = []
    def add(code, title, description, weight, category="Estrutura da URL"):
        signals.append(Signal(code, title, description, weight, category))

    try:
        ipaddress.ip_address(host)
        add("ip_host", "Endereço IP como domínio", "O endereço utiliza um IP diretamente como host.", 22)
    except ValueError:
        pass
    if host in SHORTENERS:
        add("shortener", "Link encurtado", "O destino real fica oculto atrás de um serviço de encurtamento.", 18)
    if "xn--" in host:
        add("punycode", "Domínio internacionalizado", "O domínio contém codificação Punycode, que pode ser usada em imitações visuais.", 22)
    if host.count(".") >= 3:
        add("many_subdomains", "Muitos subdomínios", "O endereço possui vários níveis de subdomínio; confira o domínio registrável.", 12)
    if re.search(r"@|%40", raw, flags=re.IGNORECASE):
        add("at_symbol", "Caractere @ na URL", "O caractere @ pode tornar a leitura do endereço enganosa.", 20)
    if any(host.endswith(tld) for tld in SUSPICIOUS_TLDS):
        add("uncommon_tld", "Extensão de domínio incomum", "A extensão do domínio merece verificação adicional.", 10)
    if parsed.scheme.lower() != "https":
        add("no_https", "Conexão sem HTTPS", "O endereço não utiliza HTTPS. Isso não prova fraude, mas reduz a proteção da conexão.", 8)
    if len(raw) > 100:
        add("long_url", "URL muito extensa", "Endereços muito longos podem dificultar a identificação do domínio real.", 8)
    return signals
