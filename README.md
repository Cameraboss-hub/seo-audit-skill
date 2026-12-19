# SEO Audit Skill — Portfolio Pages

A Claude / Codex **skill** plus standalone Python script that audits one
portfolio/service page and produces a scored **HTML + CSV report**: title,
meta description, canonical, robots, Open Graph, heading structure, image
alt text, internal/external links, JSON-LD structured data, content depth,
and service / location / next-step clarity.

Built by John Durojaye (Cameraboss Multimedia) for photographers,
videographers and studios. Original work, MIT licensed, stdlib only.

## Install as a skill
- **Claude:** copy this folder to `~/.claude/skills/seo-audit-portfolio/`,
  then ask *"Audit my weddings page for SEO"*.
- **Codex:** copy into your Codex skills/prompts directory, or point Codex at
  `SKILL.md` here.

## Run standalone
```bash
git clone https://github.com/<your-username>/seo-audit-skill.git
cd seo-audit-skill
python scripts/seo_audit.py https://www.cameraboss.co.uk/weddings/ \
  --service "wedding photographer" --location London \
  --html report.html --csv report.csv
# or a local file:
python scripts/seo_audit.py examples/sample-page.html --service "wedding photographer" --location London
```

## Honest limits
On-page review only. Rankings/demand need search-data connections
(Search Console etc.). Fixes use only genuine service/location details.

## Tests
```bash
python -m pytest -q
```

## Licence
MIT — see LICENSE.
