"""Comprehensive Static Website, Technical SEO, Asset Integrity & Multi-Host Verification Suite."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import tempfile
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from build import build_site
from url_utils import detect_repo_metadata, resolve_deployment_target

ROOT = Path(__file__).resolve().parent.parent

FORBIDDEN_UNRELATED = [
    "cctv camera",
    "cctv installation",
    "laptop repair",
    "led tv repair",
    "solar panel",
]

FORBIDDEN_PLACEHOLDERS = [
    "example.com",
    "example.org",
    "example.net",
    "username.github.io",
    "namespace.gitlab.io",
    "your-domain.com",
]

REQUIRED_ROOT_ASSETS = [
    "favicon.ico",
    "favicon-16x16.png",
    "favicon-32x32.png",
    "apple-touch-icon.png",
    "android-chrome-192x192.png",
    "android-chrome-512x512.png",
    "manifest.webmanifest",
    "llms.txt",
    "llms-full.txt",
    "robots.txt",
]


class PageInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.ids: list[str] = []
        self.h1_count = 0
        self.heading_levels: list[int] = []
        self.in_title = False
        self.title = ""
        self.desc = ""
        self.robots_meta = ""
        self.canonical = ""
        self.in_article = False
        self.article_depth = 0
        self.in_text_tag = False
        self.article_text: list[str] = []
        self.in_script_ld = False
        self.json_ld_raw = ""
        self.imgs: list[dict] = []
        self.tel_links: list[str] = []
        self.wa_links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: (v or "") for k, v in attrs}
        if "id" in a and a["id"]:
            self.ids.append(a["id"])
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            lvl = int(tag[1])
            self.heading_levels.append(lvl)
            if lvl == 1:
                self.h1_count += 1
        if tag == "title":
            self.in_title = True
        if tag == "article":
            self.in_article = True
            self.article_depth += 1
        if self.in_article and tag in ("p", "h2", "h3", "li"):
            self.in_text_tag = True
        if tag == "meta":
            name = a.get("name", "").lower()
            if name == "description":
                self.desc = a.get("content", "")
            elif name == "robots":
                self.robots_meta = a.get("content", "").lower()
        if tag == "link" and "canonical" in a.get("rel", "").split():
            self.canonical = a.get("href", "")
        if tag == "img":
            self.imgs.append(a)
        if tag == "script" and a.get("type") == "application/ld+json":
            self.in_script_ld = True
        for attr in ("href", "src", "poster"):
            if attr in a and a[attr]:
                val = a[attr]
                self.links.append(val)
                if val.startswith("tel:"):
                    self.tel_links.append(val)
                elif "wa.me/" in val:
                    self.wa_links.append(val)

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        if tag == "article":
            self.article_depth -= 1
            if self.article_depth <= 0:
                self.in_article = False
        if tag in ("p", "h2", "h3", "li"):
            self.in_text_tag = False
            if self.in_article:
                self.article_text.append(" ")
        if tag == "script" and self.in_script_ld:
            self.in_script_ld = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title += data
        if self.in_article and self.in_text_tag:
            self.article_text.append(data)
        if self.in_script_ld:
            self.json_ld_raw += data


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def verify_directory(build_dir: Path, expected_base_url: str = "", label: str = "active") -> dict:
    seo_data = json.loads((ROOT / "data" / "seo.json").read_text(encoding="utf-8"))
    pages_meta = seo_data["pages"]
    checksums = json.loads((ROOT / "data" / "original_checksums.json").read_text(encoding="utf-8-sig"))

    is_prod = bool(expected_base_url)
    base_path = urlsplit(expected_base_url).path.rstrip("/") if is_prod else ""
    errors: list[str] = []
    stats: list[dict] = []

    # 1. Verify original protected image/video SHA-256 hashes intact in BOTH source & build_dir
    for key, expected_hash in checksums.items():
        rel_asset = key if key.startswith("videos/") else f"images/{key}"
        src_file = ROOT / "assets" / rel_asset
        dist_file = build_dir / "assets" / rel_asset
        for label_f, fp in [("source", src_file), ("dist", dist_file)]:
            if not fp.is_file():
                errors.append(f"[{label}] Missing protected original {label_f} file: {fp}")
            else:
                actual = sha256_file(fp)
                if actual != expected_hash:
                    errors.append(f"[{label}] INTEGRITY VIOLATION: {label_f} file {key} hash changed!")

    # Verify required root icon/SEO files
    for req_file in REQUIRED_ROOT_ASSETS:
        if not (build_dir / req_file).is_file():
            errors.append(f"[{label}] Missing required file in output root: {req_file}")

    css_file = build_dir / "assets" / "css" / "style.css"
    if not css_file.is_file() or not re.search(r"object-fit:\s*contain", css_file.read_text(encoding="utf-8")):
        errors.append(f"[{label}] style.css missing 'object-fit: contain' rule for product images.")

    # 2. Verify all pages & schema types
    parsed_pages: dict[str, PageInspector] = {}
    schema_types_seen: set[str] = set()

    for slug, meta in pages_meta.items():
        fpath = build_dir / meta["file"]
        if not fpath.is_file():
            errors.append(f"[{label}] Missing HTML page: {meta['file']}")
            continue
        raw_html = fpath.read_text(encoding="utf-8")
        inspector = PageInspector()
        inspector.feed(raw_html)
        parsed_pages[meta["file"]] = inspector

        words = len([w for w in " ".join(inspector.article_text).split() if re.search(r"[\u0900-\u097FA-Za-z0-9]", w)])
        stats.append({"file": meta["file"], "kind": meta["kind"], "article_words": words, "title": inspector.title.strip()})
        if meta["kind"] == "main" and not (2000 <= words <= 3000):
            errors.append(f"[{label}] Word count out of 2000-3000 range on {meta['file']}: {words}")

        if inspector.h1_count != 1:
            errors.append(f"[{label}] {meta['file']} has {inspector.h1_count} H1 tags (must be 1).")
        prev_lvl = 0
        for lvl in inspector.heading_levels:
            if prev_lvl and lvl > prev_lvl + 1:
                errors.append(f"[{label}] {meta['file']} skips heading level H{prev_lvl} -> H{lvl}.")
            prev_lvl = lvl

        if len(inspector.ids) != len(set(inspector.ids)):
            errors.append(f"[{label}] Duplicate HTML id attributes on {meta['file']}.")

        for img in inspector.imgs:
            if img.get("id") == "lightbox-img":
                continue
            if not img.get("alt"):
                errors.append(f"[{label}] Image missing alt on {meta['file']}: {img.get('src')}")
            if not (img.get("width") and img.get("height")):
                errors.append(f"[{label}] Image missing width/height on {meta['file']}: {img.get('src')}")

        if "tel:+918090090051" not in inspector.tel_links:
            errors.append(f"[{label}] Missing tel:+918090090051 link on {meta['file']}")
        if not any("https://wa.me/918090090051" in w for w in inspector.wa_links):
            errors.append(f"[{label}] Missing WhatsApp 918090090051 link on {meta['file']}")

        lower_html = raw_html.lower()
        for bad in FORBIDDEN_UNRELATED:
            if bad in lower_html:
                errors.append(f"[{label}] Unrelated service keyword '{bad}' found on {meta['file']}")

        if is_prod:
            for ph in FORBIDDEN_PLACEHOLDERS:
                if ph in lower_html:
                    errors.append(f"[{label}] Placeholder '{ph}' leaked into production page {meta['file']}")
            if meta["file"] != "404.html":
                if "noindex" in inspector.robots_meta:
                    errors.append(f"[{label}] Accidental noindex on production page {meta['file']}")
                expected_can = f"{expected_base_url}/" if meta["file"] == "index.html" else f"{expected_base_url}/{meta['file']}"
                if inspector.canonical != expected_can:
                    errors.append(f"[{label}] Canonical mismatch on {meta['file']}: got '{inspector.canonical}', expected '{expected_can}'")
                if not inspector.json_ld_raw:
                    errors.append(f"[{label}] Missing JSON-LD on {meta['file']}")
                else:
                    try:
                        parsed_ld = json.loads(inspector.json_ld_raw)
                        for node in parsed_ld.get("@graph", []):
                            t = node.get("@type")
                            if isinstance(t, list):
                                schema_types_seen.update(t)
                            elif isinstance(t, str):
                                schema_types_seen.add(t)
                            if isinstance(node.get("offers"), dict):
                                schema_types_seen.add("Offer")
                    except json.JSONDecodeError as exc:
                        errors.append(f"[{label}] Invalid JSON-LD on {meta['file']}: {exc}")
            else:
                if "noindex" not in inspector.robots_meta:
                    errors.append(f"[{label}] 404.html should keep noindex robots tag.")
        else:
            if "noindex" not in inspector.robots_meta:
                errors.append(f"[{label}] Preview page {meta['file']} missing noindex safeguard.")

    if is_prod:
        required_schema = {"Organization", "LocalBusiness", "Person", "WebSite", "WebPage", "Product", "BreadcrumbList", "ImageObject", "VideoObject", "Service", "FAQPage", "Offer"}
        missing_schema = sorted(required_schema - schema_types_seen)
        if missing_schema:
            errors.append(f"[{label}] Missing JSON-LD schema types across site: {missing_schema}")

    titles = [p.title.strip() for p in parsed_pages.values()]
    descs = [p.desc.strip() for p in parsed_pages.values()]
    if len(titles) != len(set(titles)):
        errors.append(f"[{label}] Duplicate <title> tags found across pages.")
    if len(descs) != len(set(descs)):
        errors.append(f"[{label}] Duplicate <meta name='description'> tags found across pages.")

    # 3. Verify all internal links & assets resolve cleanly
    for fname, p in parsed_pages.items():
        for raw_link in p.links:
            if raw_link.startswith(("http://", "https://", "tel:", "mailto:")):
                continue
            path_part, _, frag = raw_link.partition("#")
            if is_prod and path_part:
                if base_path and not path_part.startswith(base_path + "/") and path_part != base_path + "/":
                    errors.append(f"[{label}] Link missing base_path '{base_path}' on {fname}: {raw_link}")
                    continue
                rel = path_part[len(base_path):].lstrip("/") if base_path else path_part.lstrip("/")
                if not rel:
                    rel = "index.html"
            else:
                rel = path_part or fname

            target_path = build_dir / rel
            if not target_path.is_file():
                errors.append(f"[{label}] Broken internal link/asset on {fname}: '{raw_link}' -> {target_path}")
            elif frag and rel in parsed_pages and frag not in parsed_pages[rel].ids:
                errors.append(f"[{label}] Broken fragment '#{frag}' on {fname} -> {rel}")

    # 4. Verify robots.txt, sitemaps (page + image + video), llms, manifest
    robots_txt = (build_dir / "robots.txt").read_text(encoding="utf-8")
    if is_prod:
        if "Disallow: /" in robots_txt and "User-agent: *\nAllow: /" not in robots_txt:
            errors.append(f"[{label}] Production robots.txt disallows crawling.")
        for needed in ("Googlebot", "Bingbot", "OAI-SearchBot", f"Sitemap: {expected_base_url}/sitemap.xml", f"Sitemap: {expected_base_url}/sitemap-images.xml", f"Sitemap: {expected_base_url}/sitemap-videos.xml"):
            if needed not in robots_txt:
                errors.append(f"[{label}] Production robots.txt missing '{needed}'.")

        for sm_name in ("sitemap.xml", "sitemap-images.xml", "sitemap-videos.xml"):
            sm_file = build_dir / sm_name
            if not sm_file.is_file():
                errors.append(f"[{label}] Missing {sm_name} in production.")
            else:
                ET.parse(sm_file)

        if (build_dir / "sitemap.xml").is_file():
            locs = [el[0].text for el in ET.parse(build_dir / "sitemap.xml").getroot()]
            expected_locs = {p.canonical for fn, p in parsed_pages.items() if fn != "404.html"}
            if set(locs) != expected_locs or len(locs) != len(expected_locs):
                errors.append(f"[{label}] sitemap.xml URLs do not match canonicals of all 20 public pages.")
    else:
        if "Disallow: /" not in robots_txt:
            errors.append(f"[{label}] Preview robots.txt must disallow indexing.")
        for sm_name in ("sitemap.xml", "sitemap-images.xml", "sitemap-videos.xml"):
            if (build_dir / sm_name).exists():
                errors.append(f"[{label}] Preview build should not contain {sm_name} without real domain.")

    manifest = json.loads((build_dir / "manifest.webmanifest").read_text(encoding="utf-8"))
    if is_prod:
        exp_start = f"{base_path}/" if base_path else "/"
        if manifest["start_url"] != exp_start:
            errors.append(f"[{label}] manifest.webmanifest start_url '{manifest['start_url']}' != '{exp_start}'")

    return {"label": label, "is_production": is_prod, "base_url": expected_base_url, "pages": len(parsed_pages), "errors": errors, "stats": stats}


def verify_repo_detector() -> list[str]:
    errs = []
    gh = detect_repo_metadata("https://github.com/vijaytest/school-bell-india.git")
    if gh["hostingProvider"] != "github-pages" or gh["candidatePagesURL"] != "https://vijaytest.github.io/school-bell-india":
        errs.append(f"GitHub auto-detection mismatch: {gh}")
    gl = detect_repo_metadata("https://gitlab.com/vijaygroup/school-bell")
    if gl["hostingProvider"] != "gitlab-pages" or gl["candidatePagesURL"] != "https://vijaygroup.gitlab.io/school-bell":
        errs.append(f"GitLab auto-detection mismatch: {gl}")
    return errs


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify Vijay School Bell build integrity & SEO.")
    parser.add_argument("--skip-hosting-sim", action="store_true", help="Skip temporary root/subdirectory simulation tests")
    args = parser.parse_args()

    config = json.loads((ROOT / "site.config.json").read_text(encoding="utf-8"))
    active_target = resolve_deployment_target(config)
    dist_dir = ROOT / config["build"]["outputDir"]
    if not dist_dir.is_dir():
        build_site()

    results = [verify_directory(dist_dir, active_target.base_url, label="active_dist")]
    repo_errs = verify_repo_detector()
    if repo_errs:
        results[0]["errors"].extend(repo_errs)

    if not args.skip_hosting_sim:
        with tempfile.TemporaryDirectory() as tmp_root:
            root_out = Path(tmp_root) / "root_site"
            sub_out = Path(tmp_root) / "sub_site"
            gl_out = Path(tmp_root) / "gl_unique_site"
            build_site(cli_base_url="https://vijay-root-verify.in", out_override=str(root_out))
            build_site(cli_base_url="https://vijay-sub-verify.github.io/school-bell-demo", out_override=str(sub_out))
            build_site(cli_base_url="https://school-bell-u123.gitlab.io", out_override=str(gl_out))
            results.append(verify_directory(root_out, "https://vijay-root-verify.in", label="sim_root_custom_domain"))
            results.append(verify_directory(sub_out, "https://vijay-sub-verify.github.io/school-bell-demo", label="sim_subdirectory"))
            results.append(verify_directory(gl_out, "https://school-bell-u123.gitlab.io", label="sim_gitlab_unique"))

    all_errors = [err for res in results for err in res["errors"]]
    report_json = {
        "timestamp": datetime.now().isoformat(),
        "passed": len(all_errors) == 0,
        "runs": results,
    }
    (ROOT / "reports" / "verification_report.json").write_text(json.dumps(report_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    md_lines = [
        "# Build & SEO Verification Report",
        "",
        f"- **Timestamp:** {report_json['timestamp']}",
        f"- **Overall Status:** {'PASS (0 errors)' if report_json['passed'] else f'FAIL ({len(all_errors)} errors)'}",
        "",
    ]
    for r in results:
        md_lines.append(f"## Check: `{r['label']}` ({'Production' if r['is_production'] else 'Preview'} — {r['base_url'] or 'local'})")
        md_lines.append(f"- Pages Checked: **{r['pages']}** | Errors: **{len(r['errors'])}**")
        if r["errors"]:
            md_lines.extend([f"  - ERROR: {e}" for e in r["errors"]])
        md_lines.append("")

    md_lines.append("## Page Word Count & Title Audit (Active Build)")
    md_lines.append("| Page | Kind | Article Words | Title |")
    md_lines.append("|---|---|---:|---|")
    for st in results[0]["stats"]:
        md_lines.append(f"| `{st['file']}` | {st['kind']} | {st['article_words']} | {st['title']} |")

    (ROOT / "reports" / "BUILD_VERIFICATION_REPORT.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    if all_errors:
        print("VERIFICATION FAILED:")
        for e in all_errors:
            print(" -", e)
        raise SystemExit(1)
    print(f"VERIFICATION PASSED ({len(results)} checks, {results[0]['pages']} pages verified, 0 errors).")


if __name__ == "__main__":
    main()
