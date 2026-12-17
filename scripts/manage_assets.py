"""Image and Video Asset Manager with Original Hardware Protection and Automatic Derivative Generation."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path
from PIL import Image

from build import build_site

ROOT = Path(__file__).resolve().parent.parent
GALLERY_JSON = ROOT / "data" / "gallery.json"
VIDEOS_JSON = ROOT / "data" / "videos.json"
CHECKSUMS_JSON = ROOT / "data" / "original_checksums.json"

PROTECTED_PRODUCT_IDS = {"front", "back", "vijay", "working-demo", "junior-table", "profiles", "zone-master", "system-time"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def generate_webp_variants(src_file: Path, opt_dir: Path, stem: str) -> tuple[str, str, int, int]:
    opt_dir.mkdir(parents=True, exist_ok=True)
    with Image.open(src_file) as im:
        im = im.convert("RGB")
        w, h = im.size
        lg_w = min(w, 1200)
        lg_h = int(round(h * (lg_w / w)))
        lg_path = opt_dir / f"{stem}-1200w.webp"
        im.resize((lg_w, lg_h), Image.Resampling.LANCZOS).save(lg_path, "WEBP", quality=82, method=6)

        sm_w = min(w, 640)
        sm_h = int(round(h * (sm_w / w)))
        sm_path = opt_dir / f"{stem}-640w.webp"
        im.resize((sm_w, sm_h), Image.Resampling.LANCZOS).save(sm_path, "WEBP", quality=80, method=6)
    return (
        sm_path.relative_to(ROOT).as_posix(),
        lg_path.relative_to(ROOT).as_posix(),
        w,
        h,
    )


def add_image(src_path: str, img_id: str, alt_hi: str, alt_en: str, caption_hi: str, category: str = "gallery") -> None:
    src = Path(src_path)
    if not src.is_file():
        raise SystemExit(f"Source image not found: {src}")
    if not alt_hi.strip():
        raise SystemExit("Meaningful ALT text (--alt-hi) is required for accessibility & SEO.")

    gallery = json.loads(GALLERY_JSON.read_text(encoding="utf-8"))
    if any(item["id"] == img_id for item in gallery["images"]):
        raise SystemExit(f"Image ID '{img_id}' already exists. Use replace-image instead.")

    sub_folder = "schools" if category == "school-illustrations" else "gallery"
    dest_dir = ROOT / "assets" / "images" / sub_folder
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_file = dest_dir / f"{img_id}{src.suffix.lower()}"
    shutil.copy2(src, dest_file)

    opt640, opt1200, w, h = generate_webp_variants(dest_file, dest_dir / "optimized", img_id)

    gallery["images"].append({
        "id": img_id,
        "category": category,
        "protectedOriginal": False,
        "src": dest_file.relative_to(ROOT).as_posix(),
        "opt640": opt640,
        "opt1200": opt1200,
        "width": w,
        "height": h,
        "altHi": alt_hi.strip(),
        "altEn": (alt_en or alt_hi).strip(),
        "captionHi": (caption_hi or alt_hi).strip(),
        "captionEn": (alt_en or caption_hi or alt_hi).strip(),
    })
    GALLERY_JSON.write_text(json.dumps(gallery, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    build_site()
    print(f"Added image '{img_id}' ({w}x{h}), generated WebP variants, updated gallery.json & rebuilt site.")


def replace_image(img_id: str, src_path: str, alt_hi: str = "", caption_hi: str = "", force_protected: bool = False) -> None:
    if img_id in PROTECTED_PRODUCT_IDS and not force_protected:
        raise SystemExit(
            f"BLOCKED: '{img_id}' is a protected original product/owner image. "
            "Pass --force-protected ONLY after explicit owner confirmation."
        )
    src = Path(src_path)
    if not src.is_file():
        raise SystemExit(f"Replacement image not found: {src}")

    gallery = json.loads(GALLERY_JSON.read_text(encoding="utf-8"))
    target_item = next((i for i in gallery["images"] if i["id"] == img_id), None)
    if not target_item:
        raise SystemExit(f"Image ID '{img_id}' not found in gallery.json")

    dest_file = ROOT / target_item["src"]
    shutil.copy2(src, dest_file)
    if target_item.get("category") in ("gallery", "school-illustrations"):
        opt640, opt1200, w, h = generate_webp_variants(dest_file, dest_file.parent / "optimized", dest_file.stem)
        target_item["opt640"] = opt640
        target_item["opt1200"] = opt1200
    else:
        with Image.open(dest_file) as im:
            w, h = im.size
    target_item["width"] = w
    target_item["height"] = h
    if alt_hi:
        target_item["altHi"] = alt_hi.strip()
    if caption_hi:
        target_item["captionHi"] = caption_hi.strip()

    GALLERY_JSON.write_text(json.dumps(gallery, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if force_protected and CHECKSUMS_JSON.exists():
        sums = json.loads(CHECKSUMS_JSON.read_text(encoding="utf-8"))
        rel_key = f"{'products' if 'products/' in target_item['src'] else 'schools'}/{dest_file.name}"
        sums[rel_key] = sha256_file(dest_file)
        CHECKSUMS_JSON.write_text(json.dumps(sums, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    build_site()
    print(f"Replaced image '{img_id}' ({w}x{h}) and rebuilt site.")


def add_or_update_video(vid_id: str, title_hi: str, title_en: str, desc_hi: str, desc_en: str, src_path: str = "", youtube_url: str = "", poster_path: str = "", duration_iso: str = "PT5M0S", duration_disp: str = "05:00") -> None:
    videos_data = json.loads(VIDEOS_JSON.read_text(encoding="utf-8"))
    vid_dir = ROOT / "assets" / "videos"
    vid_dir.mkdir(parents=True, exist_ok=True)

    rel_src = ""
    if src_path:
        sp = Path(src_path)
        if not sp.is_file():
            raise SystemExit(f"Video file not found: {sp}")
        dest = vid_dir / sp.name
        shutil.copy2(sp, dest)
        rel_src = dest.relative_to(ROOT).as_posix()

    rel_poster = "assets/videos/school-poster.webp"
    if poster_path:
        pp = Path(poster_path)
        if not pp.is_file():
            raise SystemExit(f"Poster file not found: {pp}")
        pdest = vid_dir / f"{vid_id}-poster.webp"
        with Image.open(pp) as im:
            im.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS).save(pdest, "WEBP", quality=82, method=6)
        rel_poster = pdest.relative_to(ROOT).as_posix()

    existing = next((v for v in videos_data["videos"] if v["id"] == vid_id), None)
    entry = {
        "id": vid_id,
        "titleHi": title_hi,
        "titleEn": title_en or title_hi,
        "descriptionHi": desc_hi,
        "descriptionEn": desc_en or desc_hi,
        "src": rel_src or (existing["src"] if existing else ""),
        "poster": rel_poster,
        "youtubeUrl": youtube_url,
        "durationISO": duration_iso,
        "durationDisplay": duration_disp,
        "width": 1280,
        "height": 720,
        "language": "hi-IN",
        "uploadDate": existing["uploadDate"] if existing else "2026-12-17",
        "featured": True,
    }
    if existing:
        existing.update(entry)
    else:
        videos_data["videos"].append(entry)

    VIDEOS_JSON.write_text(json.dumps(videos_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    build_site()
    print(f"Updated video '{vid_id}' in videos.json & rebuilt site.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage images and videos for Vijay School Bell website.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_add = sub.add_parser("add-image", help="Add a new gallery/school image with WebP optimization")
    p_add.add_argument("--file", required=True)
    p_add.add_argument("--id", required=True)
    p_add.add_argument("--alt-hi", required=True)
    p_add.add_argument("--alt-en", default="")
    p_add.add_argument("--caption-hi", default="")
    p_add.add_argument("--category", default="gallery", choices=["gallery", "school-illustrations"])

    p_rep = sub.add_parser("replace-image", help="Replace an existing image")
    p_rep.add_argument("--id", required=True)
    p_rep.add_argument("--file", required=True)
    p_rep.add_argument("--alt-hi", default="")
    p_rep.add_argument("--caption-hi", default="")
    p_rep.add_argument("--force-protected", action="store_true")

    p_vid = sub.add_parser("update-video", help="Add or update a product video")
    p_vid.add_argument("--id", required=True)
    p_vid.add_argument("--title-hi", required=True)
    p_vid.add_argument("--title-en", default="")
    p_vid.add_argument("--desc-hi", required=True)
    p_vid.add_argument("--desc-en", default="")
    p_vid.add_argument("--file", default="")
    p_vid.add_argument("--youtube", default="")
    p_vid.add_argument("--poster", default="")

    args = parser.parse_args()
    if args.cmd == "add-image":
        add_image(args.file, args.id, args.alt_hi, args.alt_en, args.caption_hi, args.category)
    elif args.cmd == "replace-image":
        replace_image(args.id, args.file, args.alt_hi, args.caption_hi, args.force_protected)
    elif args.cmd == "update-video":
        add_or_update_video(args.id, args.title_hi, args.title_en, args.desc_hi, args.desc_en, args.file, args.youtube, args.poster)


if __name__ == "__main__":
    main()
