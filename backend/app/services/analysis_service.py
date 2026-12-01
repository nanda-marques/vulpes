"""Orquestra detectores + Fraud Intelligence. Sem dependência de FastAPI/banco (fácil de testar)."""
from urllib.parse import urlsplit
from app.modules.image_analyzer import analyze_image
from app.modules.intelligence import consolidate
from app.modules.message_analyzer import analyze_message, extract_urls
from app.modules.qr_analyzer import decode_qr
from app.modules.url_analyzer import analyze_url, normalize_url
from app.schemas.analysis import AnalysisResponse
from app.services.uploads import InvalidUpload, validate_image

INVALID_IMAGE_MSG = "Não foi possível ler a imagem enviada. O arquivo pode estar corrompido."


def run_url(url: str) -> AnalysisResponse:
    normalized = normalize_url(url)
    try:
        host = urlsplit(normalized).hostname
    except ValueError:
        host = None
    return consolidate("url", analyze_url(url), {"analyzed_url": normalized, "host": host})


def run_message(text: str) -> AnalysisResponse:
    return consolidate("message", analyze_message(text), {"links_found": len(extract_urls(text))})


def run_qr(content: bytes) -> AnalysisResponse:
    validate_image(content)
    value, findings, meta = decode_qr(content)
    if any(f.code == "invalid_image" for f in findings):
        raise InvalidUpload(422, INVALID_IMAGE_MSG)
    return consolidate("qr_code", findings, {"decoded_content": value, **meta})


def run_image(content: bytes) -> AnalysisResponse:
    fmt = validate_image(content)
    value, findings, meta = analyze_image(content)
    if any(f.code == "invalid_image" for f in findings):
        raise InvalidUpload(422, INVALID_IMAGE_MSG)
    return consolidate("image", findings, {"decoded_content": value, "image_format": fmt, **meta})
