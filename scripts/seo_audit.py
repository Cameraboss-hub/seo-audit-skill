#!/usr/bin/env python3
"""Original SEO audit tool by John Durojaye (Cameraboss Multimedia).

Audits one portfolio/service page (URL or local HTML file) for:
title, meta description, canonical, robots, Open Graph, heading structure,
image alt text, internal/external links, structured data (JSON-LD/schema),
word count, and page clarity (service, location, next-step/CTA signals).
Outputs a scored report as HTML and/or CSV. Stdlib only.

Usage:
  python scripts/seo_audit.py https://example.com/weddings --html report.html --csv report.csv
  python scripts/seo_audit.py page.html --service "wedding photographer" --location London
"""
from __future__ import annotations
import argparse, csv, html, json, re, sys
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

@dataclass
class Finding:
    check: str; status: str; detail: str; fix: str; impact: str = "medium"

@dataclass
class Page:
    title: str = ""; meta: dict = field(default_factory=dict)
    headings: list = field(default_factory=list)  # (level, text)
    images: list = field(default_factory=list)    # (src, alt or None)
    links: list = field(default_factory=list)     # hrefs
    jsonld: list = field(default_factory=list)
    text: str = ""; canonical: str = ""

class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.p = Page(); self._tag = None; self._buf = []; self._script = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title": self._tag, self._buf = "title", []
        elif tag in ("h1","h2","h3"): self._tag, self._buf = tag, []
        elif tag == "meta":
            k = a.get("name") or a.get("property")
            if k: self.p.meta[k.lower()] = a.get("content","")
        elif tag == "link" and a.get("rel") == "canonical":
            self.p.canonical = a.get("href","")
        elif tag == "img":
            self.p.images.append((a.get("src",""), a.get("alt")))
        elif tag == "a" and a.get("href"):
            self.p.links.append(a["href"])
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._script, self._buf = True, []
    def handle_endtag(self, tag):
        if self._script and tag == "script":
            try: self.p.jsonld.append(json.loads("".join(self._buf)))
            except Exception: self.p.jsonld.append({"_invalid": True})
            self._script = False
        elif self._tag == tag:
            txt = " ".join("".join(self._buf).split())
            if tag == "title": self.p.title = txt
            else: self.p.headings.append((int(tag[1]), txt))
            self._tag = None
    def handle_data(self, data):
        if self._tag or self._script: self._buf.append(data)
        if not self._script: self.p.text += " " + data

def parse(html_text: str) -> Page:
    parser = Parser(); parser.feed(html_text); return parser.p

def audit(page: Page, url: str = "", service: str = "", location: str = "") -> list[Finding]:
    f = []
    def add(check, ok, detail, fix, impact="medium", warn=False):
        f.append(Finding(check, "pass" if ok else ("warn" if warn else "fail"), detail, fix, impact))
    t = page.title
    add("Title tag", 30 <= len(t) <= 60, f"{len(t)} chars: {t!r}",
        "Aim for 30–60 chars with service + location, e.g. 'London Wedding Photographer | Cameraboss'.", "high")
    d = page.meta.get("description","")
    add("Meta description", 120 <= len(d) <= 160, f"{len(d)} chars",
        "Write 120–160 chars: what you do, where, proof, next step.", "high")
    add("Canonical URL", bool(page.canonical), page.canonical or "missing",
        "Add <link rel=canonical> pointing to the preferred URL.")
    add("Robots meta", "noindex" not in page.meta.get("robots",""),
        page.meta.get("robots","(none — indexable by default)"),
        "Remove noindex if this page should rank.", "high")
    og = [k for k in page.meta if k.startswith("og:")]
    add("Open Graph tags", len(og) >= 3, f"{len(og)} og: tags ({', '.join(sorted(og)) or 'none'})",
        "Add og:title, og:description, og:image for social sharing.")
    h1 = [h for lvl,h in page.headings if lvl == 1]
    add("Single H1", len(h1) == 1, f"{len(h1)} H1(s): {h1[:3]}",
        "Exactly one H1 stating service + location.", "high")
    levels = [lvl for lvl,_ in page.headings]
    skipped = any(b - a > 1 for a,b in zip(levels, levels[1:]))
    add("Heading hierarchy", not skipped and bool(levels),
        f"{len(levels)} headings, levels {levels[:12]}",
        "Don't skip levels (H1→H2→H3); headings outline the page.")
    missing_alt = [s for s,alt in page.images if not (alt or "").strip()]
    add("Image alt text", not missing_alt,
        f"{len(page.images)} images, {len(missing_alt)} missing alt",
        "Describe each image for search + accessibility; include service/location naturally where true.", "high")
    host = urlparse(url).netloc
    internal = [l for l in page.links if l.startswith("/") or (host and host in l)]
    external = [l for l in page.links if l.startswith("http") and (not host or host not in l)]
    add("Internal links", len(internal) >= 3, f"{len(internal)} internal, {len(external)} external",
        "Link to related services, galleries and contact page with descriptive anchors.")
    types = []
    for block in page.jsonld:
        if isinstance(block, dict):
            types.append(block.get("@type","invalid" if "_invalid" in block else "?"))
    add("Structured data (JSON-LD)", bool(types) and "invalid" not in types,
        f"types: {types or 'none'}",
        "Add LocalBusiness/ProfessionalService + FAQ schema with real details only.", "high")
    words = len(page.text.split())
    add("Content depth", words >= 300, f"~{words} words of visible text",
        "300+ words answering what, where, proof, packages, FAQs.", warn=words >= 150)
    text_low = page.text.lower()
    if service:
        add("Service clarity", service.lower() in text_low or service.lower() in t.lower(),
            f"service phrase {service!r} {'found' if service.lower() in text_low else 'not found in body'}",
            "State the service plainly in H1 and first paragraph.", "high")
    if location:
        add("Location clarity", location.lower() in text_low,
            f"location {location!r} {'found' if location.lower() in text_low else 'not found'}",
            "Name the genuine service area; don't invent locations.", "high")
    cta = bool(re.search(r"check your date|book|enquire|inquire|contact|get a quote|check availability", text_low))
    add("Next step / CTA", cta, "CTA wording found" if cta else "no clear CTA wording",
        "One clear next step above the fold and at page end.", "high")
    return f

