import ipaddress
from urllib.parse import urlsplit
from app.schemas.analysis import Finding

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly", "rebrand.ly"}
SUSPICIOUS_WORDS = {"login", "verify", "verification", "secure", "update", "wallet", "pix", "payment", "senha", "validar"}

def analyze_url(raw_url: str) -> list[Finding]:
    findings: list[Finding] = []
    value = raw_url.strip()
    try:
        parsed = urlsplit(value)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            return [Finding(code="invalid_url", title="Endereço inválido ou não suportado",
                            description="Informe uma URL HTTP ou HTTPS completa.", severity="medium", source="link_shield")]
        host = parsed.hostname.lower().rstrip(".")
        try:
            ipaddress.ip_address(host)
            findings.append(Finding(code="ip_host", title="Endereço IP utilizado como domínio",
                                    description="O endereço utiliza um IP diretamente; isso merece verificação contextual.",
                                    severity="medium", source="link_shield"))
        except ValueError:
            pass
        if host in SHORTENERS:
            findings.append(Finding(code="shortener", title="Encurtador de URL",
                                    description="O domínio é um serviço de encurtamento e oculta o destino final.",
                                    severity="medium", source="link_shield"))
        if host.startswith("xn--") or ".xn--" in host:
            findings.append(Finding(code="punycode", title="Domínio com codificação internacional",
                                    description="Domínios internacionalizados podem ser legítimos, mas também podem imitar outros nomes.",
                                    severity="medium", source="link_shield"))
        if host.count(".") >= 4:
            findings.append(Finding(code="many_subdomains", title="Muitos subdomínios",
                                    description="A URL possui vários níveis de subdomínio; verifique o domínio registrável.",
                                    severity="low", source="link_shield"))
        if parsed.username or parsed.password:
            findings.append(Finding(code="userinfo", title="Credenciais embutidas na URL",
                                    description="A URL contém dados antes do host, uma técnica que pode confundir usuários.",
                                    severity="high", source="link_shield"))
        lowered = (parsed.path + "?" + parsed.query).lower()
        hits = sorted(word for word in SUSPICIOUS_WORDS if word in lowered)
        if hits:
            findings.append(Finding(code="sensitive_terms", title="Termos associados a ações sensíveis",
                                    description=f"Foram encontrados termos que merecem contexto: {', '.join(hits)}.",
                                    severity="low", source="link_shield"))
        if parsed.scheme == "http":
            findings.append(Finding(code="no_https", title="Conexão sem HTTPS",
                                    description="O endereço utiliza HTTP. Isso não comprova fraude, mas não oferece TLS para a conexão.",
                                    severity="medium", source="link_shield"))
        if not findings:
            findings.append(Finding(code="no_obvious_signal", title="Nenhum sinal heurístico evidente",
                                    description="A análise estática não encontrou os indicadores implementados. Isso não confirma legitimidade.",
                                    severity="info", source="link_shield"))
    except Exception:
        findings.append(Finding(code="parse_error", title="Não foi possível interpretar a URL",
                                description="O endereço não pôde ser analisado.", severity="medium", source="link_shield"))
    return findings
