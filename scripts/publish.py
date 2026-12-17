"""Interactive and CLI configuration updater supporting GitHub/GitLab auto-detection, base paths, and custom domains."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

from build import build_site
from url_utils import detect_repo_metadata, validate_https_url

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "site.config.json"


def update_and_publish(
    site_title: str = "",
    hosting_provider: str = "",
    repo_url: str = "",
    production_url: str = "",
    custom_domain: str = "",
    default_branch: str = "",
    ga_id: str = "",
    gsc_token: str = "",
    gsc_file: str = "",
    bing_token: str = "",
    security_contact: str = "",
    security_expires: str = "",
) -> None:
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

    if site_title:
        config["siteTitle"] = site_title.strip()
    if repo_url:
        config["repositoryURL"] = repo_url.strip()
        detected = detect_repo_metadata(repo_url.strip())
        if detected["repositoryName"]:
            config["repositoryName"] = detected["repositoryName"]
        if not hosting_provider and detected["hostingProvider"]:
            config["hostingProvider"] = detected["hostingProvider"]
        if not production_url and not custom_domain and detected["candidatePagesURL"]:
            print(f"Detected candidate Pages URL from repo: {detected['candidatePagesURL']}")
            production_url = detected["candidatePagesURL"]

    if hosting_provider:
        config["hostingProvider"] = hosting_provider.strip().lower()
    if default_branch:
        config["defaultBranch"] = default_branch.strip()
    if production_url:
        norm = validate_https_url(production_url)
        config["productionURL"] = norm
        config["baseURL"] = norm
        config["basePath"] = urlsplit(norm).path.rstrip("/")
    if custom_domain:
        norm_cd = validate_https_url(custom_domain)
        config["customDomain"] = norm_cd
        config["baseURL"] = norm_cd
        config["basePath"] = ""
    if ga_id:
        config["googleAnalyticsID"] = ga_id.strip()
    if gsc_token:
        config["googleVerification"] = gsc_token.strip()
        config["searchConsoleVerification"] = gsc_token.strip()
    if gsc_file:
        config["googleVerificationFile"] = gsc_file.strip()
    if bing_token:
        config["bingVerification"] = bing_token.strip()
    if security_contact:
        config["securityContact"] = security_contact.strip()
    if security_expires:
        config["securityExpires"] = security_expires.strip()

    CONFIG_PATH.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    target = build_site()
    print(f"Configuration saved to site.config.json. Target: {target.base_url or 'Preview mode'}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Configure domain/repo/hosting and rebuild production website.")
    parser.add_argument("--title", default="", help="Final website title")
    parser.add_argument("--provider", default="", help="github-pages | gitlab-pages | custom")
    parser.add_argument("--repo", default="", help="GitHub or GitLab Repository URL")
    parser.add_argument("--branch", default="", help="Default branch name (e.g. main)")
    parser.add_argument("--url", default="", help="Published HTTPS URL (root or subdirectory)")
    parser.add_argument("--custom-domain", default="", help="Optional custom HTTPS domain")
    parser.add_argument("--ga", default="", help="Optional Google Analytics ID")
    parser.add_argument("--gsc", default="", help="Optional Google Search Console meta verification code")
    parser.add_argument("--gsc-file", default="", help="Optional Google Search Console HTML filename (e.g. google123.html)")
    parser.add_argument("--bing", default="", help="Optional Bing Webmaster verification code")
    parser.add_argument("--security-contact", default="", help="Optional security contact URI (e.g. mailto:...)")
    parser.add_argument("--security-expires", default="", help="Optional ISO 8601 expiry timestamp for security.txt")
    args = parser.parse_args()

    if len(sys.argv) == 1:
        print("=== Vijay Electronics — Production URL & Repository Configuration ===")
        repo = input("GitHub or GitLab Repository URL (optional if setting direct URL): ").strip()
        detected = detect_repo_metadata(repo) if repo else {"hostingProvider": "", "candidatePagesURL": ""}
        if detected["candidatePagesURL"]:
            print(f"Auto-detected provider: {detected['hostingProvider']} | Standard Pages URL: {detected['candidatePagesURL']}")
        url = input(f"Published HTTPS URL [{detected['candidatePagesURL'] or 'required unless custom domain'}]: ").strip()
        if not url and detected["candidatePagesURL"]:
            url = detected["candidatePagesURL"]
        cd = input("Custom Domain HTTPS URL (if separate) [optional]: ").strip()
        if not url and not cd:
            raise SystemExit("No URL entered. Preview build remains unchanged.")
        provider = input(f"Hosting provider [{detected['hostingProvider'] or 'github-pages / gitlab-pages / custom'}]: ").strip() or detected["hostingProvider"]
        title = input("Final Website Title [Enter to keep default]: ").strip()
        branch = input("Default Branch [main]: ").strip()
        update_and_publish(site_title=title, hosting_provider=provider, repo_url=repo, production_url=url, custom_domain=cd, default_branch=branch)
    else:
        update_and_publish(
            site_title=args.title,
            hosting_provider=args.provider,
            repo_url=args.repo,
            production_url=args.url,
            custom_domain=args.custom_domain,
            default_branch=args.branch,
            ga_id=args.ga,
            gsc_token=args.gsc,
            gsc_file=args.gsc_file,
            bing_token=args.bing,
            security_contact=args.security_contact,
            security_expires=args.security_expires,
        )


if __name__ == "__main__":
    main()
