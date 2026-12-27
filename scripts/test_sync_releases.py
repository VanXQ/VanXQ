#!/usr/bin/env python3
"""Unit tests for scripts/sync_releases.py (zero network)."""

from __future__ import annotations

import unittest

from sync_releases import (
    END_MARKER,
    GitHubAPIError,
    START_MARKER,
    collect_releases,
    format_releases_markdown,
    replace_section,
)


class FakeGitHubClient:
    def __init__(self, repos, releases, tags, commit_dates):
        self.repos = repos
        self.releases = releases
        self.tags = tags
        self.commit_dates = commit_dates

    def list_public_source_repos(self, owner: str):
        return list(self.repos)

    def list_releases(self, owner: str, repo: str, limit: int = 10):
        return list(self.releases.get(repo, []))[:limit]

    def list_tags(self, owner: str, repo: str, limit: int = 10):
        return list(self.tags.get(repo, []))[:limit]

    def get_commit_date(self, owner: str, repo: str, sha: str):
        return self.commit_dates[(repo, sha)]


class SyncReleasesTests(unittest.TestCase):
    def test_filters_private_forks_archived_and_excluded(self):
        client = FakeGitHubClient(
            repos=[
                {"name": "VanClean", "private": True, "fork": False, "archived": False},
                {"name": "SomeFork", "private": False, "fork": True, "archived": False},
                {"name": "OldArchive", "private": False, "fork": False, "archived": True},
                {"name": "VanXQ", "private": False, "fork": False, "archived": False},
                {"name": "image", "private": False, "fork": False, "archived": False},
                {"name": "SnapSeal", "private": False, "fork": False, "archived": False},
            ],
            releases={
                "VanClean": [{"tag_name": "v9.9.9", "published_at": "2026-12-27T00:00:00Z", "draft": False}],
                "SomeFork": [{"tag_name": "v1.0.0", "published_at": "2026-12-27T00:00:00Z", "draft": False}],
                "OldArchive": [{"tag_name": "v1.0.0", "published_at": "2026-12-27T00:00:00Z", "draft": False}],
                "VanXQ": [{"tag_name": "v1.0.0", "published_at": "2026-12-27T00:00:00Z", "draft": False}],
                "SnapSeal": [],
            },
            tags={
                "SnapSeal": [
                    {"name": "v1.1.0", "commit": {"sha": "aaa111"}},
                    {"name": "not-semver", "commit": {"sha": "bbb222"}},
                    {"name": "v1.0.0", "commit": {"sha": "ccc333"}},
                    {"name": "v0.9.0", "commit": {"sha": "ddd444"}},
                ],
            },
            commit_dates={
                ("SnapSeal", "aaa111"): "2026-12-25T15:33:58Z",
                ("SnapSeal", "ccc333"): "2026-12-25T14:54:34Z",
                ("SnapSeal", "ddd444"): "2026-12-20T10:00:00Z",
            },
        )
        entries = collect_releases(client, owner="VanXQ", max_per_repo=2, max_total=6)
        self.assertEqual([(e.repo, e.tag, e.source) for e in entries], [
            ("SnapSeal", "v1.1.0", "tag"),
            ("SnapSeal", "v1.0.0", "tag"),
        ])

    def test_prefers_formal_release_skips_drafts_and_deduplicates_tags(self):
        client = FakeGitHubClient(
            repos=[
                {"name": "SnapSeal", "private": False, "fork": False, "archived": False},
                {"name": "VoiceInput", "private": False, "fork": False, "archived": False},
            ],
            releases={
                "SnapSeal": [
                    {"tag_name": "v1.2.0-draft", "published_at": "2026-12-27T00:00:00Z", "draft": True},
                    {
                        "tag_name": "v1.1.0",
                        "name": "SnapSeal v1.1.0",
                        "published_at": "2026-12-26T09:00:00Z",
                        "html_url": "https://github.com/VanXQ/SnapSeal/releases/tag/v1.1.0",
                        "draft": False,
                    },
                ],
                "VoiceInput": [
                    {
                        "tag_name": "v2.0.0",
                        "name": "Whisper Metal Dual Engine",
                        "published_at": "2026-12-27T01:00:00Z",
                        "html_url": "https://github.com/VanXQ/VoiceInput/releases/tag/v2.0.0",
                        "draft": False,
                    },
                ],
            },
            tags={
                "SnapSeal": [
                    {"name": "v1.1.0", "commit": {"sha": "aaa111"}},
                    {"name": "v1.0.0", "commit": {"sha": "ccc333"}},
                ],
                "VoiceInput": [],
            },
            commit_dates={
                ("SnapSeal", "ccc333"): "2026-12-25T14:54:34Z",
            },
        )
        entries = collect_releases(client, owner="VanXQ", max_per_repo=2, max_total=6)
        self.assertEqual([(e.repo, e.tag, e.title, e.source) for e in entries], [
            ("VoiceInput", "v2.0.0", "Whisper Metal Dual Engine", "release"),
            ("SnapSeal", "v1.1.0", "", "release"),
            ("SnapSeal", "v1.0.0", "", "tag"),
        ])
        md = format_releases_markdown(entries)
        self.assertIn("[**VoiceInput** `v2.0.0`](https://github.com/VanXQ/VoiceInput/releases/tag/v2.0.0) — Whisper Metal Dual Engine · `2026-12-27`", md)
        self.assertIn("[**SnapSeal** `v1.1.0`](https://github.com/VanXQ/SnapSeal/releases/tag/v1.1.0) · `2026-12-26`", md)

    def test_replace_section_is_idempotent_and_fails_on_missing_markers(self):
        readme = f"Header\n{START_MARKER}\nold\n{END_MARKER}\nFooter\n"
        once = replace_section(readme, "- item 1")
        twice = replace_section(once, "- item 1")
        self.assertEqual(once, twice)
        self.assertEqual(once, f"Header\n{START_MARKER}\n- item 1\n{END_MARKER}\nFooter\n")

        with self.assertRaises(ValueError):
            replace_section("No markers here", "- item 1")

    def test_api_error_propagates_without_swallowing(self):
        class BrokenClient(FakeGitHubClient):
            def list_public_source_repos(self, owner: str):
                raise GitHubAPIError("HTTP 503")

        with self.assertRaises(GitHubAPIError):
            collect_releases(BrokenClient([], {}, {}, {}), owner="VanXQ")


if __name__ == "__main__":
    unittest.main()
