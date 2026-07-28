# DSpace 6 / 7 Anubis route rules (English)

YAML snippets for Anubis bot policies in front of DSpace 6 (JSPUI/XMLUI) and DSpace 7 (Angular + REST).

- **`dspace-6-7-anubis-routes-handout.pdf`** — printable guide (same content as the Markdown handout below).
- **`dspace-6-7-anubis-routes-handout.md`** — Markdown source for the PDF (paths relative to this folder).
- **`EMAIL-DRAFT-EN.txt`** — email covering the full share pack (routes + whitelist + attachments).
- **`EMAIL-DRAFT-WHITELIST-EN.txt`** — email focused only on how we use the ALLOW whitelist (replace `[GITHUB_REPO_URL]`).
- **`../dspace-whitelist-share.zip`** — whitelist YAML only (for a separate email; routes zip is `../dspace-6-7-anubis-share.zip`).
- **`gen_handout_pdf.py`** — regenerates the PDF with ReportLab (`python3 -m venv .venv-pdf && .venv-pdf/bin/pip install reportlab pillow markdown && .venv-pdf/bin/python gen_handout_pdf.py`; `.venv-pdf/` is gitignored).

- **`dspace-whitelist-custom-combined.yaml`** — ALLOW rules (Better Stack, Google extras, academic bots) in one import.
- **`dspace-whitelist-aggregator.example.yaml`** — example import order for the full ALLOW block (with `(data)/_allow-good`).
- **`better-stack-uptime-eu.yaml`**, **`allow-google-*.yaml`**, **`academic-bots.yaml`**, **`keep-internet-working.yaml`** — whitelist fragments (English comments).
- **`dspace-routes-combined.yaml`** — single import; easiest to share.
- **`dspace-static-allow.yaml`**, **`dspace-routes-d7-api.yaml`**, **`dspace-routes-d6-legacy.yaml`** — fragments (same merge order as the combined file). Home `/` and D7 `/search` use thresholds (no UI-challenge fragment).
- **`dspace-routes-aggregator.example.yaml`** — replace `IMPORT_DIR` with an absolute path, then import this file from your main policy.
- **`anubis-traffic-dashboard-openaccess-uoc.png`** — example Kibana dashboard (ALLOW / CHALLENGE / DENY over time) for the UOC Open Access DSpace host; include when sharing the pack.

Full narrative documentation: `docs/docs/user/dspace-6-7-anubis-routes.md` in this repository.
