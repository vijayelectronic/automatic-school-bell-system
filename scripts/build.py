"""Static Website & Technical SEO Generator for Vijay Electronics — Automatic School Voice Bell System."""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from url_utils import ResolvedTarget, absolute_url, asset_href, page_href, resolve_deployment_target

ROOT = Path(__file__).resolve().parent.parent


def load_json(rel_path: str) -> Any:
    return json.loads((ROOT / rel_path).read_text(encoding="utf-8"))


def count_meaningful_words(text: str) -> int:
    return len([w for w in text.split() if re.search(r"[\u0900-\u097FA-Za-z0-9]", w)])


def inline_md(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = escaped.replace("  \n", "<br>")
    return escaped


def page_lastmod_iso(page_key: str) -> str:
    """Derive actual last modification date from source files without changing timestamps unnecessarily."""
    candidates = [
        ROOT / "content" / f"{page_key}.md",
        ROOT / "data" / "seo.json",
    ]
    mtimes = [p.stat().st_mtime for p in candidates if p.is_file()]
    ts = max(mtimes) if mtimes else datetime.now(timezone.utc).timestamp()
    return datetime.fromtimestamp(ts, tz=timezone.utc).date().isoformat()


def render_markdown_body(raw_md: str, page_key: str, gallery_map: dict, target: ResolvedTarget, inserts: dict) -> tuple[str, str, int]:
    """Convert Markdown article into semantic HTML sections, sticky TOC HTML, and article word count."""
    raw_stripped = raw_md.strip()
    parts = raw_stripped.split("\n## ")
    intro_block = parts[0]
    sections = parts[1:]

    intro_lines = intro_block.split("\n", 1)
    intro_body = intro_lines[1].strip() if len(intro_lines) > 1 else ""

    html_parts: list[str] = []
    if intro_body:
        for para in intro_body.split("\n\n"):
            p = para.strip()
            if p:
                html_parts.append(f"<p>{inline_md(p)}</p>")

    toc_links: list[str] = []
    for idx, sec in enumerate(sections, start=1):
        sec_lines = sec.split("\n", 1)
        sec_title = sec_lines[0].strip()
        sec_body = sec_lines[1].strip() if len(sec_lines) > 1 else ""
        sec_id = f"s{idx}"
        toc_links.append(f'<a href="#{sec_id}">{html.escape(sec_title)}</a>')

        sec_html = [f'<section id="{sec_id}"><h2>{html.escape(sec_title)}</h2>']
        for block in sec_body.split("\n\n"):
            b = block.strip()
            if not b:
                continue
            if b.startswith("### "):
                sub_title = b[4:].strip()
                sec_html.append(f"<h3>{html.escape(sub_title)}</h3>")
            elif all(line.lstrip().startswith("- ") for line in b.splitlines() if line.strip()):
                items = "".join(f"<li>{inline_md(line.lstrip()[2:].strip())}</li>" for line in b.splitlines() if line.strip())
                sec_html.append(f"<ul>{items}</ul>")
            else:
                sec_html.append(f"<p>{inline_md(b)}</p>")

        if str(idx) in inserts:
            img_id = inserts[str(idx)]
            if img_id in gallery_map:
                sec_html.append(render_figure(gallery_map[img_id], target, hero=False, lightbox=True))

        sec_html.append("</section>")
        html_parts.append("".join(sec_html))

    raw_words = count_meaningful_words(raw_stripped)
    return "".join(html_parts), "".join(toc_links), raw_words


def render_figure(item: dict, target: ResolvedTarget, hero: bool = False, lightbox: bool = True) -> str:
    """Render accessible <figure> preserving exact original image dimensions and object-fit: contain."""
    src_orig = asset_href(item["src"], target)
    w = item["width"]
    h = item["height"]
    alt = html.escape(item.get("altHi") or item.get("altEn") or "")
    cap = html.escape(item.get("captionHi") or item.get("captionEn") or "")
    loading_attr = 'fetchpriority="high"' if hero else 'loading="lazy"'
    extra_cls = ' class="portrait"' if item["id"] == "vijay" else ""

    if item.get("opt640") and item.get("opt1200"):
        s640 = asset_href(item["opt640"], target)
        s1200 = asset_href(item["opt1200"], target)
        img_tag = (
            f'<picture>'
            f'<source type="image/webp" srcset="{s640} 640w, {s1200} 1200w" sizes="(max-width: 700px) 94vw, 760px">'
            f'<img{extra_cls} width="{w}" height="{h}" {loading_attr} decoding="async" src="{src_orig}" alt="{alt}">'
            f'</picture>'
        )
    elif item.get("opt640"):
        s640 = asset_href(item["opt640"], target)
        img_tag = (
            f'<img{extra_cls} width="{w}" height="{h}" {loading_attr} decoding="async" '
            f'srcset="{s640} 640w, {src_orig} {w}w" sizes="(max-width: 700px) 94vw, 560px" '
            f'src="{src_orig}" alt="{alt}">'
        )
    else:
        img_tag = f'<img{extra_cls} width="{w}" height="{h}" {loading_attr} decoding="async" src="{src_orig}" alt="{alt}">'

    if lightbox:
        link_open = f'<a href="{src_orig}" data-lightbox="1" data-alt="{alt}" data-caption="{cap}">'
        link_close = "</a>"
    else:
        link_open, link_close = "", ""

    return f"<figure>{link_open}{img_tag}{link_close}<figcaption>{cap}</figcaption></figure>"


def render_sample_tabs(page_key: str) -> str:
    note = "उदाहरण प्रदर्शन (यह मशीन का लाइव कंट्रोल पैनल नहीं है):"
    return f"""<section class="section-card" aria-labelledby="demo-tabs-title">
  <h2 id="demo-tabs-title" class="section-heading">दोपहर 12 बजे किसकी छुट्टी? • स्कूल बेल मोड उदाहरण</h2>
  <p class="section-sub">{note} विंग या कार्यक्रम चुनकर देखें कि अलग-अलग स्थितियों में किस समय क्या सूचना बजती है।</p>
  <div class="tabs" role="group" aria-label="स्कूल बेल शेड्यूल उदाहरण">
    <button type="button" data-tab="0" aria-pressed="true">जूनियर विंग</button>
    <button type="button" data-tab="1" aria-pressed="false">सीनियर विंग</button>
    <button type="button" data-tab="2" aria-pressed="false">PTM मीटिंग</button>
    <button type="button" data-tab="3" aria-pressed="false">परीक्षा मोड</button>
  </div>
  <div class="events-grid" id="events" aria-live="polite">
    <div class="event-card"><b>07:55</b><span>सुबह प्रार्थना की तैयारी संदेश</span></div>
    <div class="event-card"><b>08:20</b><span>ज़ीरो पीरियड हाज़िरी का संदेश</span></div>
    <div class="event-card"><b>12:00</b><span>जूनियर विंग की छुट्टी (Zone 1)</span></div>
  </div>
</section>"""


def render_gallery_strip(gallery_items: list[dict], target: ResolvedTarget, show_all: bool = False) -> str:
    if show_all:
        groups = [
            ("original-product", "1. मूल उत्पाद फ़ोटो (Uncropped Original Hardware)"),
            ("demo-screenshots", "2. असली कंट्रोलर व मोबाइल इंटरफ़ेस स्क्रीनशॉट"),
            ("owner", "3. संचालक परिचय"),
            ("school-illustrations", "4. स्कूल स्थिति उदाहरण चित्र (Illustrative Scenes)"),
        ]
        blocks = []
        for cat, heading in groups:
            items = [g for g in gallery_items if g.get("category") == cat]
            if not items:
                continue
            cards = []
            for item in items:
                badge = (
                    '<span class="badge-pill badge-original">Original Photo</span>'
                    if cat == "original-product"
                    else '<span class="badge-pill badge-ui">Genuine Unit UI</span>'
                    if cat == "demo-screenshots"
                    else '<span class="badge-pill">Scene</span>'
                )
                src_orig = asset_href(item["src"], target)
                alt = html.escape(item.get("altHi") or "")
                cap = html.escape(item.get("captionHi") or "")
                box_cls = "img-box" if cat in ("original-product", "demo-screenshots", "owner") else "img-box scene-box"
                img_src = asset_href(item.get("opt640") or item["src"], target)
                cards.append(
                    f'<figure class="gallery-card">'
                    f'<a class="{box_cls}" href="{src_orig}" data-lightbox="1" data-alt="{alt}" data-caption="{cap}">'
                    f'<img width="{item["width"]}" height="{item["height"]}" loading="lazy" decoding="async" src="{img_src}" alt="{alt}">'
                    f'</a>'
                    f'<figcaption>{badge}<br>{cap}</figcaption>'
                    f'</figure>'
                )
            blocks.append(f'<section class="section-card"><h2 class="section-heading">{html.escape(heading)}</h2><div class="gallery-grid">{"".join(cards)}</div></section>')
        return "".join(blocks)

    featured_ids = {"front", "back", "working-demo", "profiles", "junior-table", "zone-master", "system-time"}
    items = [g for g in gallery_items if g["id"] in featured_ids]
    cards = []
    for item in items:
        cat = item["category"]
        badge = '<span class="badge-pill badge-original">Original Hardware</span>' if cat == "original-product" else '<span class="badge-pill badge-ui">Genuine Demo UI</span>'
        src_orig = asset_href(item["src"], target)
        alt = html.escape(item.get("altHi") or "")
        cap = html.escape(item.get("captionHi") or "")
        img_src = asset_href(item.get("opt640") or item["src"], target)
        cards.append(
            f'<figure class="gallery-card">'
            f'<a class="img-box" href="{src_orig}" data-lightbox="1" data-alt="{alt}" data-caption="{cap}">'
            f'<img width="{item["width"]}" height="{item["height"]}" loading="lazy" decoding="async" src="{img_src}" alt="{alt}">'
            f'</a>'
            f'<figcaption>{badge}<br>{cap}</figcaption>'
            f'</figure>'
        )
    all_gal_url = page_href("image-gallery.html", target)
    return f"""<section class="section-card" aria-labelledby="prod-gallery-title">
  <h2 id="prod-gallery-title" class="section-heading">असली मशीन व स्क्रीनशॉट गैलरी • Original Hardware &amp; Live UI</h2>
  <p class="section-sub">विजय इलेक्ट्रॉनिक्स उन्नाव की असली स्कूल बेल मशीन (फ्रंट/रियर पैनल) और 192.168.4.1 कंट्रोल स्क्रीनशॉट — बिना किसी बदलाव के, पूरा आकार देखने के लिए फ़ोटो पर क्लिक करें।</p>
  <div class="gallery-grid">{"".join(cards)}</div>
  <p style="margin-top:16px;margin-bottom:0"><a class="btn btn-navy btn-sm" href="{all_gal_url}">पूरी इमेज गैलरी देखें (18 फ़ोटो) →</a></p>
</section>"""


def render_features_and_specs(features_data: dict, products_data: dict, show_process: bool = False) -> str:
    cats = features_data["categories"]
    tab_btns = ['<button type="button" data-fcat="all" aria-pressed="true">सभी विशेषताएँ</button>']
    panels = []
    for cat in cats:
        cid = cat["id"]
        tab_btns.append(f'<button type="button" data-fcat="{cid}" aria-pressed="false">{html.escape(cat["titleHi"])}</button>')
        cards = "".join(
            f'<div class="feature-item"><h3>{html.escape(f["hi"])}</h3><p><strong>{html.escape(f["name"])}</strong> — {html.escape(f["desc"])}</p></div>'
            for f in cat["features"]
        )
        panels.append(f'<div data-fpanel="{cid}"><h3 style="margin:20px 0 12px;color:#06182c">{html.escape(cat["titleHi"])} ({html.escape(cat["titleEn"])})</h3><div class="feature-grid">{cards}</div></div>')

    spec_rows = "".join(
        f'<tr><td><strong>{html.escape(s["hindiSpec"])}</strong><br><small>{html.escape(s["spec"])}</small></td><td>{html.escape(s["value"])}</td><td>{html.escape(s["note"])}</td></tr>'
        for s in products_data["specifications"]
    )

    process_html = ""
    if show_process:
        process_html = """<section class="section-card" aria-labelledby="process-title">
  <h2 id="process-title" class="section-heading">ऑटोमैटिक स्कूल बेल कैसे काम करती है? • 4 चरण</h2>
  <p class="section-sub">एक बार सेटिंग सेव होने के बाद रोज़ कंप्यूटर या इंटरनेट के बिना पूरी व्यवस्था स्वतः चलती है।</p>
  <div class="steps-grid">
    <div class="step-card"><span class="step-num">1</span><h3>समय और विंग चुनें</h3><p>VGA मॉनिटर + USB माउस या फोन Wi-Fi (192.168.4.1) से Junior, Senior व Primary का समय सेट करें।</p></div>
    <div class="step-card"><span class="step-num">2</span><h3>MP3 आवाज़ मिलाएँ</h3><p>प्रार्थना, हाज़िरी, लंच, छुट्टी और 7 स्टाफ कॉल के लिए 1–999 में से अपनी MP3 रिकॉर्डिंग चुनें।</p></div>
    <div class="step-card"><span class="step-num">3</span><h3>PA सिस्टम से जोड़ें</h3><p>फ्रंट Audio Jack से स्कूल एम्पलीफायर जोड़ें। संगत सेटअप में रियर AC सॉकेट 5 सेकंड पहले ऑन होता है।</p></div>
    <div class="step-card"><span class="step-num">4</span><h3>ऑफलाइन संचालन</h3><p>बैटरी बैकअप RTC घड़ी, रविवार/30 विशेष छुट्टियाँ और Summer/Winter प्रोफाइल रोज़ अपने आप चलते हैं।</p></div>
  </div>
</section>"""

    return f"""<section class="section-card" aria-labelledby="features-title">
  <h2 id="features-title" class="section-heading">सत्यापित उत्पाद विशेषताएँ • Verified Product Features</h2>
  <p class="section-sub">प्रलेखित डेमो मॉडल और मूल हार्डवेयर के अनुसार स्कूल, कॉलेज व कोचिंग संस्थानों के लिए सभी मुख्य सुविधाएँ।</p>
  <div class="tabs feature-tabs" role="group" aria-label="फीचर श्रेणी चुनें">{"".join(tab_btns)}</div>
  {"".join(panels)}
</section>
{process_html}
<section class="section-card" aria-labelledby="specs-title">
  <h2 id="specs-title" class="section-heading">उत्पाद तकनीकी विनिर्देश • Product Specifications</h2>
  <p class="section-sub">{html.escape(products_data["disclaimerHindi"])}</p>
  <div class="table-wrap">
    <table>
      <thead><tr><th>विवरण / Parameter</th><th>प्रलेखित क्षमता / Documented Spec</th><th>टिप्पणी / Verification Note</th></tr></thead>
      <tbody>{spec_rows}</tbody>
    </table>
  </div>
</section>"""


def page_videos(videos_data: dict, page_key: str) -> list[dict]:
    items = []
    for v in videos_data.get("videos", []):
        allowed = v.get("pages")
        if page_key == "video-gallery" or not allowed or page_key in allowed:
            items.append(v)
    return items


def render_video_block(videos_data: dict, target: ResolvedTarget, page_key: str) -> str:
    blocks = []
    for idx, v in enumerate(page_videos(videos_data, page_key)):
        v_src = asset_href(v["src"], target)
        p_src = asset_href(v["poster"], target)
        cls = "movie movie-vertical" if v.get("orientation") == "vertical" or v["height"] > v["width"] else "movie"
        anchor_id = "film" if idx == 0 else f"film-{v['id']}"

        seo_box = ""
        if v.get("seoSummaryHi") or v.get("seoBullets") or v.get("transcriptHi"):
            bullets_html = ""
            if v.get("seoBullets"):
                bullets_html = "<ul>" + "".join(f"<li>{html.escape(b)}</li>" for b in v["seoBullets"]) + "</ul>"
            trans_html = ""
            if v.get("transcriptHi"):
                trans_html = f'<div class="video-transcript"><strong>वीडियो संवाद (Transcript):</strong> “{html.escape(v["transcriptHi"])}”</div>'
            seo_head = html.escape(v.get("seoHeadingHi") or "वीडियो सारांश व मुख्य बिंदु")
            seo_sum = f"<p>{html.escape(v['seoSummaryHi'])}</p>" if v.get("seoSummaryHi") else ""
            seo_box = f'<div class="video-seo-box"><h3>{seo_head}</h3>{seo_sum}{bullets_html}{trans_html}</div>'

        blocks.append(
            f'<section class="{cls}" id="{anchor_id}" aria-labelledby="vid-{v["id"]}">'
            f'<video width="{v["width"]}" height="{v["height"]}" controls preload="none" playsinline poster="{p_src}" aria-label="{html.escape(v["titleHi"])}" src="{v_src}"></video>'
            f'<div><span class="hero-tag">{html.escape(v["durationDisplay"])}</span>'
            f'<h2 id="vid-{v["id"]}">{html.escape(v["titleHi"])}</h2>'
            f'<p>{html.escape(v["descriptionHi"])}</p>'
            f'<p style="font-size:14.5px;color:#b8d0e4">{html.escape(v["descriptionEn"])}</p>'
            f'{seo_box}'
            f'</div></section>'
        )
    return "".join(blocks)


def render_faq_block(faq_data: dict) -> str:
    items = "".join(
        f'<details class="faq-item"><summary>{html.escape(it["q"])}</summary><p>{html.escape(it["a"])}</p></details>'
        for it in faq_data["items"]
    )
    return f"""<section class="section-card" aria-labelledby="faq-title">
  <h2 id="faq-title" class="section-heading">तकनीकी प्रश्नोत्तर • Frequently Asked Questions</h2>
  <p class="section-sub">स्कूल संचालकों, प्रधानाचार्यों और ऑडियो तकनीशियनों द्वारा पूछे जाने वाले प्रमुख सवाल।</p>
  <div class="faq-list">{items}</div>
</section>"""


def render_enquiry_form(contact_data: dict, target: ResolvedTarget, is_en: bool = False) -> str:
    priv_url = page_href("privacy-policy.html", target)
    heading = "Request a Free Demo or Quotation" if is_en else "फ्री डेमो व लिखित कोटेशन पूछताछ • WhatsApp मसौदा तैयार करें"
    sub = (
        "Enquiries from all Indian PIN codes are welcome. Delivery, pricing, and on-site demo/installation support are confirmed individually. Review the formatted draft before opening WhatsApp."
        if is_en
        else "भारत के किसी भी शहर और पिनकोड से पूछताछ करें। उन्नाव, कानपुर, लखनऊ में उपलब्धता अनुसार फ्री डेमो तथा अन्य शहरों के लिए लिखित कोटेशन व डिलीवरी पुष्टि की जाती है। नीचे विवरण भरकर पहले संदेश का मसौदा जाँचें।"
    )
    wa_num = contact_data["whatsappNumber"]
    tel_href = contact_data["telHref"]
    phone_disp = contact_data["phoneDisplay"]

    return f"""<form class="enquiry-form" id="request" data-wa="{wa_num}" aria-labelledby="form-heading">
  <h2 id="form-heading" class="section-heading">{heading}</h2>
  <p class="section-sub">{sub}</p>
  <div class="form-grid">
    <label>स्कूल / संस्थान का नाम *<input required id="school_name" maxlength="90" placeholder="जैसे सरस्वती विद्या मंदिर"></label>
    <label>संपर्क व्यक्ति (वैकल्पिक)<input id="contact_person" maxlength="60" placeholder="प्रधानाचार्य / प्रभारी नाम"></label>
    <label>शहर / City *<input required id="city" maxlength="60" placeholder="जैसे उन्नाव / कानपुर"></label>
    <label>जिला / District (वैकल्पिक)<input id="district" maxlength="60" placeholder="जैसे उन्नाव"></label>
    <label>राज्य / State (वैकल्पिक)<input id="state" maxlength="60" placeholder="जैसे उत्तर प्रदेश"></label>
    <label>Postal PIN Code (वैकल्पिक)<input id="postal" inputmode="numeric" maxlength="6" pattern="[1-9][0-9]{{5}}" placeholder="6 अंक (जैसे 209801)"></label>
    <label>विंग की संख्या / School Wings<select id="wing"><option>1 Wing (एकल परिसर)</option><option>2 Wings (जूनियर + सीनियर)</option><option>3 Wings (जूनियर + सीनियर + प्राइमरी)</option><option>3 से अधिक / तय करना है</option></select></label>
    <label>क्या एम्पलीफायर पहले से है?<select id="has_amp"><option>हाँ, एम्पलीफायर मौजूद है</option><option>नहीं, नया एम्पलीफायर भी चाहिए</option><option>जाँच कराकर तय करना है</option></select></label>
    <label>क्या स्पीकर पहले से लगे हैं?<select id="has_speakers"><option>हाँ, स्पीकर लाइन लगी है</option><option>नहीं, नए स्पीकर भी चाहिए</option><option>आंशिक रूप से लगे हैं</option></select></label>
    <label>आवश्यक मशीन संख्या / Quantity<select id="qty"><option>1 यूनिट</option><option>2 यूनिट</option><option>3+ यूनिट (मल्टी-कैंपस)</option></select></label>
    <label>आवश्यक सेवा / Service<select id="need"><option>फ्री डेमो और कोटेशन</option><option>केवल कंट्रोलर की कीमत / Quote</option><option>पूरा नया PA + बेल सेटअप</option><option>PIN कोड डिलीवरी व इंस्टॉलेशन जाँच</option><option>तकनीकी सहायता / Support</option></select></label>
    <label>कॉल का उपयुक्त समय (वैकल्पिक)<select id="call_time"><option>सुबह 10:00 – दोपहर 1:00</option><option>दोपहर 1:00 – शाम 4:00</option><option>शाम 4:00 – 7:00</option><option>किसी भी कार्य समय में</option></select></label>
  </div>
  <div class="hero-cta-row">
    <button type="submit" class="btn btn-gold">संदेश का मसौदा देखें • Preview WhatsApp Draft</button>
    <a class="btn btn-navy" href="{tel_href}">सीधे कॉल करें: {phone_disp}</a>
  </div>
  <div id="result" class="draft-box" hidden>
    <strong>अपना तैयार संदेश जाँचें (भेजने से पहले बदल सकते हैं):</strong>
    <pre id="draft"></pre>
    <a class="btn btn-whatsapp" id="send" target="_blank" rel="noopener noreferrer">WhatsApp खोलें और भेजें ↗</a>
  </div>
  <p style="margin:14px 0 0;font-size:14px;color:#455a6e"><strong>गोपनीयता:</strong> यह फॉर्म आपका डेटा किसी वेबसाइट सर्वर पर सहेजता नहीं है; संदेश केवल आपके ब्राउज़र में बनता है और आपकी क्लिक पर WhatsApp में खुलता है। छात्रों का निजी डेटा या मशीन PIN कभी न लिखें। <a href="{priv_url}">गोपनीयता नीति पढ़ें</a>।</p>
</form>"""


def render_sitemap_directory(seo_data: dict, nav_data: dict, target: ResolvedTarget) -> str:
    main_list = "".join(
        f'<li><a href="{page_href(item["file"], target)}">{html.escape(item["label"])}</a> — <small>{html.escape(seo_data["pages"][item["slug"]]["description"])}</small></li>'
        for item in nav_data["allMain"]
    )
    util_list = "".join(
        f'<li><a href="{page_href(item["file"], target)}">{html.escape(item["label"])}</a> — <small>{html.escape(seo_data["pages"][item["slug"]]["description"])}</small></li>'
        for item in nav_data["supporting"]
    )
    return f"""<section class="section-card">
  <h2 class="section-heading">12 मुख्य विस्तृत गाइड • Main Product &amp; SEO Guides</h2>
  <ul style="line-height:1.9">{main_list}</ul>
</section>
<section class="section-card">
  <h2 class="section-heading">उपयोगी सहायता व सूचनात्मक पेज • Supporting Pages</h2>
  <ul style="line-height:1.9">{util_list}</ul>
</section>"""


def build_json_ld(
    page_key: str,
    page_meta: dict,
    config: dict,
    contact_data: dict,
    videos_data: dict,
    gallery_data: dict,
    faq_data: dict,
    target: ResolvedTarget,
) -> list[dict]:
    org_id = absolute_url("", target) + "#organization"
    site_id = absolute_url("", target) + "#website"
    page_url = absolute_url(page_meta["file"], target)

    org_node: dict[str, Any] = {
        "@type": ["Organization", "LocalBusiness"],
        "@id": org_id,
        "name": contact_data["businessName"],
        "url": absolute_url("", target),
        "telephone": contact_data["phoneInternational"],
        "email": contact_data["email"],
        "logo": absolute_url("android-chrome-512x512.png", target),
        "image": absolute_url("assets/images/products/front.webp", target),
        "address": {
            "@type": "PostalAddress",
            **contact_data["addressParts"],
        },
        "areaServed": {"@type": "Country", "name": "India"},
        "founder": {"@type": "Person", "name": contact_data["ownerName"]},
    }
    if config.get("socialLinks"):
        org_node["sameAs"] = config["socialLinks"]

    graph: list[dict[str, Any]] = [
        org_node,
        {
            "@type": "WebSite",
            "@id": site_id,
            "name": config.get("siteTitle") or config.get("defaultSiteTitle"),
            "url": absolute_url("", target),
            "publisher": {"@id": org_id},
        },
        {
            "@type": "WebPage",
            "@id": page_url + "#webpage",
            "url": page_url,
            "name": page_meta["title"],
            "description": page_meta["description"],
            "inLanguage": page_meta["lang"],
            "isPartOf": {"@id": site_id},
            "publisher": {"@id": org_id},
        },
    ]

    if page_key in ("index", "product-service"):
        graph.append({
            "@type": "Product",
            "name": "Automatic School Voice Bell System",
            "brand": {"@type": "Brand", "name": contact_data["businessName"]},
            "manufacturer": {"@id": org_id},
            "description": page_meta["description"],
            "image": [
                absolute_url("assets/images/products/front.webp", target),
                absolute_url("assets/images/products/back.webp", target),
                absolute_url("assets/images/products/working-demo.webp", target),
            ],
            "offers": {
                "@type": "Offer",
                "seller": {"@id": org_id},
                "areaServed": {"@type": "Country", "name": "India"},
                "availability": "https://schema.org/InStock",
                "url": absolute_url("demo.html", target),
                "description": "Custom written quotation based on controller, display, existing amplifier, speaker zones, and Indian PIN code.",
            },
        })

    if page_key in ("demo", "installation", "installation-enquiry", "product-service"):
        graph.append({
            "@type": "Service",
            "name": "Automatic School Voice Bell Demo, PA Assessment & Quotation",
            "serviceType": "School Bell Automation & PA Integration Consultation",
            "provider": {"@id": org_id},
            "areaServed": [
                {"@type": "City", "name": "Unnao"},
                {"@type": "City", "name": "Kanpur"},
                {"@type": "City", "name": "Lucknow"},
                {"@type": "Country", "name": "India"},
            ],
            "url": page_url,
        })

    if page_key in ("index", "image-gallery"):
        for img in gallery_data["images"]:
            if img.get("category") == "original-product":
                graph.append({
                    "@type": "ImageObject",
                    "contentUrl": absolute_url(img["src"], target),
                    "url": absolute_url(img["src"], target),
                    "name": img.get("captionEn") or img["id"],
                    "caption": img.get("captionHi") or "",
                    "width": img["width"],
                    "height": img["height"],
                    "creator": {"@id": org_id},
                })

    if page_key == "about":
        graph.append({
            "@type": "Person",
            "name": contact_data["ownerName"],
            "image": absolute_url("assets/images/products/vijay.png", target),
            "worksFor": {"@id": org_id},
            "url": page_url,
        })

    if page_key in ("index", "profiles", "about", "video-gallery") and videos_data.get("videos"):
        for v in page_videos(videos_data, page_key):
            v_obj: dict[str, Any] = {
                "@type": "VideoObject",
                "name": v["titleHi"],
                "description": v.get("seoSummaryHi") or v["descriptionHi"],
                "thumbnailUrl": absolute_url(v["poster"], target),
                "contentUrl": absolute_url(v["src"], target),
                "uploadDate": v["uploadDate"],
                "duration": v["durationISO"],
                "inLanguage": v["language"],
            }
            if v.get("transcriptHi"):
                v_obj["transcript"] = v["transcriptHi"]
            graph.append(v_obj)

    if page_key == "index" and faq_data.get("items"):
        graph.append({
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": it["q"],
                    "acceptedAnswer": {"@type": "Answer", "text": it["a"]},
                }
                for it in faq_data["items"]
            ],
        })

    if page_key != "index":
        graph.append({
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": absolute_url("", target)},
                {"@type": "ListItem", "position": 2, "name": page_meta["breadcrumb"], "item": page_url},
            ],
        })

    return graph


