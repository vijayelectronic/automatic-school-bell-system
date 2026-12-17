from pathlib import Path
from PIL import Image, ImageDraw
import struct

ROOT = Path(__file__).resolve().parent.parent
SCHOOLS_DIR = ROOT / "assets" / "images" / "schools"
SCHOOLS_OPT = SCHOOLS_DIR / "optimized"
PRODUCTS_DIR = ROOT / "assets" / "images" / "products"
PRODUCTS_OPT = PRODUCTS_DIR / "optimized"
ICONS_DIR = ROOT / "assets" / "icons"
VIDEOS_DIR = ROOT / "assets" / "videos"

SCHOOLS_OPT.mkdir(parents=True, exist_ok=True)
PRODUCTS_OPT.mkdir(parents=True, exist_ok=True)
ICONS_DIR.mkdir(parents=True, exist_ok=True)

# 1. Create clean SVG logo mark (Navy + Golden Bell)
mark_svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64" role="img" aria-label="Vijay Electronics Logo">
  <rect width="64" height="64" rx="16" fill="#06182c"/>
  <rect x="2" y="2" width="60" height="60" rx="14" fill="none" stroke="#ffb703" stroke-opacity="0.35" stroke-width="2"/>
  <path d="M16 42h32l-4-7V25a12 12 0 0 0-24 0v10z" stroke="#ffb703" fill="none" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M27.5 47.5a5 5 0 0 0 9 0" stroke="#ffb703" fill="none" stroke-width="3.6" stroke-linecap="round"/>
  <circle cx="48" cy="18" r="5" fill="#10b981"/>
</svg>'''
(ICONS_DIR / "mark.svg").write_text(mark_svg, encoding="utf-8")

# 2. Generate crisp PNG icons & favicon.ico from geometric drawing (no text, no broken fonts)
def make_icon(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (6, 24, 44, 255))
    draw = ImageDraw.Draw(img)
    pad = int(size * 0.08)
    draw.rounded_rectangle([pad, pad, size - pad, size - pad], radius=int(size * 0.22), fill=(6, 24, 44, 255), outline=(255, 183, 3, 180), width=max(2, size // 32))
    # Draw bell silhouette in gold (#ffb703)
    cx = size // 2
    stroke = max(2, int(size * 0.06))
    bell_top = int(size * 0.24)
    bell_mid = int(size * 0.54)
    bell_bot = int(size * 0.68)
    half_w_top = int(size * 0.17)
    half_w_bot = int(size * 0.27)
    draw.arc([cx - half_w_top, bell_top, cx + half_w_top, bell_top + half_w_top * 2], 180, 360, fill=(255, 183, 3, 255), width=stroke)
    draw.line([(cx - half_w_top, bell_top + half_w_top), (cx - half_w_top, bell_mid)], fill=(255, 183, 3, 255), width=stroke)
    draw.line([(cx + half_w_top, bell_top + half_w_top), (cx + half_w_top, bell_mid)], fill=(255, 183, 3, 255), width=stroke)
    draw.line([(cx - half_w_top, bell_mid), (cx - half_w_bot, bell_bot)], fill=(255, 183, 3, 255), width=stroke)
    draw.line([(cx + half_w_top, bell_mid), (cx + half_w_bot, bell_bot)], fill=(255, 183, 3, 255), width=stroke)
    draw.line([(cx - half_w_bot, bell_bot), (cx + half_w_bot, bell_bot)], fill=(255, 183, 3, 255), width=stroke)
    clapper_r = max(2, int(size * 0.06))
    draw.ellipse([cx - clapper_r, int(size * 0.72), cx + clapper_r, int(size * 0.72) + clapper_r * 2], fill=(255, 183, 3, 255))
    dot_r = max(2, int(size * 0.075))
    draw.ellipse([int(size * 0.74) - dot_r, int(size * 0.26) - dot_r, int(size * 0.74) + dot_r, int(size * 0.26) + dot_r], fill=(16, 185, 129, 255))
    return img

make_icon(512).save(ICONS_DIR / "android-chrome-512x512.png", "PNG", optimize=True)
make_icon(192).save(ICONS_DIR / "android-chrome-192x192.png", "PNG", optimize=True)
make_icon(512).save(ICONS_DIR / "icon-512.png", "PNG", optimize=True)
make_icon(192).save(ICONS_DIR / "icon-192.png", "PNG", optimize=True)
make_icon(180).save(ICONS_DIR / "apple-touch-icon.png", "PNG", optimize=True)
make_icon(32).save(ICONS_DIR / "favicon-32x32.png", "PNG", optimize=True)
make_icon(16).save(ICONS_DIR / "favicon-16x16.png", "PNG", optimize=True)
make_icon(48).save(ICONS_DIR / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])

# 3. Create optimized WebP responsive derivatives for school illustration JPGs (preserving originals untouched!)
for jpg in sorted(SCHOOLS_DIR.glob("*.jpg")):
    with Image.open(jpg) as im:
        im = im.convert("RGB")
        w, h = im.size
        # Full responsive optimized WebP (max 1200px wide)
        target_w = min(w, 1200)
        target_h = int(round(h * (target_w / w)))
        im_lg = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
        im_lg.save(SCHOOLS_OPT / f"{jpg.stem}-1200w.webp", "WEBP", quality=82, method=6)
        # Mobile responsive WebP (640px wide)
        mob_w = min(w, 640)
        mob_h = int(round(h * (mob_w / w)))
        im_sm = im.resize((mob_w, mob_h), Image.Resampling.LANCZOS)
        im_sm.save(SCHOOLS_OPT / f"{jpg.stem}-640w.webp", "WEBP", quality=80, method=6)

# 3b. Create proportional uncropped 640w WebP display derivatives for product & demo UI images
# NOTE: Original files in assets/images/products/ are NEVER modified!
for prod_img in sorted(PRODUCTS_DIR.glob("*.webp")):
    with Image.open(prod_img) as im:
        im = im.convert("RGB")
        w, h = im.size
        if w > 640:
            mob_w = 640
            mob_h = int(round(h * (mob_w / w)))
            im.resize((mob_w, mob_h), Image.Resampling.LANCZOS).save(
                PRODUCTS_OPT / f"{prod_img.stem}-640w.webp", "WEBP", quality=82, method=6
            )

# 4. Create video poster WebP from gate.jpg
with Image.open(SCHOOLS_DIR / "gate.jpg") as im:
    im = im.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    im.save(VIDEOS_DIR / "school-poster.webp", "WEBP", quality=82, method=6)

# 5. Create clean 1200x630 OG preview card (using untouched front.webp with contain padding on navy card, zero cropping)
og_bg = Image.new("RGB", (1200, 630), (6, 24, 44))
with Image.open(PRODUCTS_DIR / "front.webp") as front:
    front_rgb = front.convert("RGB")
    fw, fh = front_rgb.size
    # Fit uncropped inside 1080x550 frame centered
    scale = min(1080 / fw, 550 / fh)
    nw, nh = int(fw * scale), int(fh * scale)
    front_fit = front_rgb.resize((nw, nh), Image.Resampling.LANCZOS)
    og_bg.paste(front_fit, ((1200 - nw) // 2, (630 - nh) // 2))
og_bg.save(ICONS_DIR / "og-default.jpg", "JPEG", quality=86, optimize=True)

print("Generated icons, responsive school WebP variants, video poster, and OG preview card.")
