from app.schemas.analysis import Finding
from app.modules.qr_analyzer import decode_qr

def analyze_image(image_bytes: bytes) -> tuple[str | None, list[Finding]]:
    # Base inicial: procura QR Code. OCR e análise forense serão adicionados em fase posterior.
    value, findings = decode_qr(image_bytes)
    if value is None:
        findings.append(Finding(code="ocr_not_enabled", title="OCR ainda não habilitado",
                                description="Esta versão procura QR Codes. A extração geral de texto de imagens será adicionada posteriormente.",
                                severity="info", source="image_shield"))
    return value, findings
