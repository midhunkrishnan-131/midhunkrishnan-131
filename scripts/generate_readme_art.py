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
        f'<animate class="anim" attributeName="opacity" values="0;1" begin="{begin}" '
        f'dur="{dur}" fill="freeze"/>'
    )


MOTION = """<style>
.static { display: none; }
.boot { animation-name: pop; animation-duration: 0.4s; animation-timing-function: linear; animation-fill-mode: forwards; animation-delay: var(--d, 0s); }
.wipe { animation: wipe 0.55s linear forwards; animation-delay: var(--d, 0s); }
.scan { animation: scan 3.6s linear infinite; }
.spin { transform-box: view-box; transform-origin: 724px 132px; animation: spin 16s linear infinite; }
.spinrev { transform-box: view-box; transform-origin: 724px 132px; animation: spin 9s linear infinite reverse; }
.blink { animation: blink 1.05s steps(2, end) infinite; }
.glitch { animation: glitch 5.2s linear infinite; }
.node { animation: pulse 2.8s ease-in-out infinite; animation-delay: var(--d, 0s); }
.corepulse { animation: pulse 2s ease-in-out infinite; }
.flow { animation: flow 2.4s linear infinite; }
.packet { animation: packet 2.4s linear infinite; }
.cycle { animation: cycle 6.6s linear infinite; animation-delay: var(--d, 0s); }
@keyframes pop { 0% { opacity: 0; } 100% { opacity: 1; } }
@keyframes wipe { from { width: var(--w); } to { width: 0px; } }
@keyframes scan { 0% { transform: translateY(0); } 50% { transform: translateY(210px); } 100% { transform: translateY(0); } }
@keyframes spin { to { transform: rotate(360deg); } }
@keyframes blink { 0%, 45% { opacity: 1; } 50%, 100% { opacity: 0; } }
@keyframes glitch { 0%, 42% { opacity: 0; } 45% { opacity: 0.8; } 48% { opacity: 0; } 52% { opacity: 0.45; } 56%, 100% { opacity: 0; } }
@keyframes pulse { 0%, 100% { opacity: 0.2; } 50% { opacity: 0.95; } }
@keyframes flow { to { stroke-dashoffset: -760; } }
@keyframes packet { to { transform: translateX(760px); } }
@keyframes cycle { 0% { opacity: 0; } 4% { opacity: 1; } 30% { opacity: 1; } 34%, 100% { opacity: 0; } }
@media (prefers-reduced-motion: reduce) {
  .anim { animation: none !important; display: none !important; }
  .boot { animation: none !important; opacity: 1 !important; }
  .static { display: inline !important; }
}
</style>"""