def score(findings):
    pts = {"pass": 1.0, "warn": 0.5, "fail": 0.0}
    w = {"high": 3, "medium": 2, "low": 1}
    total = sum(w[x.impact] for x in findings) or 1
    return round(100 * sum(w[x.impact]*pts[x.status] for x in findings) / total)

def write_csv(findings, path):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        wtr = csv.writer(fh); wtr.writerow(["check","status","impact","detail","fix"])
        for x in findings: wtr.writerow([x.check,x.status,x.impact,x.detail,x.fix])

def write_html(findings, path, url=""):
    rows = "".join(
        f"<tr class='{x.status}'><td>{html.escape(x.check)}</td><td>{x.status}</td>"
        f"<td>{x.impact}</td><td>{html.escape(x.detail)}</td><td>{html.escape(x.fix)}</td></tr>"
        for x in findings)
    doc = f"""<!doctype html><html><head><meta charset=utf-8>
<title>SEO Audit — {html.escape(url)}</title>
<style>body{{font-family:system-ui;margin:2rem}}table{{border-collapse:collapse;width:100%}}
td,th{{border:1px solid #ccc;padding:.5rem;text-align:left;vertical-align:top}}
.pass td:nth-child(2){{color:green}}.warn td:nth-child(2){{color:#b58900}}
.fail td:nth-child(2){{color:#c00}}</style></head><body>
<h1>SEO Audit</h1><p>{html.escape(url)} · Score: <strong>{score(findings)}/100</strong></p>
<table><tr><th>Check</th><th>Status</th><th>Impact</th><th>Detail</th><th>Fix</th></tr>{rows}</table>
<p>Observed issues only — this page review cannot establish rankings or demand
without search-data connections.</p></body></html>"""
    Path(path).write_text(doc, encoding="utf-8")

def load(source: str) -> tuple[str, str]:
    if source.startswith(("http://","https://")):
        req = Request(source, headers={"User-Agent": "seo-audit-skill/0.1"})
        with urlopen(req, timeout=20) as r:
            return r.read().decode("utf-8", "replace"), source
    return Path(source).read_text(encoding="utf-8", errors="replace"), source

def main(argv=None):
    ap = argparse.ArgumentParser(description="Audit one page for SEO basics + clarity.")
    ap.add_argument("source", help="URL or local HTML file")
    ap.add_argument("--service", default=""); ap.add_argument("--location", default="")
    ap.add_argument("--html", default=""); ap.add_argument("--csv", default="")
    args = ap.parse_args(argv)
    text, url = load(args.source)
    findings = audit(parse(text), url, args.service, args.location)
    print(f"SEO score: {score(findings)}/100  ({url})")
    for x in findings:
        print(f"[{x.status.upper():4}] {x.check}: {x.detail}")
        if x.status != "pass": print(f"       fix: {x.fix}")
    if args.csv: write_csv(findings, args.csv); print("CSV :", args.csv)
    if args.html: write_html(findings, args.html, url); print("HTML:", args.html)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
