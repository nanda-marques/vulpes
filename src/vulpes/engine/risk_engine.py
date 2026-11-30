from vulpes.analyzers.text_analyzer import analyze_text
from vulpes.analyzers.url_analyzer import analyze_url
from vulpes.engine.scoring import calculate_score, classify_score
from vulpes.models.analysis import AnalysisResult
from vulpes.services.recommendations import build_recommendations

def analyze(text: str = "", url: str = "") -> AnalysisResult:
    signals = analyze_text(text) + analyze_url(url)
    score = calculate_score(signals)
    return AnalysisResult(
        score=score,
        level=classify_score(score),
        signals=signals,
        recommendations=build_recommendations(signals),
        analyzed_text=bool(text.strip()),
        analyzed_url=bool(url.strip()),
    )