def banner(c: dict[str, str]) -> str:
    title = "Midhun Krishnan — agent boot"
    desc = (
        "Midhun Krishnan, Python and Generative AI developer. "
        "Backend and AI apps. BCA at Yenepoya University, 2028. "
        "Thiruvananthapuram, Kerala. Open to Python and GenAI internships."
    )
    w, h = 840, 280
    # Sits in the open field beside the name, not across the letters.
    nodes = [
        (500, 78), (560, 108), (620, 74), (660, 120),
        (520, 150), (590, 168), (650, 190), (545, 210),
    ]
    edges = [(0, 1), (1, 2), (2, 3), (1, 4), (4, 5), (5, 6), (4, 7), (5, 2)]
    net = [
        f'<g class="anim" opacity="0.55">'
    ]
    for a, b in edges:
        x1, y1 = nodes[a]
        x2, y2 = nodes[b]
        net.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c["green"]}" '
            f'stroke-width="1" opacity="0.35"/>'
        )
    for i, (x, y) in enumerate(nodes):
        net.append(
            f'<circle class="node" style="--d:{i * 0.28:.2f}s" cx="{x}" cy="{y}" r="2.4" '
            f'fill="{c["green"]}" opacity="0.35"/>'
        )
    net.append("</g>")

    def line(text: str, x: float, y: float, size: int, color: str, cover: float, begin: str, weight: str = "") -> str:
        weight_attr = f' font-weight="{weight}"' if weight else ""
        # opacity stays 1 if the animation does not run. `both` plays the fade when it does.
        return (
            f'<text x="{x}" y="{y}" fill="{color}" font-family="{FONT}" font-size="{size}"{weight_attr}>{text}</text>'
        )

    prompt = line("$ boot --profile", 28, 70, 15, c["green"], 210, "0.15s")
    name = line("Midhun Krishnan", 28, 116, 36, c["text"], 430, "0.55s", "700")
    role = line("Python &amp; Generative AI", 28, 150, 18, c["green"], 360, "1.2s")
    focus = line("backend + AI apps", 28, 174, 15, c["muted"], 260, "1.8s")
    studies = line("BCA · Yenepoya University · 2028", 28, 216, 14, c["text"], 380, "2.3s")
    place = line("Thiruvananthapuram, Kerala", 28, 238, 14, c["muted"], 320, "2.8s")
    status = line("open to Python &amp; GenAI internships", 28, 262, 14, c["amber"], 400, "3.3s")
    style = MOTION

    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
        f"<title id=\"title\">{esc(title)}</title>",
        f"<desc id=\"desc\">{esc(desc)}</desc>",
        style,
        f'<rect width="{w}" height="{h}" rx="16" fill="{c["bg"]}"/>',
        f'<rect x="1.25" y="1.25" width="{w - 2.5}" height="{h - 2.5}" rx="15" '
        f'fill="none" stroke="{c["frame"]}" stroke-width="1.5"/>',
        # Faint scanlines and one moving beam.
        f'<g class="anim" opacity="0.14">'
        + "".join(
            f'<line x1="18" y1="{y}" x2="{w - 18}" y2="{y}" stroke="{c["green"]}" stroke-width="1"/>'
            for y in range(46, h - 8, 6)
        )
        + "</g>",
        f'<rect class="anim scan" x="18" y="46" width="{w - 36}" height="28" fill="{c["green"]}" opacity="0.09"/>',
        "".join(net),
        f'<circle cx="20" cy="20" r="4" fill="{c["dot_a"]}"/>',
        f'<circle cx="34" cy="20" r="4" fill="{c["dot_b"]}"/>',
        f'<circle cx="48" cy="20" r="4" fill="{c["dot_c"]}"/>',
        f'<text x="64" y="25" fill="{c["green"]}" font-family="{FONT}" font-size="13">midhun@agent:~</text>',
        f'<text x="{w - 28}" y="25" text-anchor="end" fill="{c["dim"]}" font-family="{FONT}" font-size="12">boot sequence</text>',
        f'<path d="M16 38 H{w - 16}" stroke="{c["rule"]}" stroke-width="1"/>',
        prompt,
        f'<g class="anim">'
        f'<text class="glitch" x="31" y="116" fill="{c["green"]}" font-family="{FONT}" font-size="36" font-weight="700" opacity="0">Midhun Krishnan</text>'
        f'<text class="glitch" style="animation-delay:0.08s" x="25" y="116" fill="{c["amber"]}" font-family="{FONT}" font-size="36" font-weight="700" opacity="0">Midhun Krishnan</text>'
        "</g>",
        name,
        role,
        focus,
        f'<path d="M28 190 H560" stroke="{c["rule"]}" stroke-width="1"/>',
        studies,
        place,
        status,
        # Blinking cursor parked on the prompt row.
        f'<rect class="anim blink" x="236" y="56" width="10" height="16" rx="1" fill="{c["green"]}"/>',
        # Agent core.
        f'<circle cx="724" cy="132" r="58" fill="{c["core"]}" stroke="{c["frame"]}" stroke-width="1.25"/>',
        f'<circle cx="724" cy="132" r="44" fill="none" stroke="{c["deep"]}" stroke-width="1"/>',
        '<g class="anim spin">'
        f'<circle cx="724" cy="132" r="50" fill="none" stroke="{c["green"]}" stroke-width="1.6" stroke-dasharray="6 9" stroke-linecap="round"/>'
        "</g>",
        '<g class="anim spinrev">'
        f'<circle cx="724" cy="78" r="3.2" fill="{c["amber"]}"/>'
        f'<circle cx="774" cy="132" r="2.4" fill="{c["green"]}"/>'
        "</g>",
        f'<circle cx="724" cy="132" r="5" fill="{c["green"]}" class="anim corepulse"/>',
        f'<text x="724" y="126" text-anchor="middle" fill="{c["green"]}" font-family="{FONT}" font-size="18" font-weight="700">MK</text>',
        f'<text x="724" y="148" text-anchor="middle" fill="{c["amber"]}" font-family="{FONT}" font-size="11">OPEN</text>',
        "</svg>",
        "",
    ]
    return "\n".join(parts)


