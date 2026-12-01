import re
from urllib.parse import urlsplit
import cv2
import numpy as np
from app.modules.message_analyzer import analyze_message
from app.modules.url_analyzer import analyze_url, normalize_url
from app.schemas.analysis import Finding

DANGEROUS_SCHEMES = ("javascript:", "data:", "file:", "vbscript:", "intent:")
MAX_PIXELS = 40_000_000


def _load_image(image_bytes: bytes):
    array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_UNCHANGED)
    if image is None or image.ndim not in (2, 3) or image.shape[0] * image.shape[1] > MAX_PIXELS:
        return None
    if image.dtype != np.uint8:
        image = cv2.normalize(image, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    if image.ndim == 2:
        return cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    if image.shape[2] == 4:  # PNG/WEBP com transparência: compõe sobre fundo branco
        alpha = image[:, :, 3:4].astype(np.float32) / 255.0
        rgb = image[:, :, :3].astype(np.float32)
        return (rgb * alpha + 255.0 * (1.0 - alpha)).astype(np.uint8)
    return image


def _decode_value(image) -> str | None:
    """Tenta decodificar com algumas variações simples da imagem (escala, borda, binarização)."""
    detector = cv2.QRCodeDetector()
    h, w = image.shape[:2]
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    _, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    candidates = [image, cv2.copyMakeBorder(image, 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=(255, 255, 255)), otsu]
    if max(h, w) > 1600:
        candidates.append(cv2.resize(image, None, fx=1600 / max(h, w), fy=1600 / max(h, w), interpolation=cv2.INTER_AREA))
    if max(h, w) < 600:
        candidates.append(cv2.resize(image, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC))
    for candidate in candidates:
        try:
            value, _, _ = detector.detectAndDecode(candidate)
        except cv2.error:
            continue
        if value:
            return value
    return None


def decode_qr(image_bytes: bytes) -> tuple[str | None, list[Finding], dict[str, str | None]]:
    """Decodifica um QR Code sem abrir URLs nem executar o conteúdo."""
    metadata: dict[str, str | None] = {"qr_payload_type": None, "destination_url": None,
                                       "destination_host": None, "forwarded_to": None}
    image = _load_image(image_bytes)
    if image is None:
        return None, [Finding(code="invalid_image", title="Imagem inválida", description="Não foi possível interpretar o arquivo enviado.", severity="medium", source="qr_shield")], metadata
    value = _decode_value(image)
    if not value:
        return None, [Finding(code="qr_not_found", title="QR Code não encontrado", description="Não foi possível decodificar um QR Code nesta imagem. Tente uma imagem mais nítida, com o código inteiro visível.", severity="info", source="qr_shield")], metadata
    findings = [Finding(code="qr_decoded", title="QR Code decodificado", description="O conteúdo foi extraído para análise. Nenhum link foi aberto e nenhuma ação foi executada.", severity="info", source="qr_shield")]
    lowered = value.strip().lower()
    if lowered.startswith(("http://", "https://", "www.")):
        url = normalize_url(value.strip())
        try:
            host = urlsplit(url).hostname
        except ValueError:
            host = None
        metadata.update({"qr_payload_type": "url", "destination_url": url, "destination_host": host, "forwarded_to": "link_shield"})
        findings.append(Finding(code="qr_contains_url", title="QR Code contém um endereço web", description="O QR Code direciona para um endereço web. Confira o domínio e os indicadores abaixo antes de acessá-lo.", severity="info", source="qr_shield"))
        findings.extend(analyze_url(url))
    elif value.startswith("000201"):
        metadata["qr_payload_type"] = "pix_emv"
        findings.append(Finding(code="pix_payload", title="Possível payload de pagamento Pix", description="O conteúdo apresenta o início característico de um payload EMV usado em pagamentos. Esta análise não valida o beneficiário, o valor, a cobrança nem a autenticidade do Pix.", severity="info", source="qr_shield"))
    else:
        metadata["qr_payload_type"] = "text_or_other"
        findings.append(Finding(code="non_url_payload", title="Conteúdo que não é URL", description="O QR Code contém texto ou outro tipo de dado. Confira a origem e o contexto antes de utilizá-lo.", severity="low", source="qr_shield"))
        if lowered.startswith(DANGEROUS_SCHEMES):
            findings.append(Finding(code="dangerous_scheme", title="Formato de conteúdo potencialmente perigoso", description="O conteúdo usa um esquema que pode executar ações ou carregar dados no dispositivo.", severity="high", source="qr_shield"))
        else:
            metadata["forwarded_to"] = "message_shield"
            findings.extend(f for f in analyze_message(value) if f.code != "no_pattern_found")
    return value, findings, metadata
