from app.modules.qr_analyzer import decode_qr
from app.schemas.analysis import Finding


def analyze_image(image_bytes: bytes) -> tuple[str | None, list[Finding], dict]:
    """Image Shield: procura QR Codes e encaminha o conteúdo ao módulo correspondente.
    Não há OCR nem detecção de deepfake nesta versão."""
    value, findings, metadata = decode_qr(image_bytes)
    if value is None:
        if any(f.code == "invalid_image" for f in findings):
            return None, findings, metadata
        return None, [Finding(
            code="no_qr_found", title="Nenhum QR Code encontrado",
            description="Não encontramos nenhum QR Code legível nesta imagem. Esta versão analisa apenas QR Codes "
                        "(não faz OCR nem detecção de deepfake). Tente uma imagem mais nítida, com o código inteiro visível.",
            severity="info", source="image_shield")], metadata
    findings.insert(0, Finding(code="qr_found_in_image", title="QR Code encontrado na imagem",
                               description="Um QR Code foi localizado na imagem e seu conteúdo foi encaminhado para análise.",
                               severity="info", source="image_shield"))
    return value, findings, metadata