def stream(c: dict[str, str]) -> str:
    w, h = 760, 22
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
<title>Section divider</title>
{MOTION}
<line x1="0" y1="11" x2="{w}" y2="11" stroke="{c["rule"]}" stroke-width="2" stroke-dasharray="2 7"/>
<line class="anim flow" x1="0" y1="11" x2="{w}" y2="11" stroke="{c["green"]}" stroke-width="2" stroke-dasharray="36 {w - 36}" stroke-linecap="round"/>
<circle class="anim packet" cx="0" cy="11" r="3" fill="{c["amber"]}"/>
</svg>
'''


def building(c: dict[str, str]) -> str:
    title = "Currently building LUMO, MYX AI, and DevAssist"
    w, h = 560, 64
    names = ["LUMO", "MYX AI", "DevAssist"]
    cycles = []
    for i, name in enumerate(names):
        cycles.append(
            f'<text class="anim cycle" style="--d:-{i * 2.2:.1f}s" x="168" y="40" fill="{c["text"]}" '
            f'font-family="{FONT}" font-size="18" font-weight="700" opacity="0">{esc(name)}</text>'
        )
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
<title id="title">{esc(title)}</title>
<desc id="desc">Cycles the names LUMO, MYX AI, and DevAssist.</desc>
{MOTION}
<rect width="{w}" height="{h}" rx="12" fill="{c["bg"]}"/>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="11" fill="none" stroke="{c["frame"]}" stroke-width="1.25"/>
<circle cx="16" cy="16" r="3.2" fill="{c["dot_a"]}"/>
<circle cx="28" cy="16" r="3.2" fill="{c["dot_b"]}"/>
<circle cx="40" cy="16" r="3.2" fill="{c["dot_c"]}"/>
<text x="52" y="20" fill="{c["green"]}" font-family="{FONT}" font-size="12">now-building</text>
<text x="20" y="40" fill="{c["green"]}" font-family="{FONT}" font-size="16">$</text>
<text x="40" y="40" fill="{c["dim"]}" font-family="{FONT}" font-size="16">building</text>
{''.join(cycles)}
<text class="static" x="168" y="40" fill="{c["text"]}" font-family="{FONT}" font-size="15" font-weight="700">LUMO · MYX AI · DevAssist</text>
<rect class="anim blink" x="430" y="26" width="10" height="16" fill="{c["green"]}"/>
</svg>
'''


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
    w, h = 440, 320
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
        f'<path d="M32 64 V236" stroke="{c["rule"]}" stroke-width="2" stroke-linecap="round"/>',
    ]
    y0 = 72
    gap = 68
    for i, (index, label, detail) in enumerate(steps):
        y = y0 + i * gap
        parts.append(
            f'<g opacity="1">{fade(f"{0.15 + i * 0.18:.2f}s")}'
            f'<circle cx="32" cy="{y}" r="6" fill="{c["bg"]}" stroke="{c["green"]}" stroke-width="2"/>'
            f'<text x="52" y="{y - 8}" fill="{c["amber"]}" font-family="{FONT}" '
            f'font-size="12">{index}</text>'
            f'<text x="84" y="{y - 8}" fill="{c["text"]}" font-family="{FONT}" '
            f'font-size="16" font-weight="700">{esc(label)}</text>'
            f'<text x="52" y="{y + 16}" fill="{c["muted"]}" font-family="{FONT}" '
            f'font-size="13">{esc(detail)}</text>'
            "</g>"
        )
    parts.append(
        f'<g opacity="1">{fade("0.75s")}'
        f'<text x="32" y="292" fill="{c["amber"]}" font-family="{FONT}" font-size="13">'
        "open to Python &amp; GenAI internships</text></g>"
    )
    parts.append("</svg>")
    parts.append("")
    return "\n".join(parts)


