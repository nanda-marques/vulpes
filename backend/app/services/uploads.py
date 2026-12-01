from app.core.config import settings


class InvalidUpload(Exception):
    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


def detect_image_format(content: bytes) -> str | None:
    """Valida o formato pelo conteúdo real (assinatura), não apenas pelo nome ou Content-Type."""
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if content.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if content[:4] == b"RIFF" and content[8:12] == b"WEBP":
        return "webp"
    return None


def validate_image(content: bytes, max_bytes: int | None = None) -> str:
    limit = max_bytes if max_bytes is not None else settings.max_upload_mb * 1024 * 1024
    if not content:
        raise InvalidUpload(400, "Arquivo vazio.")
    if len(content) > limit:
        raise InvalidUpload(413, f"Arquivo excede o limite de {limit // (1024 * 1024)} MB.")
    fmt = detect_image_format(content)
    if fmt is None:
        raise InvalidUpload(415, "Formato não permitido. Envie uma imagem PNG, JPEG ou WEBP.")
    return fmt
