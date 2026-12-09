#!/usr/bin/env python3
"""Lumen Field art for the profile README.

Indigo, rose, and gold. No photograph and no monogram.
Regenerate with:

    python3 scripts/generate_lumen.py
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
FONT = "Segoe UI, Helvetica, Arial, sans-serif"

DARK = {
    "bg": "#12101c",
    "panel": "#1b1730",
    "violet": "#a78bfa",
    "rose": "#fb7185",
    "gold": "#fbbf24",
    "ice": "#7dd3fc",
    "text": "#f5f3ff",
    "muted": "#b7b0c9",
    "line": "#3a3454",
    "glow_a": "#fb7185",
    "glow_b": "#8b5cf6",
    "glow_c": "#38bdf8",
}

LIGHT = {
    "bg": "#f7f4ff",
    "panel": "#ffffff",
    "violet": "#6d28d9",
    "rose": "#be123c",
    "gold": "#b45309",
    "ice": "#0369a1",
    "text": "#1e1b2e",
    "muted": "#5b5670",
    "line": "#ddd6fe",
    "glow_a": "#fb7185",
    "glow_b": "#a78bfa",
    "glow_c": "#7dd3fc",
}

MOTION = """<style>
.drift { animation: drift 9s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
.drift2 { animation: drift2 12s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
.drift3 { animation: drift3 10s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
.flow { animation: flow 7s linear infinite; }
.pulse { animation: pulse 3.2s ease-in-out infinite; }
.packet { animation: packet 3.4s linear infinite; }
.cycle { animation: cycle 7.5s linear infinite; animation-delay: var(--d, 0s); }
@keyframes drift { 0%,100% { transform: translate(0,0); } 50% { transform: translate(36px,16px); } }
@keyframes drift2 { 0%,100% { transform: translate(0,0); } 50% { transform: translate(-28px,20px); } }
@keyframes drift3 { 0%,100% { transform: translate(0,0); } 50% { transform: translate(18px,-14px); } }
@keyframes flow { to { stroke-dashoffset: -720; } }
@keyframes pulse { 0%,100% { opacity: 0.35; } 50% { opacity: 1; } }
@keyframes packet { to { transform: translateX(640px); } }
@keyframes cycle { 0% { opacity: 0; } 6% { opacity: 1; } 30% { opacity: 1; } 36%,100% { opacity: 0; } }
.static { display: none; }
.spin { transform-box: view-box; transform-origin: 812px 168px; animation: spin 18s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
@media (prefers-reduced-motion: reduce) {
  .anim, .spin { animation: none !important; }
  .cycle, .particle { display: none !important; }
  .static { display: inline !important; }
}
</style>"""


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def hero(c: dict[str, str]) -> str:
    """Constellation around the name, with particles drifting into an LLM core."""
    w, h = 960, 380
    nodes = [
        (72, 58), (168, 34), (270, 72), (372, 40), (478, 78), (584, 46), (688, 84),
        (96, 132), (214, 118), (360, 136), (508, 122), (690, 128),
        (64, 292), (176, 332), (308, 300), (448, 340), (590, 308), (724, 286),
        (760, 64), (868, 96),
    ]
    edges = [
        (0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6),
        (7, 8), (8, 9), (9, 10), (10, 11),
        (12, 13), (13, 14), (14, 15), (15, 16), (16, 17),
        (0, 7), (2, 8), (4, 10), (6, 11), (6, 18), (18, 19),
        (11, 19), (17, 19), (5, 10),
    ]
    core = (812, 168)
    strokes = [c["violet"], c["rose"], c["ice"], c["gold"]]
    lines = []
    for index, (a, b) in enumerate(edges):
        x1, y1 = nodes[a]
        x2, y2 = nodes[b]
        stroke = strokes[index % len(strokes)]
        lines.append(
            f'<line class="anim flow" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{stroke}" stroke-width="1.4" stroke-dasharray="4 7" opacity="0.75"/>'
        )
    for index, (x, y) in enumerate(nodes):
        fill = strokes[index % len(strokes)]
        radius = 3.4 if index % 3 else 4.6
        lines.append(
            f'<circle class="anim pulse" style="animation-delay:{index * 0.12:.2f}s" '
            f'cx="{x}" cy="{y}" r="{radius}" fill="{fill}"/>'
        )
    # A few long feeds into the core, drawn over the field.
    feeds = [
        ("M72,58 C260,20 560,40 812,168", "5.6s", c["gold"]),
        ("M64,292 C280,360 620,300 812,168", "6.4s", c["ice"]),
        ("M478,78 C640,90 740,70 812,168", "4.4s", c["rose"]),
    ]
    particles = []
    for path, dur, fill in feeds:
        particles.append(
            f'<g class="particle"><circle r="4" fill="{fill}">'
            f'<animateMotion dur="{dur}" repeatCount="indefinite" path="{path}"/>'
            f'</circle></g>'
        )
    roles = [
        ("Python & Generative AI", "0s"),
        ("backend and AI apps", "-2.8s"),
        ("AI Systems Engineer at Reach Us Business Hub", "-5.6s"),
    ]
    role_lines = "".join(
        f'<text class="cycle" style="--d:{delay}" x="56" y="250" fill="{c["violet"]}" '
        f'font-family="{FONT}" font-size="22" font-weight="600" opacity="0">{esc(label)}</text>'
        for label, delay in roles
    )
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
<title id="title">Midhun Krishnan</title>
<desc id="desc">Midhun Krishnan. Python and Generative AI developer. Backend and AI apps. AI Systems Engineer at Reach Us Business Hub. Particles drift through a constellation into a language-model core.</desc>
<defs>
  <radialGradient id="coreglow" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{c["violet"]}" stop-opacity="0.9"/>
    <stop offset="45%" stop-color="{c["glow_b"]}" stop-opacity="0.28"/>
    <stop offset="100%" stop-color="{c["glow_b"]}" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="card"><rect width="{w}" height="{h}" rx="28"/></clipPath>
</defs>
{MOTION}
<g clip-path="url(#card)">
  <rect width="{w}" height="{h}" fill="{c["bg"]}"/>
  {''.join(lines)}
  <circle class="anim pulse" cx="{core[0]}" cy="{core[1]}" r="86" fill="url(#coreglow)"/>
  <circle cx="{core[0]}" cy="{core[1]}" r="54" fill="none" stroke="{c["line"]}" stroke-width="1.5"/>
  <circle cx="{core[0]}" cy="{core[1]}" r="36" fill="{c["panel"]}" stroke="{c["violet"]}" stroke-width="2"/>
  <circle cx="{core[0]}" cy="{core[1]}" r="12" fill="{c["violet"]}"/>
  <g class="spin">
    <circle cx="{core[0]}" cy="78" r="5" fill="{c["gold"]}"/>
    <circle cx="902" cy="{core[1]}" r="4" fill="{c["ice"]}"/>
    <circle cx="{core[0]}" cy="258" r="4" fill="{c["rose"]}"/>
    <circle cx="722" cy="{core[1]}" r="3.5" fill="{c["text"]}"/>
  </g>
  {''.join(particles)}
</g>
<text x="56" y="196" fill="{c["text"]}" font-family="{FONT}" font-size="52" font-weight="700">Midhun Krishnan</text>
{role_lines}
<text class="static" x="56" y="250" fill="{c["violet"]}" font-family="{FONT}" font-size="22" font-weight="600">AI Systems Engineer at Reach Us Business Hub</text>
</svg>
'''


def pipeline(c: dict[str, str]) -> str:
    labels = [
        ("Data", "sources"),
        ("Qdrant", "embeddings"),
        ("RAG", "retrieve"),
        ("LLM", "reason"),
        ("App", "ship"),
    ]
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="880" height="230" viewBox="0 0 880 230" role="img" aria-labelledby="title desc">',
        '<title id="title">How the apps are built</title>',
        '<desc id="desc">Data, embeddings in Qdrant, retrieval, a language model, then the app. The path Midhun uses in his AI projects.</desc>',
        MOTION,
        f'<rect width="880" height="230" rx="24" fill="{c["bg"]}"/>',
    ]
    colors = [c["ice"], c["violet"], c["rose"], c["gold"], c["violet"]]
    for i, ((title, sub), fill) in enumerate(zip(labels, colors)):
        x = 48 + i * 168
        parts.append(
            f'<g class="anim pulse" style="animation-delay:{i * 0.35:.2f}s">'
            f'<polygon points="{x+40},28 {x+108},58 {x+40},88 {x-28},58" fill="{c["panel"]}" stroke="{fill}" stroke-width="2"/>'
            f'<polygon points="{x-28},58 {x+40},88 {x+40},124 {x-28},94" fill="{c["panel"]}" stroke="{fill}" stroke-width="2"/>'
            f'<polygon points="{x+108},58 {x+40},88 {x+40},124 {x+108},94" fill="{c["panel"]}" stroke="{fill}" stroke-width="2"/>'
            f'<text x="{x+40}" y="156" text-anchor="middle" fill="{c["text"]}" font-family="{FONT}" font-size="16" font-weight="700">{esc(title)}</text>'
            f'<text x="{x+40}" y="178" text-anchor="middle" fill="{c["muted"]}" font-family="{FONT}" font-size="13">{esc(sub)}</text>'
            f'</g>'
        )
        if i < len(labels) - 1:
            x2 = x + 128
            parts.append(
                f'<line x1="{x2}" y1="78" x2="{x2 + 36}" y2="78" stroke="{c["line"]}" stroke-width="2"/>'
            )
    parts.append(
        f'<circle class="anim packet" cx="70" cy="78" r="4" fill="{c["gold"]}"/>'
        "</svg>"
    )
    return "\n".join(parts)


def journey(c: dict[str, str]) -> str:
    """Chronological path. The last step is the current role and stays highlighted.

    BCA is parallel study, so it sits under the timeline instead of as a step.
    """
    steps = [
        ("01", "IT support", "ICICI Prudential Life Insurance. Nov 2024–Nov 2026. A non-IT start.", False),
        ("02", "Self-taught Python", "Backends, APIs, and LLM clients.", False),
        ("03", "BlackBox Learning", "Generative AI program. LLMs, RAG pipelines, vector search, production-style APIs.", False),
        ("04", "PRCEPTION", "SEO / web development intern, Tealcore Ventures, Aug 2026–Dec 2026.", False),
        ("05", "AI Systems Engineer", "Reach Us Business Hub. Started December 2026.", True),
    ]
    width, height = 720, 430
    y0, gap = 46, 64
    last_y = y0 + (len(steps) - 1) * gap
    body = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Journey</title>',
        '<desc id="desc">IT support at ICICI Prudential Life Insurance, November 2024 to November 2026, a non-IT start. Self-taught Python. Generative AI Developer Program at BlackBox Learning: LLMs, RAG pipelines, vector search, and production-style APIs. SEO and web development intern at PRCEPTION (Tealcore Ventures), August 2026 to December 2026. Now AI Systems Engineer at Reach Us Business Hub, since December 2026. BCA, Yenepoya University, expected 2028.</desc>',
        MOTION,
        f'<rect width="{width}" height="{height}" rx="24" fill="{c["bg"]}"/>',
        f'<path d="M48,{y0 - 8} V{last_y}" stroke="{c["line"]}" stroke-width="2"/>',
        f'<path d="M48,{y0 + (len(steps) - 2) * gap} V{last_y}" stroke="{c["gold"]}" stroke-width="2"/>',
    ]
    for i, (num, title, detail, current) in enumerate(steps):
        y = y0 + i * gap
        if current:
            body.append(
                f'<circle class="anim pulse" style="animation-delay:{i * 0.35:.2f}s" cx="48" cy="{y}" r="13" fill="none" stroke="{c["gold"]}" stroke-width="1.5"/>'
                f'<circle cx="48" cy="{y}" r="7" fill="{c["gold"]}"/>'
                f'<text x="76" y="{y - 6}" fill="{c["gold"]}" font-family="{FONT}" font-size="12" font-weight="700">{num}</text>'
                f'<text x="108" y="{y - 6}" fill="{c["text"]}" font-family="{FONT}" font-size="18" font-weight="700">{esc(title)}</text>'
                f'<rect x="330" y="{y - 22}" width="46" height="18" rx="9" fill="{c["gold"]}"/>'
                f'<text x="353" y="{y - 9}" text-anchor="middle" fill="{c["bg"]}" font-family="{FONT}" font-size="11" font-weight="700">Now</text>'
            )
        else:
            body.append(
                f'<circle class="anim pulse" style="animation-delay:{i * 0.35:.2f}s" cx="48" cy="{y}" r="7" fill="{c["bg"]}" stroke="{c["violet"]}" stroke-width="3"/>'
                f'<text x="76" y="{y - 6}" fill="{c["rose"]}" font-family="{FONT}" font-size="12">{num}</text>'
                f'<text x="108" y="{y - 6}" fill="{c["text"]}" font-family="{FONT}" font-size="18" font-weight="700">{esc(title)}</text>'
            )
        body.append(
            f'<text x="76" y="{y + 16}" fill="{c["muted"]}" font-family="{FONT}" font-size="14">{esc(detail)}</text>'
        )
    footer_y = last_y + 58
    body.append(
        f'<line x1="76" y1="{footer_y - 24}" x2="680" y2="{footer_y - 24}" stroke="{c["line"]}" stroke-width="1"/>'
        f'<text x="76" y="{footer_y}" fill="{c["muted"]}" font-family="{FONT}" font-size="14">BCA, Yenepoya University · expected 2028</text>'
    )
    body.append("</svg>")
    return "\n".join(body)


def header(c: dict[str, str], title: str) -> str:
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="880" height="52" viewBox="0 0 880 52" role="img" aria-labelledby="title">
<title id="title">{esc(title)}</title>
{MOTION}
<text x="2" y="26" fill="{c["text"]}" font-family="{FONT}" font-size="22" font-weight="700">{esc(title)}</text>
<line x1="2" y1="40" x2="878" y2="40" stroke="{c["line"]}" stroke-width="2"/>
<line class="anim flow" x1="2" y1="40" x2="878" y2="40" stroke="{c["violet"]}" stroke-width="2.5" stroke-dasharray="72 806" stroke-linecap="round"/>
<circle class="anim pulse" cx="8" cy="40" r="4" fill="{c["gold"]}"/>
</svg>
'''


PROJECTS = [
    (
        "windowagent",
        "MYX Windows Agent",
        "Standalone Windows agent for MYX AI.",
        "Read-only local security audits",
        "for Windows 10 and Windows 11.",
        "Python",
    ),
    (
        "myx",
        "MYX AI",
        "Windows security-assessment console.",
        "Authorized checks, a read-only Python agent,",
        "and a Gemini/Groq analyst copilot.",
        "React · TypeScript · Vite · Express · Python",
    ),
    (
        "lumo",
        "LUMO",
        "Privacy-first AI search in the lumo-search org.",
        "FastAPI, Qdrant, and PostgreSQL,",
        "with Gemini, Grok, and Ollama for RAG.",
        "FastAPI · Qdrant · PostgreSQL · RAG",
    ),
    (
        "codedoctor",
        "CodeDoctor AI",
        "In-browser Python workspace.",
        "Monaco, a local Python runner, and Groq or Gemini",
        "in full-fix or Logic Suggestion mode.",
        "React · TypeScript · Python · Groq · Gemini",
    ),
    (
        "devassist",
        "DevAssist",
        "Command-line LLM client.",
        "Multi-turn chat, streaming, strict JSON,",
        "and a validated tool-calling loop.",
        "Python · Pydantic · OpenAI",
    ),
    (
        "portfolio3d",
        "3D portfolio",
        "Long-scrolling 3D portfolio of separate chapters.",
        "Next.js and React Three Fiber.",
        "A production domain is not set in that repo yet.",
        "Next.js · React Three Fiber · TypeScript",
    ),
    (
        "apiclient",
        "API client",
        "Python HTTP client.",
        "Session reuse, retries on 429 and 5xx,",
        "exponential backoff, and page-by-page pagination.",
        "Python · requests",
    ),
]


def card(c: dict[str, str], title: str, line1: str, line2: str, line3: str, tags: str) -> str:
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="440" height="156" viewBox="0 0 440 156" role="img">
<title>{esc(title)}</title>
<desc>{esc(line1)} {esc(line2)} {esc(line3)}</desc>
<rect width="440" height="156" rx="20" fill="{c["bg"]}"/>
<rect x="1" y="1" width="438" height="154" rx="19" fill="none" stroke="{c["line"]}" stroke-width="1.5"/>
<rect x="0" y="0" width="8" height="156" rx="4" fill="{c["violet"]}"/>
<text x="28" y="40" fill="{c["text"]}" font-family="{FONT}" font-size="22" font-weight="700">{esc(title)}</text>
<text x="28" y="70" fill="{c["muted"]}" font-family="{FONT}" font-size="14">{esc(line1)}</text>
<text x="28" y="90" fill="{c["muted"]}" font-family="{FONT}" font-size="14">{esc(line2)}</text>
<text x="28" y="110" fill="{c["muted"]}" font-family="{FONT}" font-size="14">{esc(line3)}</text>
<text x="28" y="136" fill="{c["rose"]}" font-family="{FONT}" font-size="12">{esc(tags)}</text>
</svg>
'''


def main() -> None:
    OUT.mkdir(exist_ok=True)
    files = {
        "hero-dark.svg": hero(DARK),
        "hero-light.svg": hero(LIGHT),
        "pipeline-dark.svg": pipeline(DARK),
        "pipeline-light.svg": pipeline(LIGHT),
        "journey-dark.svg": journey(DARK),
        "journey-light.svg": journey(LIGHT),
    }
    for slug, title in (
        ("work", "What I build"),
        ("pipeline", "Pipeline"),
        ("stack", "Stack"),
        ("journey", "Journey"),
        ("contact", "Contact"),
    ):
        files[f"head-{slug}-dark.svg"] = header(DARK, title)
        files[f"head-{slug}-light.svg"] = header(LIGHT, title)
    for slug, title, a, b, d, tags in PROJECTS:
        files[f"card-{slug}-dark.svg"] = card(DARK, title, a, b, d, tags)
        files[f"card-{slug}-light.svg"] = card(LIGHT, title, a, b, d, tags)
    for name, svg in files.items():
        path = OUT / name
        path.write_text(svg, encoding="utf-8")
        print(f"{name:24} {path.stat().st_size:6}")


if __name__ == "__main__":
    main()
