from sqlalchemy.orm import Session
from app.db.models import AnalysisRecord
from app.schemas.analysis import AnalysisResponse

def save_analysis(db: Session, result: AnalysisResponse) -> None:
    record = AnalysisRecord(
        analysis_id=result.analysis_id,
        content_type=result.content_type,
        risk_level=result.risk_level,
        risk_score=result.risk_score,
        summary=result.summary,
    )
    db.add(record)
    db.commit()

def list_analyses(db: Session, limit: int = 20):
    return db.query(AnalysisRecord).order_by(AnalysisRecord.id.desc()).limit(limit).all()
