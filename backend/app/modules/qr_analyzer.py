import cv2
import numpy as np
from app.schemas.analysis import Finding
from app.modules.url_analyzer import analyze_url

def decode_qr(image_bytes: bytes) -> tuple[str | None, list[Finding]]:
    array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if image is None:
        return None, [Finding(code="invalid_image", title="Imagem inválida",
                              description="Não foi possível interpretar o arquivo enviado.",
                              severity="medium", source="qr_shield")]
    detector = cv2.QRCodeDetector()
    value, points, _ = detector.detectAndDecode(image)
    if not value:
        return None, [Finding(code="qr_not_found", title="QR Code não encontrado",
                              description="Não foi possível decodificar um QR Code nesta imagem.",
                              severity="info", source="qr_shield")]
    findings = [Finding(code="qr_decoded", title="QR Code decodificado",
                        description="O conteúdo foi extraído para análise; ele não foi aberto.",
                        severity="info", source="qr_shield")]
    if value.lower().startswith(("http://", "https://")):
        findings.extend(analyze_url(value))
    elif value.startswith("000201"):
        findings.append(Finding(code="pix_payload", title="Possível payload Pix",
                                description="O conteúdo parece seguir o formato EMV usado em pagamentos Pix. A decodificação não confirma beneficiário nem pagamento.",
                                severity="info", source="qr_shield"))
    else:
        findings.append(Finding(code="non_url_payload", title="Conteúdo que não é URL",
                                description="O QR Code contém texto ou outro tipo de dado. Confira a origem antes de utilizá-lo.",
                                severity="low", source="qr_shield"))
    return value, findings
