#!/usr/bin/env python3
"""Sync public GitHub Releases (and SemVer tags) into README.md.

Zero third-party dependencies (Python 3 stdlib only).
Designed for both local dry-run/apply and GitHub Actions using GITHUB_TOKEN.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_README = ROOT / "README.md"

START_MARKER = "<!-- recent_releases:start -->"
END_MARKER = "<!-- recent_releases:end -->"

# Non-product repos never shown in Latest Releases even if tagged.
DEFAULT_EXCLUDE_REPOS = frozenset({
    "VanXQ",
    "image",
    "VanOS",
    "BJTUSE-undergraduate",
})

SEMVER_TAG_RE = re.compile(r"^v?\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")


@dataclass(frozen=True)
class ReleaseEntry:
    repo: str
    tag: str
    title: str
    url: str
    date: str  # YYYY-MM-DD (UTC)
    published_at: str  # ISO-8601 UTC timestamp for exact ordering
    source: str  # "release" or "tag"


class GitHubAPIError(RuntimeError):
    """Raised on any GitHub API transport or HTTP failure (never swallowed)."""


class GitHubClient:
    def __init__(self, token: str | None = None, api_base: str = "https://api.github.com") -> None:
        self.token = (token or "").strip() or None
        self.api_base = api_base.rstrip("/")

    def get_json(self, path: str) -> object:
        url = f"{self.api_base}{path}" if path.startswith("/") else path
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "VanXQ-Profile-Sync/1.0",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        req = urllib.request.Request(url, headers=headers, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")[:300]
            raise GitHubAPIError(f"GET {url} failed with HTTP {exc.code}: {body}") from exc
        except urllib.error.URLError as exc:
            raise GitHubAPIError(f"GET {url} network error: {exc.reason}") from exc

    def list_public_source_repos(self, owner: str) -> list[dict]:
        repos: list[dict] = []
        page = 1
        while True:
            q = urllib.parse.urlencode({
                "type": "owner",
                "sort": "updated",
                "direction": "desc",
                "per_page": 100,
                "page": page,
            })
            batch = self.get_json(f"/users/{urllib.parse.quote(owner)}/repos?{q}")
            if not isinstance(batch, list):
                raise GitHubAPIError(f"Unexpected repos response type: {type(batch).__name__}")
            if not batch:
                break
            repos.extend(batch)
            if len(batch) < 100:
                break
            page += 1
        return repos

    def list_releases(self, owner: str, repo: str, limit: int = 10) -> list[dict]:
        data = self.get_json(
            f"/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(repo)}/releases?per_page={limit}"
        )
        if not isinstance(data, list):
            raise GitHubAPIError(f"Unexpected releases response for {owner}/{repo}")
        return data

    def list_tags(self, owner: str, repo: str, limit: int = 10) -> list[dict]:
        data = self.get_json(
            f"/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(repo)}/tags?per_page={limit}"
        )
        if not isinstance(data, list):
            raise GitHubAPIError(f"Unexpected tags response for {owner}/{repo}")
        return data

    def get_commit_date(self, owner: str, repo: str, sha: str) -> str:
        data = self.get_json(
            f"/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(repo)}/commits/{urllib.parse.quote(sha)}"
        )
        if not isinstance(data, dict):
            raise GitHubAPIError(f"Unexpected commit response for {owner}/{repo}@{sha}")
        commit = data.get("commit") or {}
        committer = commit.get("committer") or {}
        author = commit.get("author") or {}
        ts = committer.get("date") or author.get("date")
        if not isinstance(ts, str) or len(ts) < 10:
            raise GitHubAPIError(f"Commit {owner}/{repo}@{sha} missing date")
        return ts


def normalize_release_title(repo: str, tag: str, raw_name: str | None) -> str:
    """Return a clean optional subtitle only if distinct from repo/tag."""
    if not raw_name:
        return ""
    name = " ".join(raw_name.strip().split())
    low = name.lower()
    if low in {
        tag.lower(),
        tag.lstrip("v").lower(),
        f"{repo} {tag}".lower(),
        f"{repo} {tag.lstrip('v')}".lower(),
    }:
        return ""
    if len(name) > 48:
        name = name[:45].rstrip() + "..."
    return name


def collect_releases(
    client: GitHubClient,
    owner: str,
    exclude_repos: frozenset[str] = DEFAULT_EXCLUDE_REPOS,
    max_per_repo: int = 2,
    max_total: int = 6,
) -> list[ReleaseEntry]:
    repos = client.list_public_source_repos(owner)
    excluded_low = {r.lower() for r in exclude_repos}
    collected: list[ReleaseEntry] = []

    for repo_obj in repos:
        if repo_obj.get("private") or repo_obj.get("fork") or repo_obj.get("archived"):
            continue
        name = repo_obj.get("name")
        if not isinstance(name, str) or name.lower() in excluded_low:
            continue

        repo_entries: list[ReleaseEntry] = []
        seen_tags: set[str] = set()

        # 1. Prefer formal GitHub Releases (skip drafts)
        for rel in client.list_releases(owner, name, limit=max(5, max_per_repo * 2)):
            if rel.get("draft"):
                continue
            tag = str(rel.get("tag_name") or "").strip()
            pub = str(rel.get("published_at") or rel.get("created_at") or "").strip()
            url = str(rel.get("html_url") or f"https://github.com/{owner}/{name}/releases/tag/{tag}").strip()
            if not tag or len(pub) < 10:
                continue
            seen_tags.add(tag)
            repo_entries.append(
                ReleaseEntry(
                    repo=name,
                    tag=tag,
                    title=normalize_release_title(name, tag, rel.get("name")),
                    url=url,
                    date=pub[:10],
                    published_at=pub,
                    source="release",
                )
            )
            if len(repo_entries) >= max_per_repo:
                break

        # 2. If fewer than max_per_repo formal Releases, include SemVer git tags
        if len(repo_entries) < max_per_repo:
            for tag_obj in client.list_tags(owner, name, limit=10):
                tag = str(tag_obj.get("name") or "").strip()
                if not tag or tag in seen_tags or not SEMVER_TAG_RE.match(tag):
                    continue
                sha = str((tag_obj.get("commit") or {}).get("sha") or "").strip()
                if not sha:
                    continue
                ts = client.get_commit_date(owner, name, sha)
                seen_tags.add(tag)
                repo_entries.append(
                    ReleaseEntry(
                        repo=name,
                        tag=tag,
                        title="",
                        url=f"https://github.com/{owner}/{name}/releases/tag/{urllib.parse.quote(tag)}",
                        date=ts[:10],
                        published_at=ts,
                        source="tag",
                    )
                )
                if len(repo_entries) >= max_per_repo:
                    break

        collected.extend(repo_entries)

    collected.sort(key=lambda e: (e.published_at, e.repo.lower(), e.tag), reverse=True)
    return collected[:max_total]


def format_releases_markdown(entries: list[ReleaseEntry]) -> str:
    if not entries:
        return "_No public releases yet — check back soon._"
    lines: list[str] = []
    for e in entries:
        suffix = f" — {e.title}" if e.title else ""
        lines.append(f"- [**{e.repo}** `{e.tag}`]({e.url}){suffix} · `{e.date}`")
    return "\n".join(lines)


def replace_section(readme: str, new_body: str) -> str:
    start_count = readme.count(START_MARKER)
    end_count = readme.count(END_MARKER)
    if start_count != 1 or end_count != 1:
        raise ValueError(
            f"README must contain exactly one {START_MARKER!r} and one {END_MARKER!r} "
            f"(found start={start_count}, end={end_count})"
        )
    start_idx = readme.index(START_MARKER) + len(START_MARKER)
    end_idx = readme.index(END_MARKER)
    if end_idx < start_idx:
        raise ValueError("END_MARKER appears before START_MARKER in README")
    return f"{readme[:start_idx]}\n{new_body}\n{readme[end_idx:]}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sync public GitHub Releases into profile README.md")
    parser.add_argument("--owner", default="VanXQ", help="GitHub username (default: VanXQ)")
    parser.add_argument("--readme", type=Path, default=DEFAULT_README, help="Path to README.md")
    parser.add_argument("--max-per-repo", type=int, default=2, help="Max releases shown per repo")
    parser.add_argument("--max-total", type=int, default=6, help="Max total releases shown")
    parser.add_argument("--dry-run", action="store_true", help="Print generated block without modifying README")
    args = parser.parse_args(argv)

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    client = GitHubClient(token=token)
    entries = collect_releases(
        client=client,
        owner=args.owner,
        max_per_repo=args.max_per_repo,
        max_total=args.max_total,
    )
    rendered = format_releases_markdown(entries)

    if args.dry_run:
        print(rendered)
        return 0

    original = args.readme.read_text(encoding="utf-8")
    updated = replace_section(original, rendered)
    if updated == original:
        print(f"README up to date ({len(entries)} entries, no changes).")
        return 0

    args.readme.write_text(updated, encoding="utf-8")
    print(f"Updated {args.readme} with {len(entries)} release entries.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
