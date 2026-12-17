# Changelog

## v2.1.0 — Complete Technical SEO, AI Search & Multi-Sitemap Upgrade
- Added `sitemap-videos.xml` (Google Video Sitemap for `school.mp4`), `llms-full.txt` (complete structured AI search brief), and root favicons (`favicon.ico`, `favicon-16x16.png`, `favicon-32x32.png`, `apple-touch-icon.png`, `android-chrome-192x192.png`, `android-chrome-512x512.png`).
- Added conditional genuine verification & security files (`BingSiteAuth.xml`, Google HTML verification file, `.well-known/security.txt`) — activated only when valid credentials/contacts are supplied.
- Upgraded `site.config.json` and `scripts/url_utils.py` / `scripts/publish.py` with automatic GitHub/GitLab provider & repo detection and meaningful file-based `<lastmod>` dates in `sitemap.xml`.
- Upgraded JSON-LD structured data with `Organization`, `LocalBusiness`, `Person`, `WebSite`, `WebPage`, `Product`, `Offer` (no fake price), `Service`, `ImageObject`, `VideoObject`, `FAQPage`, and `BreadcrumbList`.
- Upgraded `robots.txt` to explicitly allow `Googlebot`, `Bingbot`, and `OAI-SearchBot` in production with independent `GPTBot` toggle and all three XML sitemap links.
- Added `SET_SITE_URL.bat`, `GENERATE_SITEMAP.bat`, `BACKUP_WEBSITE.bat`, `DEPLOYMENT_GUIDE_HINDI.md`, `GITHUB_SETUP_HINDI.md`, `GITLAB_SETUP_HINDI.md`, `WEBSITE_UPDATE_HINDI.md`, `DOMAIN_CHANGE_HINDI.md`, and `SEO_AUDIT_REPORT.md`.

## v2.0.0 — Complete Production Architecture, Dual CI/CD & Responsive Design
- Built 21 pages (12 principal guides + 9 supporting pages), responsive Navy/White/Gold/Emerald UI, 44+ verified features, WhatsApp draft enquiry builder, Playwright & Lighthouse verification, and GitHub/GitLab CI/CD pipelines.

## v1.0.0 — Initial ZIP Baseline (`Vijay_School_Bell_India_SEO_12.zip`)
- 12 HTML pages generated from `content/*.md` via `IndiaBell/build.py` in preview mode (`noindex`).
