from urllib.parse import urlsplit
import cv2
import numpy as np
from app.modules.url_analyzer import analyze_url
from app.schemas.analysis import Finding


def decode_qr(image_bytes: bytes) -> tuple[str | None, list[Finding], dict[str, str | None]]:
    """Decode a QR image without opening URLs or executing decoded content."""
    array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_COLOR)
    metadata: dict[str, str | None] = {"qr_payload_type": None, "destination_url": None, "destination_host": None}
    if image is None:
        return None, [Finding(code="invalid_image", title="Imagem inválida", description="Não foi possível interpretar o arquivo enviado.", severity="medium", source="qr_shield")], metadata
    detector = cv2.QRCodeDetector()
    value, _, _ = detector.detectAndDecode(image)
    if not value:
        return None, [Finding(code="qr_not_found", title="QR Code não encontrado", description="Não foi possível decodificar um QR Code nesta imagem. Tente uma imagem mais nítida, com o código inteiro visível.", severity="info", source="qr_shield")], metadata
    findings = [Finding(code="qr_decoded", title="QR Code decodificado", description="O conteúdo foi extraído para análise. Nenhum link foi aberto e nenhuma ação foi executada.", severity="info", source="qr_shield")]
    if value.lower().startswith(("http://", "https://")):
        parsed = urlsplit(value)
        metadata.update({"qr_payload_type": "url", "destination_url": value, "destination_host": parsed.hostname})
        findings.append(Finding(code="qr_contains_url", title="QR Code contém um endereço web", description="O QR Code direciona para um endereço web. Confira o domínio e os indicadores abaixo antes de acessá-lo.", severity="info", source="qr_shield"))
        findings.extend(analyze_url(value))
    elif value.startswith("000201"):
        metadata["qr_payload_type"] = "pix_emv"
        findings.append(Finding(code="pix_payload", title="Possível payload de pagamento Pix", description="O conteúdo apresenta o início característico de um payload EMV usado em pagamentos. Esta análise não valida o beneficiário, o valor, a cobrança nem a autenticidade do Pix.", severity="info", source="qr_shield"))
    else:
        metadata["qr_payload_type"] = "text_or_other"
        findings.append(Finding(code="non_url_payload", title="Conteúdo que não é URL", description="O QR Code contém texto ou outro tipo de dado. Confira a origem e o contexto antes de utilizá-lo.", severity="low", source="qr_shield"))
    return value, findings, metadata
