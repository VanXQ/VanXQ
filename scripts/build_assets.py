#!/usr/bin/env python3
"""Generate dark & light GitHub profile SVG headers from a single source of truth.

Zero third-party dependencies. Re-run after editing CONFIG to keep both
assets/header-dark.svg and assets/header-light.svg strictly in sync.
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
README_PATH = ROOT / "README.md"

CONFIG = {
    "handle": "VanXQ",
    "descriptor": "/  tinkering lab & systems notes",
    "subtitle": "折腾极简原生 macOS 工具矩阵、自组家庭 NAS 基建与本地工作流。",
    "tags": "macOS Native  ·  Zero-AppKit CLIs  ·  Home NAS  ·  Zero-Trust Mesh",
    "status": "building",
    "width": 800,
    "height": 152,
    "margin_x": 30,
    "pill_width": 100,
}

THEMES = {
    "dark": {
        "bg_start": "#161b22",
        "bg_end": "#0d1117",
        "border": "#30363d",
        "grid": "#21262d",
        "grid_opacity": "0.72",
        "accent": "#58a6ff",
        "title": "#f0f6fc",
        "descriptor": "#8b949e",
        "subtitle": "#c9d1d9",
        "tags": "#7d8590",
        "pill_bg": "#161b22",
        "pill_border": "#30363d",
        "pill_dot": "#3fb950",
        "pill_text": "#c9d1d9",
    },
    "light": {
        "bg_start": "#f6f8fa",
        "bg_end": "#ffffff",
        "border": "#d0d7de",
        "grid": "#eaeef2",
        "grid_opacity": "0.90",
        "accent": "#0969da",
        "title": "#1f2328",
        "descriptor": "#656d76",
        "subtitle": "#424a53",
        "tags": "#656d76",
        "pill_bg": "#ffffff",
        "pill_border": "#d0d7de",
        "pill_dot": "#1a7f37",
        "pill_text": "#1f2328",
    },
}


def render_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    w = CONFIG["width"]
    h = CONFIG["height"]
    mx = CONFIG["margin_x"]
    pill_w = CONFIG["pill_width"]
    pill_x = w - mx - pill_w
    handle = escape(CONFIG["handle"])
    descriptor = escape(CONFIG["descriptor"])
    subtitle = escape(CONFIG["subtitle"])
    tags = escape(CONFIG["tags"])
    status = escape(CONFIG["status"])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{handle} — Tinkering Lab &amp; Systems Notes">
  <defs>
    <linearGradient id="bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg_start']}" />
      <stop offset="100%" stop-color="{t['bg_end']}" />
    </linearGradient>
    <pattern id="grid-{theme_name}" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t['grid']}" stroke-width="0.85" />
    </pattern>
    <clipPath id="frame-clip-{theme_name}">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" ry="10" />
    </clipPath>
  </defs>

  <g clip-path="url(#frame-clip-{theme_name})">
    <rect width="{w}" height="{h}" fill="url(#bg-{theme_name})" />
    <rect width="{w}" height="{h}" fill="url(#grid-{theme_name})" opacity="{t['grid_opacity']}" />
  </g>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" ry="10" fill="none" stroke="{t['border']}" stroke-width="1" />

  <!-- Left architectural accent bar -->
  <rect x="{mx}" y="30" width="3" height="92" rx="1.5" fill="{t['accent']}" />

  <!-- Title & descriptor -->
  <text x="50" y="59" fill="{t['title']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="27" font-weight="700" letter-spacing="-0.6">{handle}</text>
  <text x="154" y="59" fill="{t['descriptor']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="13.5" font-weight="400">{descriptor}</text>

  <!-- Subtitle -->
  <text x="50" y="91" fill="{t['subtitle']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif" font-size="13.5" font-weight="400">{subtitle}</text>

  <!-- Subtle bottom domain strip -->
  <text x="50" y="118" fill="{t['tags']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11.5" letter-spacing="0.2">{tags}</text>

  <!-- Right status pill -->
  <g transform="translate({pill_x}, 38)">
    <rect x="0" y="0" width="{pill_w}" height="28" rx="14" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1" />
    <circle cx="16" cy="14" r="3.5" fill="{t['pill_dot']}" />
    <text x="28" y="18" fill="{t['pill_text']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11.5" font-weight="500">{status}</text>
  </g>
</svg>
'''


def verify_svg(path: Path) -> None:
    content = path.read_text(encoding="utf-8")
    root = ET.fromstring(content)
    assert root.tag.endswith("svg"), f"Unexpected root tag in {path}: {root.tag}"
    assert root.attrib.get("viewBox") == f"0 0 {CONFIG['width']} {CONFIG['height']}"
    for placeholder in ("TODO", "TBD", "example.com", "your@email"):
        assert placeholder not in content, f"Placeholder {placeholder!r} found in {path}"


def verify_readme() -> None:
    if not README_PATH.exists():
        return
    readme = README_PATH.read_text(encoding="utf-8")
    for rel in ("./assets/header-dark.svg", "./assets/header-light.svg"):
        assert rel in readme, f"README.md missing reference to {rel}"
    for marker in ("<!-- recent_releases:start -->", "<!-- recent_releases:end -->"):
        assert readme.count(marker) == 1, f"README.md must contain exactly one {marker}"
    for placeholder in ("TODO", "TBD", "example.com", "your@email"):
        assert placeholder not in readme, f"Placeholder {placeholder!r} found in README.md"
    for private_leak in (
        "obsidian-v",
        "obsidian-research-vault",
        "icme2027",
        "hwnas",
        "ha500",
        "tailb2c131",
        "192.168.",
        "/users/van_xq",
        "van local dev signer",
        "vancast",
        "vanclean",
        "vandays",
        "vanvoice",
        "mac-ops",
    ):
        assert private_leak not in readme.lower(), f"Private identifier {private_leak!r} leaked in README.md"


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        out = ASSETS_DIR / f"header-{theme}.svg"
        out.write_text(render_svg(theme), encoding="utf-8")
        verify_svg(out)
        print(f"generated & verified: {out.relative_to(ROOT)}")
    verify_readme()
    print("README.md checks passed.")


if __name__ == "__main__":
    main()
