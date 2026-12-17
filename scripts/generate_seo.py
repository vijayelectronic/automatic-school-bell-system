"""Standalone SEO file regenerator and keyword-to-page mapping report generator."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from build import build_site

ROOT = Path(__file__).resolve().parent.parent


def generate_keyword_mapping_report() -> None:
    csv_path = ROOT / "seo" / "Keywords_India.csv"
    seo_data = json.loads((ROOT / "data" / "seo.json").read_text(encoding="utf-8"))
    rows: list[dict] = []
    with csv_path.open("r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(r)

    extra_terms = [
        ("india.html", "अनुसंधानित", "Automatic School Bell Price in India", "कॉन्फ़िगरेशन व पिनकोड आधारित कोटेशन तुलना"),
        ("india.html", "अनुसंधानित", "Programmable School Bell Timer / Controller", "साधारण टाइमर बनाम MP3 वॉइस बेल अंतर"),
        ("india.html", "अनुसंधानित", "Automatic College Bell System", "कॉलेज व कोचिंग संस्थान के लिए शेड्यूल"),
        ("index.html", "अनुसंधानित", "Electronic School Bell / School Bell Automation System", "3-ज़ोन व ऑफलाइन फीचर्स देखें"),
        ("demo.html", "अनुसंधानित", "School Bell Ka Price / स्कूल बेल मशीन की कीमत", "लिखित कोटेशन व डेमो के लिए पूछें"),
        ("settings.html", "अनुसंधानित", "स्कूल बेल सिस्टम कैसे काम करता है / Automatic School Bell Kaise Lagaye", "VGA, USB, 192.168.4.1 स्टेप्स पढ़ें"),
        ("demo.html", "अनुसंधानित", "स्कूल बेल मशीन कहाँ मिलेगी / School Bell Supplier & Dealer", "विजय इलेक्ट्रॉनिक्स उन्नाव से पिनकोड पुष्टि करें"),
        ("zones.html", "अनुसंधानित", "Multi Zone School Bell System", "जूनियर, सीनियर, प्राइमरी स्पीकर ग्रुप समझें"),
    ]

    by_page: dict[str, list[tuple[str, str, str]]] = {}
    for r in rows:
        p = r["Page"].strip()
        by_page.setdefault(p, []).append((r["Role"].strip(), r["Search phrase"].strip(), r["Visitor action"].strip()))
    for p, role, phrase, action in extra_terms:
        by_page.setdefault(p, []).append((role, phrase, action))

    md = [
        "# All-India Keyword-to-Page Mapping Report",
        "",
        f"Total CSV Search Phrases Mapped: **{len(rows)}** + **{len(extra_terms)}** Additional Researched India/Hindi/Hinglish Queries = **{len(rows) + len(extra_terms)}** mapped queries.",
        "",
        "> Note: Phrases are mapped by natural user intent across dedicated pages (no keyword stuffing, no hidden text, no duplicate city pages).",
        "",
    ]

    map_csv_rows = [("Page", "Title", "Role", "Search Phrase", "Visitor Action")]
    for slug, meta in seo_data["pages"].items():
        fname = meta["file"]
        items = by_page.get(fname, [])
        if not items and meta["kind"] == "utility":
            continue
        md.append(f"## `{fname}` — {meta['title']}")
        md.append(f"- **Primary Keyword:** `{meta.get('primaryKeyword', '')}`")
        md.append("| Role | Search Phrase | Intended Visitor Action |")
        md.append("|---|---|---|")
        for role, phrase, action in items:
            md.append(f"| {role} | {phrase} | {action} |")
            map_csv_rows.append((fname, meta["title"], role, phrase, action))
        md.append("")

    (ROOT / "seo" / "KEYWORD_PAGE_MAPPING.md").write_text("\n".join(md), encoding="utf-8")
    with (ROOT / "seo" / "keyword_mapping.csv").open("w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(map_csv_rows)
    print(f"Generated keyword mapping report ({len(map_csv_rows)-1} rows).")


def main() -> None:
    generate_keyword_mapping_report()
    build_site()


if __name__ == "__main__":
    main()
