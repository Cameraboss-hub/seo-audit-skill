import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from seo_audit import parse, audit, score, write_csv, write_html

SAMPLE = (Path(__file__).parent.parent / "examples" / "sample-page.html").read_text()

def findings():
    return audit(parse(SAMPLE), "https://example.com/weddings/",
                 "wedding photographer", "London")

def test_title_and_h1_pass():
    by = {f.check: f for f in findings()}
    assert by["Title tag"].status == "pass"
    assert by["Single H1"].status == "pass"
    assert by["Structured data (JSON-LD)"].status == "pass"

def test_missing_alt_flagged():
    by = {f.check: f for f in findings()}
    assert by["Image alt text"].status == "fail"
    assert "1 missing alt" in by["Image alt text"].detail

def test_clarity_checks_pass():
    by = {f.check: f for f in findings()}
    assert by["Service clarity"].status == "pass"
    assert by["Location clarity"].status == "pass"
    assert by["Next step / CTA"].status == "pass"

def test_score_and_reports(tmp_path):
    fs = findings()
    assert 0 <= score(fs) <= 100
    write_csv(fs, tmp_path / "r.csv"); write_html(fs, tmp_path / "r.html", "x")
    assert "Title tag" in (tmp_path / "r.csv").read_text()
    assert "SEO Audit" in (tmp_path / "r.html").read_text()

def test_empty_page_fails():
    fs = audit(parse("<html></html>"))
    assert score(fs) < 30
