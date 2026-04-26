from __future__ import annotations

import html
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mahjong_core.tiles import HONOR_NAMES, SUIT_NAMES, TILE_COUNT, tile_code

ASSET_DIR = ROOT / "assets" / "tiles"

SUIT_COLORS = {
    0: "#b42318",
    1: "#1d4ed8",
    2: "#15803d",
}
HONOR_COLORS = {
    27: "#111827",
    28: "#111827",
    29: "#111827",
    30: "#111827",
    31: "#b42318",
    32: "#15803d",
    33: "#6b7280",
}


def svg_text(value: str) -> str:
    return "".join(char if ord(char) < 128 else f"&#{ord(char)};" for char in html.escape(value))


def tile_svg(tile: int) -> str:
    if tile < 27:
        suit, rank = divmod(tile, 9)
        main = str(rank + 1)
        sub = SUIT_NAMES[suit]
        color = SUIT_COLORS[suit]
        middle = f"""
  <text x="80" y="94" class="rank" fill="{color}">{svg_text(main)}</text>
  <text x="80" y="151" class="suit" fill="{color}">{svg_text(sub)}</text>"""
    else:
        main = HONOR_NAMES[tile - 27]
        color = HONOR_COLORS[tile]
        middle = f"""
  <text x="80" y="126" class="honor" fill="{color}">{svg_text(main)}</text>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="160" height="220" viewBox="0 0 160 220" role="img">
  <defs>
    <linearGradient id="tileFace" x1="0" x2="0" y1="0" y2="1">
      <stop offset="0" stop-color="#ffffff"/>
      <stop offset="0.58" stop-color="#fffaf0"/>
      <stop offset="1" stop-color="#f1e5cf"/>
    </linearGradient>
    <filter id="shadow" x="-15%" y="-12%" width="130%" height="130%">
      <feDropShadow dx="0" dy="8" stdDeviation="5" flood-color="#475569" flood-opacity="0.22"/>
    </filter>
  </defs>
  <rect x="12" y="8" width="136" height="196" rx="15" fill="#d7c2a0" filter="url(#shadow)"/>
  <rect x="16" y="10" width="128" height="186" rx="13" fill="url(#tileFace)" stroke="#d7c2a0" stroke-width="3"/>
  <rect x="26" y="22" width="108" height="150" rx="11" fill="#fffdf8" stroke="#eadfc9" stroke-width="2"/>
  <style>
    text {{ font-family: "Noto Sans TC", "Microsoft JhengHei", "PingFang TC", Arial, sans-serif; text-anchor: middle; dominant-baseline: middle; }}
    .rank {{ font-size: 72px; font-weight: 800; }}
    .suit {{ font-size: 42px; font-weight: 800; }}
    .honor {{ font-size: 78px; font-weight: 900; }}
    .code {{ font-size: 16px; font-weight: 700; fill: #8a6d3b; letter-spacing: 1px; }}
  </style>{middle}
  <text x="80" y="184" class="code">{svg_text(tile_code(tile).upper())}</text>
</svg>
"""


def main() -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    for tile in range(TILE_COUNT):
        (ASSET_DIR / f"{tile_code(tile)}.svg").write_text(tile_svg(tile), encoding="utf-8")
    print(f"Generated {TILE_COUNT} tile images in {ASSET_DIR}")


if __name__ == "__main__":
    main()
