from typing import Any, Literal
from pydantic import BaseModel, ConfigDict, Field

RiskLevel = Literal["low", "moderate", "high", "critical", "inconclusive"]
ContentType = Literal["url", "message", "qr_code", "image"]


class URLRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    url: str = Field(min_length=4, max_length=2048)


class MessageRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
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
    explanation: str = ""
    findings: list[Finding]
    recommendations: list[str]
    disclaimer: str = (
        "Pontuação indicativa baseada em regras heurísticas. Não é uma probabilidade estatística, "
        "não comprova fraude e a ausência de alertas não garante segurança."
    )
    metadata: dict[str, Any] = Field(default_factory=dict)


class HistoryItem(BaseModel):
    analysis_id: str
    content_type: str
    risk_level: str
    risk_score: int
    summary: str
    created_at: str | None = None
