#!/usr/bin/env python3
"""Circular HUD frame around Midhun's real GitHub avatar.

The portrait pixels are embedded unchanged. Only the frame differs between
the dark and light files. Regenerate with the avatar saved at the path below:

    python3 scripts/generate_portrait_core.py
"""

from __future__ import annotations

import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AVATAR = Path("/tmp/avatar-raw")
OUT = ROOT / "assets"

# Square canvas. The photo sits in a circle that matches the avatar's own circle.
W = 320
CX = CY = 160
PHOTO = 248
PHOTO_R = PHOTO / 2


def frame(theme: str) -> dict[str, str]:
    if theme == "dark":
        return {
            "glow": "#1f8f4e",
            "glow_opacity": "0.75",
            "ring": "#1f6f43",
            "ring_bright": "#3ddc84",
            "amber": "#e3b341",
            "tick": "#1f8f4e",
            "bracket": "#3ddc84",
        }
    return {
        "glow": "#1f8f4e",
        "glow_opacity": "0.55",
        "ring": "#146c36",
        "ring_bright": "#1f8f4e",
        "amber": "#8a5a00",
        "tick": "#1f6f43",
        "bracket": "#146c36",
    }


def svg(theme: str, png_b64: str) -> str:
    c = frame(theme)
    title = "Illustrated portrait of Midhun Krishnan"
    desc = (
        "His GitHub avatar, an illustrated portrait with headphones and a hoodie, "
        "set in a circular frame."
    )
    x = CX - PHOTO_R
    ticks = [
        f'<g transform="translate({CX},{CY})">'
        + "".join(
            f'<line x1="0" y1="-140" x2="0" y2="-133" stroke="{c["tick"]}" '
            f'stroke-width="1.5" transform="rotate({i * 30})"/>'
            for i in range(12)
        )
        + "</g>"
    ]
    brackets = []
    pad, arm = 16, 18
    corners = (
        (pad, pad, 1, 1),
        (W - pad, pad, -1, 1),
        (pad, W - pad, 1, -1),
        (W - pad, W - pad, -1, -1),
    )
    for bx, by, sx, sy in corners:
        brackets.append(
            f'<path d="M{bx + sx * arm} {by} H{bx} V{by + sy * arm}" fill="none" '
            f'stroke="{c["bracket"]}" stroke-width="1.6" stroke-linecap="square"/>'
        )
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{W}" viewBox="0 0 {W} {W}" role="img" aria-labelledby="title desc">
<title id="title">{title}</title>
<desc id="desc">{desc}</desc>
<defs>
  <clipPath id="face"><circle cx="{CX}" cy="{CY}" r="{PHOTO_R}"/></clipPath>
  <radialGradient id="glow" cx="50%" cy="50%" r="50%">
    <stop offset="62%" stop-color="{c["glow"]}" stop-opacity="0"/>
    <stop offset="82%" stop-color="{c["glow"]}" stop-opacity="{c["glow_opacity"]}"/>
    <stop offset="100%" stop-color="{c["glow"]}" stop-opacity="0"/>
  </radialGradient>
</defs>
<circle cx="{CX}" cy="{CY}" r="156" fill="url(#glow)">
  <animate attributeName="opacity" values="0.55;1;0.55" dur="4.5s" repeatCount="indefinite"/>
</circle>
{''.join(brackets)}
{''.join(ticks)}
<image x="{x}" y="{x}" width="{PHOTO}" height="{PHOTO}" clip-path="url(#face)" preserveAspectRatio="xMidYMid slice" xlink:href="data:image/png;base64,{png_b64}"/>
<circle cx="{CX}" cy="{CY}" r="{PHOTO_R + 2}" fill="none" stroke="{c["ring"]}" stroke-width="1.5"/>
<g>
  <animateTransform attributeName="transform" type="rotate" from="0 {CX} {CY}" to="360 {CX} {CY}" dur="18s" repeatCount="indefinite"/>
  <circle cx="{CX}" cy="{CY}" r="132" fill="none" stroke="{c["ring_bright"]}" stroke-width="1.4" stroke-dasharray="10 14" stroke-linecap="round"/>
</g>
<g>
  <animateTransform attributeName="transform" type="rotate" from="0 {CX} {CY}" to="360 {CX} {CY}" dur="7s" repeatCount="indefinite"/>
  <circle cx="{CX}" cy="{CY}" r="132" fill="none" stroke="{c["ring_bright"]}" stroke-width="3" stroke-dasharray="46 784" stroke-linecap="round" opacity="0.95"/>
</g>
<g>
  <animateTransform attributeName="transform" type="rotate" from="360 {CX} {CY}" to="0 {CX} {CY}" dur="16s" repeatCount="indefinite"/>
  <circle cx="{CX}" cy="22" r="3.5" fill="{c["ring_bright"]}"/>
  <circle cx="298" cy="{CY}" r="2.6" fill="{c["amber"]}"/>
  <circle cx="{CX}" cy="298" r="2.6" fill="{c["ring"]}"/>
</g>
</svg>
'''


def main() -> None:
    raw = AVATAR.read_bytes()
    encoded = base64.b64encode(raw).decode("ascii")
    OUT.mkdir(exist_ok=True)
    for theme in ("dark", "light"):
        path = OUT / f"portrait-core-{theme}.svg"
        path.write_text(svg(theme, encoded), encoding="utf-8")
        print(f"{path.name:24} {path.stat().st_size:7} bytes")


if __name__ == "__main__":
    main()
