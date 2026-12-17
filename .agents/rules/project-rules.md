---
description: Permanent workspace safety, original hardware photo preservation, and source-first build rules for Vijay School Bell website.
---

Follow `AGENTS.md` and `ANTIGRAVITY_PROJECT_RULES.md` at the repository root on every task:
1. Never alter, crop, or regenerate original product photos (`front.webp`, `back.webp`, `working-demo.webp`, UI screenshots, or `vijay.png`). Keep `object-fit: contain`.
2. Focus 100% exclusively on the Automatic School Voice Bell System (never add CCTV, laptop, LED TV, or unrelated services).
3. Never edit generated files inside `dist/` directly; edit `site.config.json`, `data/*.json`, `content/*.md`, `assets/css/style.css`, or `assets/js/app.js`, then run `python build.py` and `python verify.py`.
4. Never push to GitHub/GitLab or deploy publicly without explicit user authorization.
