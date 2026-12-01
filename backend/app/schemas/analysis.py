from typing import Any, Literal
from pydantic import BaseModel, Field

RiskLevel = Literal["low", "attention", "high", "inconclusive"]

class URLRequest(BaseModel):
    url: str = Field(min_length=4, max_length=2048)

class MessageRequest(BaseModel):
    text: str = Field(min_length=3, max_length=10000)

class Finding(BaseModel):
    code: str
    title: str
    description: str
    severity: Literal["info", "low", "medium", "high"]
    source: str

class AnalysisResponse(BaseModel):
    analysis_id: str
    content_type: str
    status: str = "completed"
    risk_level: RiskLevel
    risk_score: int = Field(ge=0, le=100)
    summary: str
    findings: list[Finding]
    recommendations: list[str]
    disclaimer: str = "Análise automatizada indicativa; não comprova fraude nem garante segurança."
    metadata: dict[str, Any] = {}
