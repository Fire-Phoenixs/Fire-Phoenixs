#!/usr/bin/env python3
"""Fetch live OpenFace witness stats for homelab-cn-01 and render light/dark SVGs."""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

WITNESS_ID = "homelab-cn-01"
PUBKEY_SHORT = "65983a2f…100b712"
ENDPOINTS = [
    "https://openface.co/api/v1/witnesses",
    "https://openface.fi/api/v1/witnesses",
    "https://openface.cx/api/v1/witnesses",
]

ROOT = Path(__file__).resolve().parent.parent
LIGHT_PATH = ROOT / "assets" / "openface-light.svg"
DARK_PATH = ROOT / "assets" / "openface-dark.svg"


def fetch_witness_count():
    last_err = None
    for url in ENDPOINTS:
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "Fire-Phoenixs-Profile-Card/1.0"}
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            items = data.get("items") or []
            for item in items:
                if item.get("witness_id") == WITNESS_ID:
                    return int(item.get("verified_count", 0)), int(data.get("count", len(items)))
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"Failed to fetch witness stats from all endpoints: {last_err}")


def read_existing_count():
    if not LIGHT_PATH.exists():
        return None
    m = re.search(r"(\d+)\s+verified", LIGHT_PATH.read_text(encoding="utf-8"))
    return int(m.group(1)) if m else None


def render_svg(theme: str, verified_count: int, total_witnesses: int, updated_str: str) -> str:
    if theme == "light":
        line_c = "#E4DDD3"
        accent_c = "#A6634B"
        title_c = "#231F1C"
        body_c = "#665F57"
        muted_c = "#978E83"
        dot_c = "#67896D"
    else:
        line_c = "#262422"
        accent_c = "#C48A72"
        title_c = "#EAE4DA"
        body_c = "#9F978C"
        muted_c = "#6D665E"
        dot_c = "#7FA883"

    serif = "'Iowan Old Style','Palatino Linotype','Book Antiqua',Georgia,'Noto Serif SC','Songti SC','STSong',serif"
    mono = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
    sans = "'PingFang SC','Hiragino Sans GB','Microsoft YaHei UI','Segoe UI',-apple-system,sans-serif"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="96" viewBox="0 0 960 96" role="img" aria-label="OpenFace Independent Witness homelab-cn-01 ({verified_count} verified)">
  <line x1="4" y1="0.5" x2="956" y2="0.5" stroke="{line_c}" stroke-width="1"/>

  <text x="4" y="34" font-family="{serif}" font-size="13" font-style="italic" fill="{accent_c}">OF</text>
  <text x="44" y="35" font-family="{serif}" font-size="18.5" font-weight="400" letter-spacing="-0.1" fill="{title_c}">OpenFace Witness · {WITNESS_ID}</text>

  <circle cx="776" cy="30" r="3.6" fill="{dot_c}"/>
  <text x="787" y="34" font-family="{mono}" font-size="11.5" fill="{muted_c}">Ed25519</text>
  <g transform="translate(856, 24.5)" stroke="{muted_c}" stroke-width="1.2" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M5.5 1L1.5 2.7v3.1c0 2.5 1.7 4.7 4 5.3 2.3-.6 4-2.8 4-5.3V2.7L5.5 1Z"/><path d="M3.7 5.8l1.2 1.2 2.4-2.4"/></g>
  <text x="873" y="34" font-family="{mono}" font-size="11.5" fill="{body_c}">{verified_count} verified</text>

  <text x="44" y="60" font-family="{sans}" font-size="12.5" fill="{body_c}">去中心化开源模型权重永久归档网络独立加密见证节点（全球 {total_witnesses} 席之一）与 3.2 TB 做种节点，守护濒危权重</text>
  <text x="44" y="81" font-family="{mono}" font-size="10.8" fill="{muted_c}">pubkey {PUBKEY_SHORT}  ·  ap-east  ·  openface-witness.txt  ·  synced {updated_str}</text>

  <line x1="4" y1="95.5" x2="956" y2="95.5" stroke="{line_c}" stroke-width="1"/>
</svg>
'''


def main():
    try:
        verified_count, total_witnesses = fetch_witness_count()
    except Exception as exc:
        print(f"WARNING: {exc}", file=sys.stderr)
        if LIGHT_PATH.exists() and DARK_PATH.exists():
            print("Keeping existing SVGs unchanged.")
            return 0
        return 1

    prev = read_existing_count()
    force = os.environ.get("FORCE_RENDER", "") == "1"
    if prev == verified_count and not force and LIGHT_PATH.exists() and DARK_PATH.exists():
        print(f"No change (verified_count={verified_count}); skipping rewrite.")
        return 0

    updated_str = datetime.now(timezone.utc).strftime("%Y-%m-%d UTC")
    LIGHT_PATH.write_text(
        render_svg("light", verified_count, total_witnesses, updated_str),
        encoding="utf-8",
    )
    DARK_PATH.write_text(
        render_svg("dark", verified_count, total_witnesses, updated_str),
        encoding="utf-8",
    )
    print(f"Rendered OpenFace witness cards: verified_count={verified_count}, total_witnesses={total_witnesses}, synced={updated_str}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())