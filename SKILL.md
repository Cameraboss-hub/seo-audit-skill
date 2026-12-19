---
name: seo-audit-portfolio
description: Audit one portfolio/service page for SEO basics and clarity — title, meta description, headings, image alt text, links, structured data, service/location/next-step clarity — and produce a scored HTML/CSV report with fixes grouped by impact. Use when a photographer/creative asks why a page isn't ranking or wants a portfolio page reviewed.
---

# SEO Audit — Portfolio Page

Original skill by John Durojaye (Cameraboss Multimedia). Not affiliated with
or copied from any third-party plugin.

## Workflow
1. Get one public page URL (start with one portfolio/service page, not the
   whole site), plus the genuine service and location. Never invent either.
2. Run: `python scripts/seo_audit.py <url> --service "wedding photographer" --location London --html report.html --csv report.csv`
   (Local HTML file also works. Stdlib only, no install needed.)
3. Present fixes grouped by impact — highest first — distinguishing observed
   issues from assumptions.
4. Be honest about limits: a page review shows on-page issues; it cannot
   establish rankings, search demand or traffic without search-data
   connections (e.g. Search Console).
5. Offer the copy-ready fixes: title, meta description, H1, alt text, schema
   draft using only real business details the user confirms.
