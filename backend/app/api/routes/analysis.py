from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.analysis import URLRequest, MessageRequest
from app.modules.url_analyzer import analyze_url
from app.modules.message_analyzer import analyze_message
from app.modules.qr_analyzer import decode_qr
from app.modules.image_analyzer import analyze_image
from app.modules.intelligence import consolidate
from app.services.persistence import save_analysis, list_analyses
from app.core.config import settings

router = APIRouter(prefix="/api/v1", tags=["analysis"])
ALLOWED_IMAGE_TYPES = {"image/png", "image/jpeg", "image/webp"}

async def read_image(file: UploadFile) -> bytes:
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=415, detail="Formato não permitido. Envie PNG, JPEG ou WEBP.")
    content = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    if len(content) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Arquivo excede o limite permitido.")
    if not content:
        raise HTTPException(status_code=400, detail="Arquivo vazio.")
    return content

@router.post("/analyze/url")
def analyze_url_route(payload: URLRequest, db: Session = Depends(get_db)):
    result = consolidate("url", analyze_url(payload.url))
    save_analysis(db, result)
    return result

@router.post("/analyze/message")
def analyze_message_route(payload: MessageRequest, db: Session = Depends(get_db)):
    result = consolidate("message", analyze_message(payload.text))
    save_analysis(db, result)
    return result

@router.post("/analyze/qr")
async def analyze_qr_route(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await read_image(file)
    value, findings, qr_metadata = decode_qr(content)
    result = consolidate("qr_code", findings, {"decoded_content": value, **qr_metadata})
    save_analysis(db, result)
    return result

@router.post("/analyze/image")
async def analyze_image_route(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await read_image(file)
    value, findings = analyze_image(content)
    result = consolidate("image", findings, {"decoded_content": value})
    save_analysis(db, result)
    return result

@router.get("/analyses")
def get_analyses_route(db: Session = Depends(get_db)):
    rows = list_analyses(db)
    return [{
        "analysis_id": row.analysis_id,
        "content_type": row.content_type,
        "risk_level": row.risk_level,
        "risk_score": row.risk_score,
        "summary": row.summary,
        "created_at": row.created_at.isoformat() if row.created_at else None,
    } for row in rows]