def write_robots_llms_sitemaps(
    out_dir: Path,
    config: dict,
    contact_data: dict,
    products_data: dict,
    features_data: dict,
    faq_data: dict,
    seo_data: dict,
    gallery_data: dict,
    videos_data: dict,
    target: ResolvedTarget,
) -> None:
    pages = seo_data["pages"]
    crawler = config.get("crawlerPolicy", {})

    # 1. robots.txt
    if not target.is_production:
        robots_txt = (
            "# PREVIEW BUILD — indexing intentionally disabled until production domain/URL is configured.\n"
            "User-agent: *\n"
            "Disallow: /\n"
        )
    else:
        lines = []
        if target.base_path:
            lines.append(
                f"# Note: Search engines evaluate robots.txt only at the hostname root ({target.origin}/robots.txt), not inside {target.base_path}/."
            )
        if crawler.get("allowGooglebot", True):
            lines.extend(["User-agent: Googlebot", "Allow: /", ""])
        if crawler.get("allowBingbot", True):
            lines.extend(["User-agent: Bingbot", "Allow: /", ""])
        if crawler.get("allowOAISearchBot", True):
            lines.extend(["User-agent: OAI-SearchBot", "Allow: /", ""])
        if crawler.get("allowAITrainingCrawlers", True):
            lines.extend(["User-agent: GPTBot", "Allow: /", ""])
        else:
            lines.extend(["User-agent: GPTBot", "Disallow: /", "", "User-agent: CCBot", "Disallow: /", ""])
        lines.extend([
            "User-agent: *",
            "Allow: /",
            "",
            f"Sitemap: {target.base_url}/sitemap.xml",
            f"Sitemap: {target.base_url}/sitemap-images.xml",
            f"Sitemap: {target.base_url}/sitemap-videos.xml",
        ])
        robots_txt = "\n".join(lines) + "\n"
    (out_dir / "robots.txt").write_text(robots_txt, encoding="utf-8")

    # 2. llms.txt & llms-full.txt (discovery aids for legitimate AI search platforms)
    site_title = config.get("siteTitle") or config.get("defaultSiteTitle")
    llms_lines = [
        f"# {site_title}",
        "",
        f"> Official product website of {contact_data['businessName']} (Owner: {contact_data['ownerName']}, Address: {contact_data['address']}, Mobile/WhatsApp: {contact_data['phoneInternational']}, Email: {contact_data['email']}).",
        "> Focus: Automatic School Voice Bell System for schools, colleges, and educational institutions across India.",
        "",
        "## Key Website Pages",
    ]
    for k, meta in pages.items():
        if meta.get("kind") == "error":
            continue
        link = absolute_url(meta["file"], target) if target.is_production else meta["file"]
        llms_lines.append(f"- [{meta['title']}]({link}): {meta['description']}")
    llms_lines.extend([
        "",
        "## Verified Contact & Demo Coverage",
        f"- Local on-site free demo (subject to schedule confirmation): Unnao, Kanpur, Lucknow & nearby districts.",
        f"- All-India enquiries: Quotation and dispatch/support confirmed individually by postal PIN code.",
        f"- Call: {contact_data['phoneInternational']} | WhatsApp: {contact_data['whatsappHref']}",
    ])
    (out_dir / "llms.txt").write_text("\n".join(llms_lines) + "\n", encoding="utf-8")

    full_lines = list(llms_lines) + [
        "",
        "## Verified Hardware & Specifications",
        f"- Front Panel: {', '.join(products_data['verifiedHardwareSummary']['frontPanel'])}",
        f"- Rear Panel: {', '.join(products_data['verifiedHardwareSummary']['rearPanel'])}",
    ]
    for s in products_data["specifications"]:
        full_lines.append(f"- {s['spec']} ({s['hindiSpec']}): {s['value']} — {s['note']}")
    full_lines.append("")
    full_lines.append("## Verified Features Summary")
    for cat in features_data["categories"]:
        full_lines.append(f"### {cat['titleEn']} ({cat['titleHi']})")
        for feat in cat["features"]:
            full_lines.append(f"- {feat['name']} ({feat['hi']}): {feat['desc']}")
    full_lines.append("")
    full_lines.append("## Demonstration Videos & Transcripts")
    for v in videos_data.get("videos", []):
        full_lines.append(f"- **{v['titleHi']}** ({v['durationDisplay']}): {v.get('seoSummaryHi') or v['descriptionHi']}")
        if v.get("transcriptHi"):
            full_lines.append(f"  Transcript: {v['transcriptHi']}")
    full_lines.append("")
    full_lines.append("## Frequently Asked Questions")
    for item in faq_data["items"]:
        full_lines.append(f"- **Q: {item['q']}**\n  A: {item['a']}")
    (out_dir / "llms-full.txt").write_text("\n".join(full_lines) + "\n", encoding="utf-8")

    # 3. manifest.webmanifest
    start_url = f"{target.base_path}/" if target.is_production else "./index.html"
    scope_url = f"{target.base_path}/" if target.is_production else "./"
    manifest = {
        "name": site_title,
        "short_name": "Vijay School Bell",
        "start_url": start_url,
        "scope": scope_url,
        "display": "standalone",
        "background_color": "#021425",
        "theme_color": "#06182c",
        "icons": [
            {"src": asset_href("android-chrome-192x192.png", target), "sizes": "192x192", "type": "image/png"},
            {"src": asset_href("android-chrome-512x512.png", target), "sizes": "512x512", "type": "image/png"},
        ],
    }
    (out_dir / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # 4. XML Sitemaps (sitemap.xml, sitemap-images.xml, sitemap-videos.xml) - Production only
    sm_path = out_dir / "sitemap.xml"
    smi_path = out_dir / "sitemap-images.xml"
    smv_path = out_dir / "sitemap-videos.xml"
    if target.is_production:
        url_entries = []
        for k, meta in pages.items():
            if meta.get("kind") == "error":
                continue
            loc = html.escape(absolute_url(meta["file"], target))
            lastmod = page_lastmod_iso(k)
            prio = "1.0" if k == "index" else "0.8" if meta["kind"] == "main" else "0.5"
            url_entries.append(f"  <url><loc>{loc}</loc><lastmod>{lastmod}</lastmod><priority>{prio}</priority></url>")
        sm_xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(url_entries) + "\n</urlset>\n"
        sm_path.write_text(sm_xml, encoding="utf-8")

        # Image sitemap: gallery page + index original photos
        img_entries = []
        for item in gallery_data["images"]:
            img_loc = html.escape(absolute_url(item["src"], target))
            img_title = html.escape(item.get("captionHi") or item.get("altHi") or "")
            img_entries.append(f"    <image:image><image:loc>{img_loc}</image:loc><image:title>{img_title}</image:title></image:image>")
        gal_loc = html.escape(absolute_url("image-gallery.html", target))
        smi_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
            f'  <url>\n    <loc>{gal_loc}</loc>\n' + "\n".join(img_entries) + "\n  </url>\n</urlset>\n"
        )
        smi_path.write_text(smi_xml, encoding="utf-8")

        # Video sitemap
        vid_entries = []
        for v in videos_data.get("videos", []):
            thumb = html.escape(absolute_url(v["poster"], target))
            content = html.escape(absolute_url(v["src"], target))
            v_title = html.escape(v["titleHi"])
            v_desc = html.escape(v.get("seoSummaryHi") or v["descriptionHi"])
            pub_date = html.escape(v["uploadDate"])
            dur_sec = int(v.get("durationSeconds") or 300)
            v_pages = [pages[p]["file"] for p in v.get("pages", ["index", "video-gallery"]) if p in pages]
            for vpage in v_pages:
                ploc = html.escape(absolute_url(vpage, target))
                vid_entries.append(
                    f"  <url>\n    <loc>{ploc}</loc>\n    <video:video>\n"
                    f"      <video:thumbnail_loc>{thumb}</video:thumbnail_loc>\n"
                    f"      <video:title>{v_title}</video:title>\n"
                    f"      <video:description>{v_desc}</video:description>\n"
                    f"      <video:content_loc>{content}</video:content_loc>\n"
                    f"      <video:duration>{dur_sec}</video:duration>\n"
                    f"      <video:publication_date>{pub_date}</video:publication_date>\n"
                    f"      <video:family_friendly>yes</video:family_friendly>\n"
                    f"    </video:video>\n  </url>"
                )
        smv_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">\n'
            + "\n".join(vid_entries) + "\n</urlset>\n"
        )
        smv_path.write_text(smv_xml, encoding="utf-8")
    else:
        sm_path.unlink(missing_ok=True)
        smi_path.unlink(missing_ok=True)
        smv_path.unlink(missing_ok=True)

    # 5. Conditional genuine verification & security files (NEVER fake placeholders)
    bing_token = (config.get("bingVerification") or "").strip()
    if target.is_production and bing_token:
        (out_dir / "BingSiteAuth.xml").write_text(
            f'<?xml version="1.0"?>\n<users>\n\t<user>{html.escape(bing_token)}</user>\n</users>\n',
            encoding="utf-8",
        )
    gsc_file = (config.get("googleVerificationFile") or "").strip()
    if target.is_production and gsc_file and re.fullmatch(r"google[a-zA-Z0-9]+\.html", gsc_file):
        (out_dir / gsc_file).write_text(f"google-site-verification: {gsc_file}", encoding="utf-8")

    sec_contact = (config.get("securityContact") or "").strip()
    sec_expires = (config.get("securityExpires") or "").strip()
    if target.is_production and sec_contact and sec_expires:
        wk = out_dir / ".well-known"
        wk.mkdir(parents=True, exist_ok=True)
        (wk / "security.txt").write_text(
            f"Contact: {sec_contact}\nExpires: {sec_expires}\nPreferred-Languages: hi, en\n",
            encoding="utf-8",
        )


