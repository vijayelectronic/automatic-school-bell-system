"""Universal URL, hosting auto-detection, and base-path management utilities."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from urllib.parse import urlsplit

PLACEHOLDER_HOSTS = {
    "example.com",
    "example.org",
    "example.net",
    "www.example.com",
    "localhost",
    "127.0.0.1",
    "0.0.0.0",
    "username.github.io",
    "namespace.gitlab.io",
    "your-domain.com",
}


@dataclass(frozen=True)
class ResolvedTarget:
    base_url: str      # e.g. "https://user.github.io/repo" or "https://www.domain.in" or ""
    origin: str        # e.g. "https://user.github.io" or ""
    base_path: str     # e.g. "/repo" or ""
    is_production: bool
    source: str


def detect_repo_metadata(repo_url: str) -> dict[str, str]:
    """Identify hosting provider, repo name, and candidate Pages URL from a Git repository URL."""
    cleaned = (repo_url or "").strip().rstrip("/")
    if not cleaned:
        return {"hostingProvider": "", "repositoryName": "", "candidatePagesURL": ""}

    # Support HTTPS or SSH git@host:owner/repo.git formats
    if cleaned.startswith("git@"):
        host_part, _, path_part = cleaned[4:].partition(":")
        host = host_part.lower()
        parts = [p for p in path_part.removesuffix(".git").split("/") if p]
    else:
        parsed = urlsplit(cleaned)
        host = (parsed.hostname or "").lower()
        parts = [p for p in parsed.path.strip("/").removesuffix(".git").split("/") if p]

    repo_name = parts[-1] if parts else ""
    owner = parts[0] if len(parts) >= 2 else ""

    provider = ""
    candidate_url = ""
    if "github.com" in host:
        provider = "github-pages"
        if owner and repo_name:
            if repo_name.lower() == f"{owner.lower()}.github.io":
                candidate_url = f"https://{owner.lower()}.github.io"
            else:
                candidate_url = f"https://{owner.lower()}.github.io/{repo_name}"
    elif "gitlab.com" in host or "gitlab" in host:
        provider = "gitlab-pages"
        if owner and repo_name:
            if repo_name.lower() == f"{owner.lower()}.gitlab.io":
                candidate_url = f"https://{owner.lower()}.gitlab.io"
            else:
                candidate_url = f"https://{owner.lower()}.gitlab.io/{repo_name}"

    return {
        "hostingProvider": provider,
        "repositoryName": repo_name,
        "candidatePagesURL": candidate_url,
    }


def validate_https_url(raw_url: str) -> str:
    """Validate and normalize an HTTPS base URL (root or subdirectory)."""
    cleaned = (raw_url or "").strip().rstrip("/")
    if not cleaned:
        return ""
    parsed = urlsplit(cleaned)
    if parsed.scheme != "https":
        raise ValueError(f"Base URL must start with https:// (got: {raw_url})")
    if not parsed.hostname or parsed.query or parsed.fragment or parsed.username or parsed.password:
        raise ValueError(f"Invalid Base URL format: {raw_url}")
    if parsed.hostname.lower() in PLACEHOLDER_HOSTS:
        raise ValueError(f"Placeholder domain is not allowed for production: {parsed.hostname}")
    if not re.fullmatch(r"[a-zA-Z0-9.-]+", parsed.hostname) or "." not in parsed.hostname:
        raise ValueError(f"Invalid hostname in URL: {parsed.hostname}")
    path = parsed.path.rstrip("/")
    if path and not re.fullmatch(r"/[a-zA-Z0-9._/-]+", path):
        raise ValueError(f"Invalid subdirectory path in URL: {path}")
    return f"https://{parsed.hostname}{(':' + str(parsed.port)) if parsed.port else ''}{path}"


def resolve_deployment_target(config: dict, cli_base_url: str = "") -> ResolvedTarget:
    """Resolve effective production target from CLI, CI env vars, customDomain, or productionURL."""
    candidates = [
        ("cli", cli_base_url),
        ("env:SITE_BASE_URL", os.environ.get("SITE_BASE_URL", "")),
        ("config:customDomain", config.get("customDomain", "")),
        ("config:productionURL", config.get("productionURL", "")),
        ("config:baseURL", config.get("baseURL", "")),
    ]
    for src, raw in candidates:
        raw_clean = (raw or "").strip()
        if raw_clean:
            normalized = validate_https_url(raw_clean)
            parsed = urlsplit(normalized)
            origin = f"https://{parsed.hostname}{(':' + str(parsed.port)) if parsed.port else ''}"
            base_path = parsed.path.rstrip("/")
            if config.get("basePath") and not base_path and src.startswith("config:"):
                cfg_bp = "/" + config["basePath"].strip("/")
                if cfg_bp != "/":
                    base_path = cfg_bp
                    normalized = origin + base_path
            return ResolvedTarget(
                base_url=normalized,
                origin=origin,
                base_path=base_path,
                is_production=True,
                source=src,
            )
    return ResolvedTarget(base_url="", origin="", base_path="", is_production=False, source="preview")


def page_href(file_name: str, target: ResolvedTarget, fragment: str = "") -> str:
    """Return a clean internal href respecting base_path in production and relative links in preview."""
    fname = file_name.lstrip("/")
    frag = f"#{fragment}" if fragment else ""
    if not target.is_production:
        return f"{fname}{frag}"
    if fname == "index.html":
        root_path = f"{target.base_path}/" if target.base_path else "/"
        return f"{root_path}{frag}"
    return f"{target.base_path}/{fname}{frag}"


def asset_href(rel_path: str, target: ResolvedTarget) -> str:
    """Return an asset href respecting base_path in production and relative paths in preview."""
    clean = rel_path.lstrip("/")
    if not target.is_production:
        return clean
    return f"{target.base_path}/{clean}"


def absolute_url(rel_path: str, target: ResolvedTarget) -> str:
    """Return absolute canonical/OG/sitemap URL."""
    clean = rel_path.lstrip("/")
    if not target.is_production:
        return clean
    if clean in ("", "index.html"):
        return f"{target.base_url}/"
    return f"{target.base_url}/{clean}"
