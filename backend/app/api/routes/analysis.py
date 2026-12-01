import logging
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.database import get_db
from app.schemas.analysis import AnalysisResponse, HistoryItem, MessageRequest, URLRequest
from app.services import analysis_service as svc
from app.services.persistence import list_analyses, save_analysis
from app.services.uploads import InvalidUpload

logger = logging.getLogger("sentinel")
router = APIRouter(prefix="/api/v1", tags=["analysis"])


async def read_upload(file: UploadFile) -> bytes:
    limit = settings.max_upload_mb * 1024 * 1024
    return await file.read(limit + 1)  # lê no máximo limite+1 bytes; a validação rejeita excesso


def persist(db: Session, result: AnalysisResponse) -> AnalysisResponse:
    try:
        save_analysis(db, result)
    except Exception:  # falha ao salvar histórico não deve impedir a análise
        db.rollback()
        logger.exception("Falha ao salvar histórico")
    return result


def run_upload(runner, content: bytes) -> AnalysisResponse:
    try:
        return runner(content)
    except InvalidUpload as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail)


@router.post("/analyze/url", response_model=AnalysisResponse)
def analyze_url_route(payload: URLRequest, db: Session = Depends(get_db)):
    return persist(db, svc.run_url(payload.url))


@router.post("/analyze/message", response_model=AnalysisResponse)
def analyze_message_route(payload: MessageRequest, db: Session = Depends(get_db)):
    return persist(db, svc.run_message(payload.text))


@router.post("/analyze/qr", response_model=AnalysisResponse)
async def analyze_qr_route(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await read_upload(file)
    return persist(db, run_upload(svc.run_qr, content))


@router.post("/analyze/image", response_model=AnalysisResponse)
async def analyze_image_route(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await read_upload(file)
    return persist(db, run_upload(svc.run_image, content))


@router.get("/analyses", response_model=list[HistoryItem])
def get_analyses_route(limit: int = 20, db: Session = Depends(get_db)):
    rows = list_analyses(db, max(1, min(limit, 100)))
    return [HistoryItem(
        analysis_id=row.analysis_id, content_type=row.content_type, risk_level=row.risk_level,
        risk_score=row.risk_score, summary=row.summary,
        created_at=row.created_at.isoformat() if row.created_at else None,
    ) for row in rows]
