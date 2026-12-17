# ANTIGRAVITY WORKSPACE RULES — VIJAY ELECTRONICS SCHOOL BELL WEBSITE

> Permanent project architecture & integrity rules for all future Antigravity sessions.

## 1. Product Scope & Business Identity (Strict)
- **Business:** VIJAY ELECTRONICS (Owner: Vijay)
- **Address:** 9 Purani Bazar, Unnao, Uttar Pradesh, India
- **Mobile / WhatsApp:** `8090090051` / `+918090090051` / `https://wa.me/918090090051`
- **Email:** `vijayelectronic689@gmail.com`
- **Exclusive Product Focus:** Automatic School Voice Bell System ONLY.
- **FORBIDDEN:** Do NOT add CCTV cameras, laptop repair, LED TV repair, solar panels, or unrelated services anywhere on this website.

## 2. CRITICAL: Original Product & Profile Image Protection
- NEVER regenerate, redesign, crop, remove the 220V AC power cable, or alter labels on original product photos:
  - `assets/images/products/front.webp`
  - `assets/images/products/back.webp`
  - `assets/images/products/working-demo.webp`
  - `assets/images/products/junior-table.webp`
  - `assets/images/products/profiles.webp`
  - `assets/images/products/zone-master.webp`
  - `assets/images/products/system-time.webp`
  - `assets/images/products/vijay.png`
- Always keep `object-fit: contain` on product, UI screenshot, and owner portrait images.
- Verify SHA-256 integrity against `data/original_checksums.json` via `python verify.py` before any commit or deployment.

## 3. Source-First Editing Workflow (Never Edit `dist/*.html` Directly)
- `dist/` is generated cleanly by `scripts/build.py` and overwritten on every build.
- Always inspect and edit ONLY source files:
  - Configuration: `site.config.json`
  - Structured Data: `data/*.json` (`contact.json`, `products.json`, `features.json`, `gallery.json`, `videos.json`, `faq.json`, `navigation.json`, `seo.json`, `articles.json`)
  - Long-form Content: `content/*.md`
  - Styling & Scripts: `assets/css/style.css`, `assets/js/app.js`
- After every edit:
  1. Run `python scripts/generate_seo.py`
  2. Run `python build.py` (or `SITE_BASE_URL=... python build.py` in CI)
  3. Run `python verify.py` (must report 0 errors)
  4. Never push to external Git repositories without explicit user authorization.

## 4. Content, Claims & Data Privacy Rules
- Maintain 2,000–3,000 meaningful words in `<article>` on all 12 principal pages (`index`, `profiles`, `settings`, `voice`, `demo`, `india`, `zones`, `timetable`, `installation`, `support`, `about`, `examples`).
- Never invent prices, discounts, fake customer reviews, star ratings, warranties, or unconfirmed city branches/installers.
- Enquiries collect zero server-side data; WhatsApp drafts are previewed in-browser first.
- Never commit `.env`, API tokens, or passwords.