def minify_css(css_text: str) -> str:
    no_comments = re.sub(r"/\*.*?\*/", "", css_text, flags=re.S)
    collapsed = re.sub(r"\s+", " ", no_comments)
    collapsed = re.sub(r"\s*([{}:;,>+~])\s*", r"\1", collapsed)
    return collapsed.replace(";}", "}").strip()


def build_site(cli_base_url: str = "", out_override: str = "") -> ResolvedTarget:
    config = load_json("site.config.json")
    contact_data = load_json("data/contact.json")
    products_data = load_json("data/products.json")
    features_data = load_json("data/features.json")
    gallery_data = load_json("data/gallery.json")
    videos_data = load_json("data/videos.json")
    faq_data = load_json("data/faq.json")
    nav_data = load_json("data/navigation.json")
    seo_data = load_json("data/seo.json")
    articles_data = load_json("data/articles.json")

    target = resolve_deployment_target(config, cli_base_url)
    out_dir = Path(out_override) if out_override else (ROOT / config["build"]["outputDir"])
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Copy ONLY public assets into clean output directory
    shutil.copytree(ROOT / "assets", out_dir / "assets", dirs_exist_ok=True)
    dist_css = out_dir / "assets" / "css" / "style.css"
    dist_css.write_text(minify_css(dist_css.read_text(encoding="utf-8")), encoding="utf-8")

    # Copy standard root favicon/touch/PWA icons to output root for crawler/browser root discovery
    for icon_name in (
        "favicon.ico",
        "favicon-16x16.png",
        "favicon-32x32.png",
        "apple-touch-icon.png",
        "android-chrome-192x192.png",
        "android-chrome-512x512.png",
    ):
        src_ic = ROOT / "assets" / "icons" / icon_name
        if src_ic.is_file():
            shutil.copy2(src_ic, out_dir / icon_name)

    # Handle GitHub Pages custom domain CNAME automatically if customDomain is set & hosting is github
    if target.is_production and config.get("customDomain") and config.get("hostingProvider") in ("", "github-pages"):
        host = urlsplit(config["customDomain"]).hostname
        if host and not host.endswith(".github.io") and not host.endswith(".gitlab.io"):
            (out_dir / "CNAME").write_text(host + "\n", encoding="utf-8")

    gallery_map = {item["id"]: item for item in gallery_data["images"]}
    pages_meta = seo_data["pages"]
    word_audit: list[str] = []

    mark_svg = (ROOT / "assets" / "icons" / "mark.svg").read_text(encoding="utf-8")
    css_href = asset_href("assets/css/style.css", target)
    js_href = asset_href("assets/js/app.js", target)
    manifest_href = asset_href("manifest.webmanifest", target)
    icon_svg_href = asset_href("assets/icons/mark.svg", target)
    icon_ico_href = asset_href("favicon.ico", target)
    icon_16_href = asset_href("favicon-16x16.png", target)
    icon_32_href = asset_href("favicon-32x32.png", target)
    apple_icon_href = asset_href("apple-touch-icon.png", target)

    extra_head_meta = []
    g_ver = (config.get("googleVerification") or config.get("searchConsoleVerification") or "").strip()
    if g_ver:
        extra_head_meta.append(f'<meta name="google-site-verification" content="{html.escape(g_ver)}">')
    b_ver = (config.get("bingVerification") or "").strip()
    if b_ver:
        extra_head_meta.append(f'<meta name="msvalidate.01" content="{html.escape(b_ver)}">')
    if config.get("googleAnalyticsID") and target.is_production:
        ga_id = html.escape(config["googleAnalyticsID"])
        extra_head_meta.append(
            f'<script async src="https://www.googletagmanager.com/gtag/js?id={ga_id}"></script>'
            f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","{ga_id}");</script>'
        )
    extra_head_str = "".join(extra_head_meta)

    for page_key, meta in pages_meta.items():
        md_file = ROOT / "content" / f"{page_key}.md"
        raw_md = md_file.read_text(encoding="utf-8")
        article_html, toc_html, md_words = render_markdown_body(
            raw_md, page_key, gallery_map, target, meta.get("imageInserts", {})
        )

        primary_links = "".join(
            f'<a href="{page_href(item["file"], target)}"'
            + (' aria-current="page"' if item["slug"] == page_key else "")
            + f'>{html.escape(item["label"])}</a>'
            for item in nav_data["primary"]
        )
        all_main_links = "".join(
            f'<a href="{page_href(item["file"], target)}"'
            + (' aria-current="page"' if item["slug"] == page_key else "")
            + f'>{html.escape(item["label"])}</a>'
            for item in nav_data["allMain"]
        )
        all_support_links = "".join(
            f'<a href="{page_href(item["file"], target)}"'
            + (' aria-current="page"' if item["slug"] == page_key else "")
            + f'>{html.escape(item["label"])}</a>'
            for item in nav_data["supporting"]
        )

        blog_links = ""
        if articles_data.get("articles"):
            blog_links = '<div class="dropdown-sep">लेख / Articles</div>' + "".join(
                f'<a href="{page_href(a["file"], target)}">{html.escape(a["title"])}</a>'
                for a in articles_data["articles"]
            )

        dropdown = (
            '<details class="nav-dropdown"><summary>सभी पेज ▾</summary>'
            '<div class="dropdown-panel">'
            '<div class="dropdown-sep">12 मुख्य गाइड</div>'
            + all_main_links
            + '<div class="dropdown-sep">गैलरी व उपयोगिता पेज</div>'
            + all_support_links
            + blog_links
            + "</div></details>"
        )

        brand_html = f'<a href="{page_href("index.html", target)}" class="brand">{mark_svg}<span>VIJAY ELECTRONICS<small>UNNAO • U.P.</small></span></a>'
        footer_brand_html = f'<a href="{page_href("index.html", target)}" class="brand footer-brand">{mark_svg}<span>VIJAY ELECTRONICS<small>AUTOMATIC SCHOOL VOICE BELL</small></span></a>'

        hero_item = gallery_map[meta["heroImage"]]
        hero_orig_src = asset_href(hero_item["src"], target)
        if hero_item.get("opt640") and hero_item.get("opt1200"):
            hero_preload_tag = f'<link rel="preload" as="image" imagesrcset="{asset_href(hero_item["opt640"], target)} 640w, {asset_href(hero_item["opt1200"], target)} 1200w" imagesizes="(max-width: 700px) 94vw, 760px">'
        elif hero_item.get("opt640"):
            hero_preload_tag = f'<link rel="preload" as="image" imagesrcset="{asset_href(hero_item["opt640"], target)} 640w, {hero_orig_src} {hero_item["width"]}w" imagesizes="(max-width: 700px) 94vw, 560px">'
        else:
            hero_preload_tag = f'<link rel="preload" as="image" href="{hero_orig_src}">'
        hero_fig = render_figure(hero_item, target, hero=True, lightbox=True).replace("<figure>", '<figure class="hero-figure">')
        is_en = meta["lang"].startswith("en")
        cta_label = "Request Free Demo & Quote" if is_en else "फ्री डेमो व कोटेशन पूछें"
        cta_href = page_href("demo.html", target, "request")
        sec_cta = (
            f'<a class="btn btn-outline-light" href="#film">▶ हिंदी फिल्म देखें</a>'
            if page_key in ("index", "video-gallery")
            else f'<a class="btn btn-outline-light" href="{contact_data["telHref"]}">☎ {contact_data["phoneDisplay"]}</a>'
        )
        wa_cta = f'<a class="btn btn-whatsapp" href="{contact_data["whatsappHref"]}" target="_blank" rel="noopener noreferrer">WhatsApp पूछताछ</a>'

        hero_html = f"""<section class="hero">
  <div class="wrap hero-grid">
    <div>
      <span class="hero-tag">{html.escape(meta["tag"])}</span>
      <h1>{html.escape(meta["h1"])}</h1>
      <p class="hero-lead">{html.escape(meta["description"])}</p>
      <div class="hero-badges">
        <span class="hero-badge">3 ज़ोन (Junior / Senior / Primary)</span>
        <span class="hero-badge">MP3 वॉयस + 7 स्टाफ कॉल</span>
        <span class="hero-badge">बिना इंटरनेट ऑफलाइन संचालन</span>
      </div>
      <div class="hero-cta-row">
        <a class="btn btn-gold" href="{cta_href}">{cta_label} ↗</a>
        {wa_cta}
        {sec_cta}
      </div>
    </div>
    {hero_fig}
  </div>
</section>"""

        crumb_html = ""
        if page_key != "index":
            crumb_html = (
                f'<div class="crumb-bar"><div class="wrap"><nav aria-label="Breadcrumb">'
                f'<a href="{page_href("index.html", target)}">Home</a> <span>/</span> '
                f'<span aria-current="page">{html.escape(meta["breadcrumb"])}</span>'
                f'</nav></div></div>'
            )

        quick_html = ""
        if meta.get("quickAnswerHi"):
            extra_en = f'<p style="margin:10px 0 0;color:#455a6e;font-size:15.5px">{html.escape(meta["quickAnswerEn"])}</p>' if meta.get("quickAnswerEn") else ""
            quick_html = f'<div class="wrap"><div class="quick-answer"><strong>{html.escape(meta["quickAnswerHi"])}</strong>{extra_en}</div></div>'

        rich_sections = []
        if meta.get("showInteractiveDemo"):
            rich_sections.append(render_sample_tabs(page_key))
        if meta.get("showGalleryStrip"):
            rich_sections.append(render_gallery_strip(gallery_data["images"], target, show_all=False))
        if page_key == "image-gallery":
            rich_sections.append(render_gallery_strip(gallery_data["images"], target, show_all=True))
        if meta.get("showProductSpecs"):
            rich_sections.append(render_features_and_specs(features_data, products_data, show_process=(page_key == "index")))
        if meta.get("showVideo"):
            rich_sections.append(render_video_block(videos_data, target, page_key))
        if meta.get("showFaq"):
            rich_sections.append(render_faq_block(faq_data))
        if meta.get("showEnquiry"):
            rich_sections.append(render_enquiry_form(contact_data, target, is_en=is_en))
        if page_key in ("sitemap", "404"):
            rich_sections.append(render_sitemap_directory(seo_data, nav_data, target))

        rich_wrap = f'<div class="wrap">{"".join(rich_sections)}</div>' if rich_sections else ""

        search_box = ""
        if meta.get("searchable"):
            search_box = (
                '<div class="search-box">'
                '<label for="find">इस गाइड में विषय खोजें (जैसे PIN, Wi-Fi, हाज़िरी, लंच, ज़ोन):</label>'
                '<input type="search" id="find" placeholder="शब्द लिखें...">'
                '<span role="status" id="count"></span>'
                '</div>'
            )

        rel_links = "".join(
            f'<a href="{page_href(pages_meta[r]["file"], target)}">{html.escape(pages_meta[r]["title"].split("|")[0].strip())}</a>'
            for r in meta.get("related", [])
            if r in pages_meta
        )
        related_box = (
            f'<section class="related-box" aria-label="Related School Bell Solutions">'
            f'<strong>Related School Bell Solutions • संबंधित स्कूल बेल समाधान</strong>'
            f'<div class="related-links">{rel_links}</div></section>'
            if rel_links else ""
        )

        if toc_html:
            article_section = f"""<div class="wrap columns">
  <aside class="side">
    <details open>
      <summary>{'On This Page' if is_en else 'इस पेज के विषय'}</summary>
      <nav aria-label="Page contents">{toc_html}</nav>
    </details>
    <a class="btn btn-gold" href="{cta_href}">{cta_label}</a>
    <a class="btn btn-navy btn-sm" href="{contact_data['telHref']}">☎ {contact_data['phoneDisplay']}</a>
  </aside>
  <article class="article" lang="{meta['lang']}">
    {search_box}
    {article_html}
    {related_box}
  </article>
</div>"""
        else:
            article_section = f"""<div class="wrap" style="margin:28px auto">
  <article class="article" lang="{meta['lang']}">{article_html}{related_box}</article>
</div>"""

        if page_key == "index":
            india_href = page_href("india.html", target)
            article_section = article_section.replace("India buying guide खोलें", f'<a href="{india_href}">India buying guide</a> खोलें')

        if page_key == "404":
            seo_head = '<meta name="robots" content="noindex, follow">'
        elif target.is_production:
            can_url = absolute_url(meta["file"], target)
            og_img = absolute_url("assets/icons/og-default.jpg" if page_key == "index" else gallery_map[meta["heroImage"]]["src"], target)
            graph = build_json_ld(page_key, meta, config, contact_data, videos_data, gallery_data, faq_data, target)
            schema_json = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
            seo_head = (
                f'<meta name="robots" content="index, follow">'
                f'<link rel="canonical" href="{can_url}">'
                f'<meta property="og:url" content="{can_url}">'
                f'<meta property="og:image" content="{og_img}">'
                f'<meta name="twitter:card" content="summary_large_image">'
                f'<meta name="twitter:title" content="{html.escape(meta["title"])}">'
                f'<meta name="twitter:description" content="{html.escape(meta["description"])}">'
                f'<meta name="twitter:image" content="{og_img}">'
                f'<script type="application/ld+json">{schema_json}</script>'
            )
        else:
            seo_head = '<meta name="robots" content="noindex, nofollow">'

        map_url = "https://www.google.com/maps/search/?api=1&query=9+Purani+Bazar+Unnao+Uttar+Pradesh+India"
        footer_guide_links = "".join(
            f'<li><a href="{page_href(pages_meta[k]["file"], target)}">{html.escape(pages_meta[k]["breadcrumb"])}</a></li>'
            for k in ("index", "profiles", "settings", "voice", "zones", "timetable", "installation", "examples")
        )
        footer_util_links = "".join(
            f'<li><a href="{page_href(item["file"], target)}">{html.escape(item["label"])}</a></li>'
            for item in nav_data["supporting"]
        )

        full_html = f"""<!doctype html>
<html lang="{meta['lang']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(meta['title'])}</title>
  <meta name="description" content="{html.escape(meta['description'])}">
  <meta name="theme-color" content="#06182c">
  <meta property="og:site_name" content="Vijay Electronics — Automatic School Voice Bell">
  <meta property="og:title" content="{html.escape(meta['title'])}">
  <meta property="og:description" content="{html.escape(meta['description'])}">
  <meta property="og:type" content="website">
  {seo_head}
  {extra_head_str}
  <link rel="icon" type="image/svg+xml" href="{icon_svg_href}">
  <link rel="icon" type="image/png" sizes="32x32" href="{icon_32_href}">
  <link rel="icon" type="image/png" sizes="16x16" href="{icon_16_href}">
  <link rel="icon" href="{icon_ico_href}">
  <link rel="apple-touch-icon" sizes="180x180" href="{apple_icon_href}">
  <link rel="manifest" href="{manifest_href}">
  {hero_preload_tag}
  <link rel="stylesheet" href="{css_href}">
  <script defer src="{js_href}"></script>
</head>
<body>
  <a class="skip-link" href="#main-content">मुख्य सामग्री पर जाएँ • Skip to content</a>
  <header class="site-header">
    <div class="wrap header-inner">
      {brand_html}
      <div class="header-actions">
        <button type="button" id="menu-toggle" class="menu-toggle" aria-expanded="false" aria-controls="main-nav">☰ मेन्यू</button>
        <a class="btn btn-gold btn-sm header-call" href="{contact_data['telHref']}">☎ {contact_data['phoneDisplay']}</a>
      </div>
      <nav id="main-nav" class="main-nav" aria-label="मुख्य नेविगेशन">
        {primary_links}
        {dropdown}
      </nav>
    </div>
  </header>

  <main id="main-content">
    {crumb_html}
    {hero_html}
    {quick_html}
    {article_section if page_key in ('profiles', 'settings', 'voice', 'zones', 'timetable', 'installation', 'support', 'examples') else ''}
    {rich_wrap}
    {article_section if page_key not in ('profiles', 'settings', 'voice', 'zones', 'timetable', 'installation', 'support', 'examples') else ''}
  </main>

  <footer>
    <div class="wrap">
      <div class="footer-grid">
        <div>
          {footer_brand_html}
          <p><strong>प्रमुख उत्पाद:</strong> Automatic School Voice Bell System (केवल स्कूल, कॉलेज व शिक्षण संस्थानों के लिए)</p>
          <p><strong>संपर्क:</strong> {html.escape(contact_data['ownerName'])} • {html.escape(contact_data['address'])}</p>
          <p><strong>फोन:</strong> <a href="{contact_data['telHref']}">{contact_data['phoneInternational']}</a> &nbsp;|&nbsp; <strong>ईमेल:</strong> <a href="mailto:{contact_data['email']}">{contact_data['email']}</a></p>
          <div class="hero-cta-row" style="margin-top:14px">
            <a class="btn btn-gold btn-sm" href="{contact_data['telHref']}">☎ कॉल {contact_data['phoneDisplay']}</a>
            <a class="btn btn-whatsapp btn-sm" href="{contact_data['whatsappHref']}" target="_blank" rel="noopener noreferrer">WhatsApp</a>
            <a class="btn btn-outline-light btn-sm" href="{map_url}" target="_blank" rel="noopener noreferrer">Google Maps ↗</a>
          </div>
        </div>
        <div>
          <h3>मुख्य गाइड • Core Guides</h3>
          <ul>{footer_guide_links}</ul>
        </div>
        <div>
          <h3>अन्य पेज • Information</h3>
          <ul>{footer_util_links}</ul>
        </div>
      </div>
      <div class="footer-bottom">
        <span>© {date.today().year} Vijay Electronics, Unnao, U.P., India • Automatic School Voice Bell System</span>
        <span>कोई नकली कीमत या अपुष्ट दावा नहीं — सभी विवरण लिखित कोटेशन पर पुष्ट।</span>
      </div>
    </div>
  </footer>

  <div class="floating-actions" aria-label="त्वरित संपर्क">
    <a class="float-btn btn-whatsapp float-wa" href="{contact_data['whatsappHref']}" target="_blank" rel="noopener noreferrer">💬 WhatsApp</a>
    <button type="button" id="back-to-top" class="float-btn back-top" aria-label="ऊपर जाएँ">↑ ऊपर जाएँ</button>
  </div>

  <div class="mobile-sticky-bar" aria-label="मोबाइल त्वरित बटन">
    <a class="btn-gold" href="{contact_data['telHref']}">☎ कॉल</a>
    <a class="btn-whatsapp" href="{contact_data['whatsappHref']}" target="_blank" rel="noopener noreferrer">WhatsApp</a>
    <a class="btn-outline-light" href="{cta_href}">फ्री डेमो</a>
  </div>

  <div id="lightbox" class="lightbox" role="dialog" aria-modal="true" aria-labelledby="lightbox-caption" hidden>
    <div class="lightbox-inner">
      <div style="text-align:right;margin-bottom:10px">
        <button type="button" id="lightbox-close" class="btn btn-gold btn-sm" aria-label="बंद करें">✕ बंद करें (Esc)</button>
      </div>
      <img id="lightbox-img" class="lightbox-img" src="" alt="">
      <p id="lightbox-caption" class="lightbox-caption"></p>
    </div>
  </div>
</body>
</html>
"""
        (out_dir / meta["file"]).write_text(full_html, encoding="utf-8")
        word_audit.append(f"{meta['file']}\t{meta['kind']}\t{md_words}\t{meta['title']}")

    write_robots_llms_sitemaps(
        out_dir, config, contact_data, products_data, features_data, faq_data, seo_data, gallery_data, videos_data, target
    )

    (ROOT / "reports" / "Word_Count.txt").write_text("\n".join(word_audit) + "\n", encoding="utf-8")
    mode_label = f"PRODUCTION ({target.base_url} via {target.source})" if target.is_production else "PREVIEW (noindex)"
    print(f"Built {len(pages_meta)} pages into {out_dir} [{mode_label}]")
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Vijay Electronics School Bell static website.")
    parser.add_argument("base_url", nargs="?", default="", help="Optional HTTPS production base URL (root or subdirectory)")
    parser.add_argument("--out", default="", help="Optional output directory override")
    args = parser.parse_args()
    build_site(cli_base_url=args.base_url, out_override=args.out)


if __name__ == "__main__":
    main()
