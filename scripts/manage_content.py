"""Content, Feature, Contact, SEO, and Page Management Automation."""

from __future__ import annotations

import argparse
import json
import re
import shutil
from datetime import datetime
from pathlib import Path

from build import build_site

ROOT = Path(__file__).resolve().parent.parent


def backup_source_file(path: Path) -> None:
    bdir = ROOT / "_backup_edits" / datetime.now().strftime("%Y%m%d_%H%M%S")
    bdir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, bdir / path.name)


def add_feature(category_id: str, name: str, hi: str, desc: str) -> None:
    fpath = ROOT / "data" / "features.json"
    data = json.loads(fpath.read_text(encoding="utf-8"))
    cat = next((c for c in data["categories"] if c["id"] == category_id), None)
    if not cat:
        raise SystemExit(f"Unknown feature category '{category_id}'. Available: {[c['id'] for c in data['categories']]}")
    cat["features"].append({"name": name.strip(), "hi": hi.strip(), "desc": desc.strip()})
    fpath.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    build_site()
    print(f"Added feature '{name}' to '{category_id}' and rebuilt site.")


def add_page_or_article(slug: str, title: str, h1: str, desc: str, md_file: str, kind: str = "utility", lang: str = "hi-IN", breadcrumb: str = "", hero: str = "front") -> None:
    if not re.fullmatch(r"[a-z0-9-]+", slug):
        raise SystemExit("Slug must contain lowercase letters, digits, and hyphens only.")
    src_md = Path(md_file)
    if not src_md.is_file():
        raise SystemExit(f"Markdown file not found: {src_md}")

    dest_md = ROOT / "content" / f"{slug}.md"
    shutil.copy2(src_md, dest_md)

    seo_path = ROOT / "data" / "seo.json"
    seo = json.loads(seo_path.read_text(encoding="utf-8"))
    seo["pages"][slug] = {
        "file": f"{slug}.html",
        "kind": kind,
        "lang": lang,
        "breadcrumb": breadcrumb or h1,
        "tag": "SCHOOL BELL ARTICLE" if kind == "article" else "INFORMATION",
        "title": title.strip(),
        "h1": h1.strip(),
        "description": desc.strip(),
        "heroImage": hero,
        "related": ["index", "india", "demo"],
    }
    seo_path.write_text(json.dumps(seo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if kind == "article":
        art_path = ROOT / "data" / "articles.json"
        arts = json.loads(art_path.read_text(encoding="utf-8"))
        arts["articles"].append({"slug": slug, "file": f"{slug}.html", "title": h1.strip()})
        art_path.write_text(json.dumps(arts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    elif kind == "utility":
        nav_path = ROOT / "data" / "navigation.json"
        nav = json.loads(nav_path.read_text(encoding="utf-8"))
        if not any(i["slug"] == slug for i in nav["supporting"]):
            nav["supporting"].append({"slug": slug, "file": f"{slug}.html", "label": breadcrumb or h1})
            nav_path.write_text(json.dumps(nav, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    build_site()
    print(f"Added {kind} '{slug}.html' and rebuilt website + sitemaps.")


def update_contact(phone: str = "", whatsapp: str = "", address: str = "", email: str = "") -> None:
    cfg_path = ROOT / "site.config.json"
    cnt_path = ROOT / "data" / "contact.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    cnt = json.loads(cnt_path.read_text(encoding="utf-8"))

    if phone:
        clean_p = re.sub(r"\D", "", phone)[-10:]
        cfg["phoneNumber"] = clean_p
        cfg["internationalPhone"] = f"+91{clean_p}"
        cnt["phoneDisplay"] = clean_p
        cnt["phoneInternational"] = f"+91{clean_p}"
        cnt["telHref"] = f"tel:+91{clean_p}"
    if whatsapp:
        clean_w = re.sub(r"\D", "", whatsapp)
        if len(clean_w) == 10:
            clean_w = "91" + clean_w
        cfg["whatsappNumber"] = clean_w
        cfg["whatsappURL"] = f"https://wa.me/{clean_w}"
        cnt["whatsappNumber"] = clean_w
        cnt["whatsappHref"] = f"https://wa.me/{clean_w}"
    if address:
        cfg["businessAddress"] = address.strip()
        cnt["address"] = address.strip()
    if email:
        cfg["contactEmail"] = email.strip()
        cnt["email"] = email.strip()

    cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    cnt_path.write_text(json.dumps(cnt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    build_site()
    print("Updated contact details in site.config.json & data/contact.json and rebuilt site.")


def update_seo_meta(page: str, title: str = "", desc: str = "", related: str = "") -> None:
    seo_path = ROOT / "data" / "seo.json"
    seo = json.loads(seo_path.read_text(encoding="utf-8"))
    if page not in seo["pages"]:
        raise SystemExit(f"Page '{page}' not found in data/seo.json")
    if title:
        seo["pages"][page]["title"] = title.strip()
    if desc:
        seo["pages"][page]["description"] = desc.strip()
    if related:
        seo["pages"][page]["related"] = [r.strip() for r in related.split(",") if r.strip()]
    seo_path.write_text(json.dumps(seo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    build_site()
    print(f"Updated SEO/internal links for '{page}' and rebuilt site.")


def update_page_content(page: str, md_file: str) -> None:
    target_md = ROOT / "content" / f"{page}.md"
    if not target_md.is_file():
        raise SystemExit(f"Page content file not found: {target_md}")
    new_md = Path(md_file)
    if not new_md.is_file():
        raise SystemExit(f"Source markdown file not found: {new_md}")
    backup_source_file(target_md)
    shutil.copy2(new_md, target_md)
    build_site()
    print(f"Backed up old {page}.md, applied new content, and rebuilt site.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Content, Feature, Contact & SEO Management CLI.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_feat = sub.add_parser("add-feature")
    p_feat.add_argument("--category", required=True, choices=["zones-modes", "calendar-timetable", "staff-audio", "hardware-control"])
    p_feat.add_argument("--name", required=True)
    p_feat.add_argument("--hi", required=True)
    p_feat.add_argument("--desc", required=True)

    p_page = sub.add_parser("add-page")
    p_page.add_argument("--slug", required=True)
    p_page.add_argument("--title", required=True)
    p_page.add_argument("--h1", required=True)
    p_page.add_argument("--desc", required=True)
    p_page.add_argument("--md-file", required=True)
    p_page.add_argument("--kind", default="utility", choices=["utility", "article"])
    p_page.add_argument("--lang", default="hi-IN")
    p_page.add_argument("--breadcrumb", default="")

    p_cnt = sub.add_parser("update-contact")
    p_cnt.add_argument("--phone", default="")
    p_cnt.add_argument("--whatsapp", default="")
    p_cnt.add_argument("--address", default="")
    p_cnt.add_argument("--email", default="")

    p_seo = sub.add_parser("update-seo")
    p_seo.add_argument("--page", required=True)
    p_seo.add_argument("--title", default="")
    p_seo.add_argument("--desc", default="")
    p_seo.add_argument("--related", default="")

    p_upd = sub.add_parser("update-page")
    p_upd.add_argument("--page", required=True)
    p_upd.add_argument("--md-file", required=True)

    sub.add_parser("rebuild", help="Rebuild website and regenerate all SEO artifacts")

    args = parser.parse_args()
    if args.cmd == "add-feature":
        add_feature(args.category, args.name, args.hi, args.desc)
    elif args.cmd == "add-page":
        add_page_or_article(args.slug, args.title, args.h1, args.desc, args.md_file, args.kind, args.lang, args.breadcrumb)
    elif args.cmd == "update-contact":
        update_contact(args.phone, args.whatsapp, args.address, args.email)
    elif args.cmd == "update-seo":
        update_seo_meta(args.page, args.title, args.desc, args.related)
    elif args.cmd == "update-page":
        update_page_content(args.page, args.md_file)
    elif args.cmd == "rebuild":
        build_site()


if __name__ == "__main__":
    main()
