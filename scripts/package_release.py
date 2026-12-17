"""Create clean separate Source and Deployment ZIP packages."""

from __future__ import annotations

import zipfile
from pathlib import Path

from build import build_site

ROOT = Path(__file__).resolve().parent.parent
RELEASES_DIR = ROOT / "_releases"


def zip_folder(files: list[tuple[Path, str]], out_zip: Path) -> None:
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for src, arcname in files:
            zf.write(src, arcname)


def main() -> None:
    target = build_site()

    # 1. Clean Source Package (excludes dist/, _backup_original/, _releases/, screenshots/, original raw zip)
    source_roots = [
        "content",
        "data",
        "assets",
        "scripts",
        "seo",
        ".github",
        ".agents",
    ]
    root_files = [
        "site.config.json",
        "build.py",
        "publish.py",
        "verify.py",
        "requirements.txt",
        ".gitignore",
        ".env.example",
        ".gitlab-ci.yml",
        "AGENTS.md",
        "ANTIGRAVITY_PROJECT_RULES.md",
        "README_HINDI.md",
        "WEBSITE_UPDATE_GUIDE_HINDI.md",
        "WEBSITE_UPDATE_HINDI.md",
        "GITHUB_DEPLOY_GUIDE_HINDI.md",
        "GITHUB_SETUP_HINDI.md",
        "GITLAB_DEPLOY_GUIDE_HINDI.md",
        "GITLAB_SETUP_HINDI.md",
        "DEPLOYMENT_GUIDE_HINDI.md",
        "SEO_UPDATE_GUIDE_HINDI.md",
        "IMAGE_UPDATE_GUIDE_HINDI.md",
        "CONTENT_UPDATE_GUIDE_HINDI.md",
        "DOMAIN_CHANGE_GUIDE_HINDI.md",
        "DOMAIN_CHANGE_HINDI.md",
        "BACKUP_AND_ROLLBACK_GUIDE.md",
        "DEPLOYMENT_CHECKLIST.md",
        "SEO_AUDIT_REPORT.md",
        "CHANGELOG.md",
        "START_PREVIEW.bat",
        "SET_SITE_URL.bat",
        "BUILD_WEBSITE.bat",
        "UPDATE_WEBSITE.bat",
        "ADD_IMAGE.bat",
        "GENERATE_SEO.bat",
        "GENERATE_SITEMAP.bat",
        "CHECK_WEBSITE.bat",
        "DEPLOY_GITHUB.bat",
        "DEPLOY_GITLAB.bat",
        "CHANGE_DOMAIN.bat",
        "BACKUP_WEBSITE.bat",
    ]
    src_items: list[tuple[Path, str]] = []
    for folder in source_roots:
        p = ROOT / folder
        if p.exists():
            for f in p.rglob("*"):
                if f.is_file() and "__pycache__" not in f.parts:
                    src_items.append((f, f.relative_to(ROOT).as_posix()))
    for rf in root_files:
        p = ROOT / rf
        if p.is_file():
            src_items.append((p, rf))

    src_zip = RELEASES_DIR / "Vijay_School_Bell_Source_Package.zip"
    zip_folder(src_items, src_zip)

    # 2. Clean Deployment Package (ONLY public files from dist/)
    dist_dir = ROOT / "dist"
    dist_items = [(f, f.relative_to(dist_dir).as_posix()) for f in dist_dir.rglob("*") if f.is_file()]
    deploy_suffix = "PRODUCTION" if target.is_production else "PREVIEW"
    deploy_zip = RELEASES_DIR / f"Vijay_School_Bell_Deploy_{deploy_suffix}.zip"
    zip_folder(dist_items, deploy_zip)

    print(f"Source package: {src_zip} ({len(src_items)} files)")
    print(f"Deploy package: {deploy_zip} ({len(dist_items)} files) [{deploy_suffix}]")


if __name__ == "__main__":
    main()
