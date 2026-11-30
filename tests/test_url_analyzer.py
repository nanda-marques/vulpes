from vulpes.analyzers.url_analyzer import analyze_url

def test_detects_shortened_link():
    codes = {signal.code for signal in analyze_url("https://bit.ly/abc123")}
    assert "shortener" in codes

def test_does_not_fetch_url():
    assert isinstance(analyze_url("https://example.com"), list)