def emblem(c: dict[str, str]) -> str:
    """Original agent mark. No photo."""
    w = 280
    cx = cy = 140
    spokes = []
    for i in range(8):
        spokes.append(
            f'<line x1="{cx}" y1="46" x2="{cx}" y2="58" stroke="{c["green"]}" stroke-width="1.4" '
            f'opacity="0.55" transform="rotate({i * 45} {cx} {cy})"/>'
        )
    nodes = []
    for i, radius in enumerate((78, 96, 112)):
        nodes.append(
            f'<g class="anim spin" style="transform-origin:{cx}px {cy}px;animation-duration:{14 + i * 4}s;'
            f'animation-direction:{"reverse" if i % 2 else "normal"}">'
            f'<circle cx="{cx}" cy="{cy - radius}" r="{3.2 - i * 0.4:.1f}" fill="{c["amber"] if i == 1 else c["green"]}"/>'
            f"</g>"
        )
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{w}" viewBox="0 0 {w} {w}" role="img" aria-labelledby="title desc">
<title id="title">MK agent emblem</title>
<desc id="desc">Animated monogram for Midhun Krishnan. No photograph.</desc>
{MOTION}
<circle cx="{cx}" cy="{cy}" r="118" fill="{c["core"]}" stroke="{c["frame"]}" stroke-width="1.5"/>
<g class="anim" opacity="0.45">{''.join(spokes)}</g>
<g class="anim spin" style="transform-origin:{cx}px {cy}px;animation-duration:18s">
  <circle cx="{cx}" cy="{cy}" r="104" fill="none" stroke="{c["green"]}" stroke-width="1.4" stroke-dasharray="8 12" stroke-linecap="round"/>
</g>
<g class="anim spinrev" style="transform-origin:{cx}px {cy}px;animation-duration:11s">
  <circle cx="{cx}" cy="{cy}" r="88" fill="none" stroke="{c["amber"]}" stroke-width="2.4" stroke-dasharray="42 510" stroke-linecap="round"/>
</g>
<circle cx="{cx}" cy="{cy}" r="62" fill="none" stroke="{c["deep"]}" stroke-width="1"/>
{''.join(nodes)}
<circle class="anim corepulse" cx="{cx}" cy="{cy}" r="8" fill="{c["green"]}"/>
<text x="{cx}" y="136" text-anchor="middle" fill="{c["green"]}" font-family="{FONT}" font-size="42" font-weight="700">MK</text>
<text x="{cx}" y="168" text-anchor="middle" fill="{c["amber"]}" font-family="{FONT}" font-size="11">AGENT</text>
</svg>
'''


def main() -> None:
    OUT.mkdir(exist_ok=True)
    files = {
        "banner-dark.svg": banner(DARK),
        "banner-light.svg": banner(LIGHT),
        "journey-dark.svg": journey(DARK),
        "journey-light.svg": journey(LIGHT),
        "stream-dark.svg": stream(DARK),
        "stream-light.svg": stream(LIGHT),
        "building-dark.svg": building(DARK),
        "building-light.svg": building(LIGHT),
        "emblem-dark.svg": emblem(DARK),
        "emblem-light.svg": emblem(LIGHT),
    }
    for name, svg in files.items():
        path = OUT / name
        path.write_text(svg, encoding="utf-8")
        print(f"{name:22} {path.stat().st_size:6} bytes")


if __name__ == "__main__":
    main()
