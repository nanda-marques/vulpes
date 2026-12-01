import ipaddress
import re
from urllib.parse import urlsplit
from app.schemas.analysis import Finding

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly", "rebrand.ly", "ow.ly", "buff.ly"}
SUSPICIOUS_WORDS = {"login", "log-in", "signin", "verify", "verification", "secure", "security", "seguranca", "segurança", "update", "wallet", "pix", "payment", "senha", "password", "validar", "premio", "prêmio", "entrega", "rastreio", "fatura", "boleto", "pagamento", "confirmar", "token", "conta", "acesso", "banco"}
_SCHEME_RE = re.compile(r"^[a-z][a-z0-9+.-]*:(?!\d+$)", re.IGNORECASE)
_BARE_DOMAIN_RE = re.compile(r"^(www\.)?[\w-]+(\.[\w-]+)*\.[a-z]{2,}([:/?#]|$)", re.IGNORECASE)


def normalize_url(raw_url: str) -> str:
    """Adds https:// to scheme-less addresses such as 'www.site.com/login'. Pure string handling."""
    value = raw_url.strip()
    if "://" not in value and not _SCHEME_RE.match(value.split("/")[0]) and _BARE_DOMAIN_RE.match(value):
        return "https://" + value
    if value.lower().startswith("www."):
        return "https://" + value
    return value


def analyze_url(raw_url: str) -> list[Finding]:
    """Static URL inspection. It never resolves DNS or visits the destination."""
    findings: list[Finding] = []
    try:
        parsed = urlsplit(normalize_url(raw_url))
        if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
            return [Finding(code="invalid_url", title="Endereço inválido ou não suportado", description="O conteúdo não é uma URL HTTP ou HTTPS completa.", severity="medium", source="link_shield")]
        host = parsed.hostname.encode("idna").decode("ascii").lower().rstrip(".")
        if parsed.username is not None or parsed.password is not None:
            findings.append(Finding(code="userinfo", title="Credenciais embutidas na URL", description="Há informações antes do domínio que podem fazer um endereço parecer pertencer a outro site.", severity="high", source="link_shield"))
        is_ip = False
        try:
            ip = ipaddress.ip_address(host)
            is_ip = True
            severity = "high" if (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved) else "medium"
            findings.append(Finding(code="ip_host", title="Endereço IP utilizado como destino", description="O endereço usa um IP diretamente em vez de um nome de domínio. Confira a origem antes de continuar.", severity=severity, source="link_shield"))
        except ValueError:
            pass
        if host in SHORTENERS:
            findings.append(Finding(code="shortener", title="Encurtador de URL", description="O serviço oculta o destino final. A análise não segue redirecionamentos.", severity="medium", source="link_shield"))
        if "xn--" in host:
            findings.append(Finding(code="punycode", title="Domínio internacionalizado", description="O domínio usa codificação internacional. Isso pode ser legítimo, mas nomes visualmente parecidos merecem atenção.", severity="medium", source="link_shield"))
        if host.count(".") >= 4:
            findings.append(Finding(code="many_subdomains", title="Muitos níveis de subdomínio", description="O endereço contém vários níveis de subdomínio. Confira cuidadosamente qual é o domínio principal.", severity="medium", source="link_shield"))
        if not is_ip and (".." in host or len(host) > 253 or any(not label or len(label) > 63 for label in host.split("."))):
            findings.append(Finding(code="unusual_hostname", title="Estrutura incomum de domínio", description="O nome do host possui uma estrutura incomum e deve ser conferido com cuidado.", severity="medium", source="link_shield"))
        try:
            port = parsed.port
            if port is not None and port not in {80, 443}:
                findings.append(Finding(code="unusual_port", title="Porta não padrão", description=f"O endereço utiliza a porta {port}, diferente das portas web usuais.", severity="low", source="link_shield"))
        except ValueError:
            findings.append(Finding(code="invalid_port", title="Porta inválida", description="A URL contém uma porta inválida.", severity="medium", source="link_shield"))
        lowered = (host + "/" + parsed.path + "?" + parsed.query + "#" + parsed.fragment).lower()
        hits = sorted(word for word in SUSPICIOUS_WORDS if re.search(rf"(?<![a-z0-9]){re.escape(word)}(?![a-z0-9])", lowered))
        if hits:
            findings.append(Finding(code="sensitive_terms", title="Termos associados a ações sensíveis", description=f"Foram encontrados termos que merecem contexto: {', '.join(hits)}.", severity="low", source="link_shield"))
        if parsed.scheme.lower() == "http":
            findings.append(Finding(code="no_https", title="Conexão sem HTTPS", description="O endereço utiliza HTTP, sem proteção TLS na conexão. Isso não comprova fraude.", severity="medium", source="link_shield"))
        if not findings:
            findings.append(Finding(code="no_obvious_signal", title="Nenhum sinal heurístico evidente", description="A análise estática não encontrou os indicadores implementados. Isso não confirma que o destino seja legítimo ou seguro.", severity="info", source="link_shield"))
    except (ValueError, UnicodeError):
        findings.append(Finding(code="parse_error", title="Não foi possível interpretar a URL", description="O endereço não pôde ser interpretado com segurança.", severity="medium", source="link_shield"))
    return findings
