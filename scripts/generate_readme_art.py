#!/usr/bin/env python3
"""Banner and journey art for the profile README.

Text stays as SVG <text> (no embedded font) so the files stay small.
Regenerate with:

    python3 scripts/generate_readme_art.py
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"

FONT = "ui-monospace, SFMono-Regular, Menlo, Consolas, Liberation Mono, monospace"

DARK = {
    "bg": "#070b10",
    "frame": "#1f6f43",
    "green": "#3ddc84",
    "mid": "#1f9a4a",
    "deep": "#145c32",
    "amber": "#e3b341",
    "text": "#c9d1d9",
    "muted": "#8b949e",
    "dim": "#6e7681",
    "rule": "#143d28",
    "core": "#10261a",
    "dot_a": "#1f9a4a",
    "dot_b": "#3ddc84",
    "dot_c": "#145c32",
}

LIGHT = {
    "bg": "#f3f7f4",
    "frame": "#1f6f43",
    "green": "#146c36",
    "mid": "#1f8f4e",
    "deep": "#0d4f2c",
    "amber": "#8a5a00",
    "text": "#1c2b24",
    "muted": "#4d6258",
    "dim": "#5c6b63",
    "rule": "#c5ddcc",
    "core": "#e5f3ea",
    "dot_a": "#1f8f4e",
    "dot_b": "#146c36",
    "dot_c": "#9be9a8",
}


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def fade(begin: str, dur: str = "0.35s") -> str:
    return (
        f'<animate attributeName="opacity" values="0;1" begin="{begin}" '
        f'dur="{dur}" fill="freeze"/>'
    )


def banner(c: dict[str, str]) -> str:
    title = "Midhun Krishnan — agent boot"
    desc = (
        "Midhun Krishnan, Python and Generative AI developer. "
        "Backend and AI apps. BCA at Yenepoya University, 2028. "
        "Thiruvananthapuram, Kerala. Open to Python and GenAI internships."
    )
    w, h = 780, 232
    prompt_size = 15
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
        f"<title id=\"title\">{esc(title)}</title>",
        f"<desc id=\"desc\">{esc(desc)}</desc>",
        f'<rect width="{w}" height="{h}" rx="16" fill="{c["bg"]}"/>',
        f'<rect x="1.25" y="1.25" width="{w - 2.5}" height="{h - 2.5}" rx="15" '
        f'fill="none" stroke="{c["frame"]}" stroke-width="1.5"/>',
        f'<circle cx="20" cy="20" r="4" fill="{c["dot_a"]}"/>',
        f'<circle cx="34" cy="20" r="4" fill="{c["dot_b"]}"/>',
        f'<circle cx="48" cy="20" r="4" fill="{c["dot_c"]}"/>',
        f'<text x="64" y="25" fill="{c["green"]}" font-family="{FONT}" font-size="13">'
        "midhun@agent:~</text>",
        f'<text x="{w - 28}" y="25" text-anchor="end" fill="{c["dim"]}" '
        f'font-family="{FONT}" font-size="12">boot --profile</text>',
        f'<path d="M16 38 H{w - 16}" stroke="{c["rule"]}" stroke-width="1"/>',
        # Prompt line.
        f'<g opacity="1">{fade("0.05s")}'
        f'<text x="28" y="68" font-family="{FONT}" font-size="{prompt_size}">'
        f'<tspan fill="{c["green"]}">$ </tspan>'
        f'<tspan fill="{c["dim"]}">boot --profile</tspan>'
        f'<tspan fill="{c["green"]}"> █'
        '<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.55;0.55;1" '
        'dur="1.15s" repeatCount="indefinite" calcMode="discrete"/>'
        "</tspan></text></g>",
        # Name.
        f'<g opacity="1">{fade("0.28s")}'
        f'<text x="28" y="112" fill="{c["text"]}" font-family="{FONT}" '
        f'font-size="34" font-weight="700">Midhun Krishnan</text></g>',
        f'<g opacity="1">{fade("0.48s")}'
        f'<text x="28" y="142" fill="{c["green"]}" font-family="{FONT}" font-size="16">'
        "Python &amp; Generative AI</text></g>",
        f'<g opacity="1">{fade("0.62s")}'
        f'<text x="28" y="164" fill="{c["muted"]}" font-family="{FONT}" font-size="14">'
        "backend + AI apps</text></g>",
        f'<path d="M28 180 H520" stroke="{c["rule"]}" stroke-width="1"/>',
        f'<g opacity="1">{fade("0.78s")}'
        f'<text x="28" y="204" fill="{c["text"]}" font-family="{FONT}" font-size="13">'
        "BCA · Yenepoya University · 2028</text>"
        f'<text x="28" y="224" fill="{c["muted"]}" font-family="{FONT}" font-size="13">'
        "Thiruvananthapuram, Kerala</text></g>",
        # Agent core.
        '<g opacity="1">' + fade("0.4s") +
        f'<circle cx="658" cy="128" r="62" fill="{c["core"]}" stroke="{c["frame"]}" stroke-width="1.25"/>'
        f'<circle cx="658" cy="128" r="48" fill="none" stroke="{c["deep"]}" stroke-width="1"/>'
        "</g>",
        f'<g opacity="1">{fade("0.55s")}'
        '<g>'
        '<animateTransform attributeName="transform" type="rotate" '
        'from="0 658 128" to="360 658 128" dur="18s" repeatCount="indefinite"/>'
        f'<circle cx="658" cy="128" r="54" fill="none" stroke="{c["green"]}" '
        'stroke-width="1.4" stroke-dasharray="5 8" stroke-linecap="round"/>'
        "</g></g>",
        f'<g opacity="1">{fade("0.7s")}'
        f'<circle cx="658" cy="128" r="5" fill="{c["green"]}">'
        '<animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>'
        "</circle>"
        f'<text x="658" y="122" text-anchor="middle" fill="{c["green"]}" '
        f'font-family="{FONT}" font-size="18" font-weight="700">MK</text>'
        f'<text x="658" y="144" text-anchor="middle" fill="{c["amber"]}" '
        f'font-family="{FONT}" font-size="11">OPEN</text>'
        f'<text x="658" y="208" text-anchor="middle" fill="{c["amber"]}" '
        f'font-family="{FONT}" font-size="11">internships</text>'
        "</g>",
        "</svg>",
        "",
    ]
    return "\n".join(parts)


def journey(c: dict[str, str]) -> str:
    title = "Journey of Midhun Krishnan"
    desc = (
        "From IT support at ICICI Prudential, to self-taught Python, "
        "to Generative AI. BCA at Yenepoya University, expected 2028. "
        "Open to Python and GenAI internships."
    )
    steps = [
        ("01", "IT support", "ICICI Prudential. Non-IT background."),
        ("02", "Self-taught Python", "Backends, APIs, and LLM clients."),
        ("03", "Generative AI", "BCA at Yenepoya University, 2028."),
    ]
    w, h = 440, 292
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
        f"<title id=\"title\">{esc(title)}</title>",
        f"<desc id=\"desc\">{esc(desc)}</desc>",
        f'<rect width="{w}" height="{h}" rx="16" fill="{c["bg"]}"/>',
        f'<rect x="1.25" y="1.25" width="{w - 2.5}" height="{h - 2.5}" rx="15" '
        f'fill="none" stroke="{c["frame"]}" stroke-width="1.5"/>',
        f'<circle cx="18" cy="18" r="3.5" fill="{c["dot_a"]}"/>',
        f'<circle cx="30" cy="18" r="3.5" fill="{c["dot_b"]}"/>',
        f'<circle cx="42" cy="18" r="3.5" fill="{c["dot_c"]}"/>',
        f'<text x="54" y="22" fill="{c["green"]}" font-family="{FONT}" font-size="12">'
        "journey.log</text>",
        f'<path d="M14 34 H{w - 14}" stroke="{c["rule"]}" stroke-width="1"/>',
        # Rail behind the three nodes.
        f'<path d="M32 58 V214" stroke="{c["rule"]}" stroke-width="2" stroke-linecap="round"/>',
    ]
    y0 = 62
    gap = 58
    for i, (index, label, detail) in enumerate(steps):
        y = y0 + i * gap
        parts.append(
            f'<g opacity="1">{fade(f"{0.15 + i * 0.18:.2f}s")}'
            f'<circle cx="32" cy="{y}" r="6" fill="{c["bg"]}" stroke="{c["green"]}" stroke-width="2"/>'
            f'<text x="52" y="{y - 6}" fill="{c["amber"]}" font-family="{FONT}" '
            f'font-size="12">{index}</text>'
            f'<text x="84" y="{y - 6}" fill="{c["text"]}" font-family="{FONT}" '
            f'font-size="16" font-weight="700">{esc(label)}</text>'
            f'<text x="52" y="{y + 16}" fill="{c["muted"]}" font-family="{FONT}" '
            f'font-size="13">{esc(detail)}</text>'
            "</g>"
        )
    parts.append(
        f'<g opacity="1">{fade("0.75s")}'
        f'<text x="32" y="268" fill="{c["amber"]}" font-family="{FONT}" font-size="13">'
        "open to Python &amp; GenAI internships</text></g>"
    )
    parts.append("</svg>")
    parts.append("")
    return "\n".join(parts)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    files = {
        "banner-dark.svg": banner(DARK),
        "banner-light.svg": banner(LIGHT),
        "journey-dark.svg": journey(DARK),
        "journey-light.svg": journey(LIGHT),
    }
    for name, svg in files.items():
        path = OUT / name
        path.write_text(svg, encoding="utf-8")
        print(f"{name:22} {path.stat().st_size:6} bytes")


if __name__ == "__main__":
    main()
