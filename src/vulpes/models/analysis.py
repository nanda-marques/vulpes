from dataclasses import dataclass, field
from typing import Literal

RiskLevel = Literal["Baixo", "Atenção", "Elevado", "Muito alto"]

@dataclass
class Signal:
    code: str
    title: str
    description: str
    weight: int
    category: str

@dataclass
class AnalysisResult:
    score: int
    level: RiskLevel
    signals: list[Signal] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    analyzed_text: bool = False
    analyzed_url: bool = False
