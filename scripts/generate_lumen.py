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
@media (prefers-reduced-motion: reduce) {
  .anim { animation: none !important; }
  .cycle { display: none !important; }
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
    w, h = 960, 320
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
<title id="title">Midhun Krishnan</title>
<desc id="desc">Midhun Krishnan, Python and Generative AI developer. Backend and AI apps. Thiruvananthapuram, Kerala.</desc>
<defs>
  <radialGradient id="g1" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{c["glow_a"]}" stop-opacity="0.95"/>
    <stop offset="55%" stop-color="{c["glow_b"]}" stop-opacity="0.28"/>
    <stop offset="100%" stop-color="{c["glow_b"]}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="g2" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{c["glow_c"]}" stop-opacity="0.8"/>
    <stop offset="60%" stop-color="{c["glow_b"]}" stop-opacity="0.2"/>
    <stop offset="100%" stop-color="{c["glow_b"]}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="g3" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{c["gold"]}" stop-opacity="0.7"/>
    <stop offset="70%" stop-color="{c["rose"]}" stop-opacity="0.12"/>
    <stop offset="100%" stop-color="{c["rose"]}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="wave" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{c["ice"]}"/>
    <stop offset="50%" stop-color="{c["violet"]}"/>
    <stop offset="100%" stop-color="{c["rose"]}"/>
  </linearGradient>
  <clipPath id="card"><rect width="{w}" height="{h}" rx="28"/></clipPath>
</defs>
{MOTION}
<g clip-path="url(#card)">
  <rect width="{w}" height="{h}" fill="{c["bg"]}"/>
  <circle class="anim drift" cx="180" cy="70" r="170" fill="url(#g1)"/>
  <circle class="anim drift2" cx="760" cy="40" r="200" fill="url(#g2)"/>
  <circle class="anim drift3" cx="520" cy="250" r="150" fill="url(#g3)"/>
  <path class="anim flow" d="M-20,268 C140,242 260,298 420,268 C580,238 700,300 980,262" fill="none" stroke="url(#wave)" stroke-width="3" stroke-dasharray="14 18" opacity="0.9"/>
  <path d="M-20,286 C160,262 300,308 460,286 C620,264 740,308 980,280" fill="none" stroke="{c["text"]}" stroke-width="1" opacity="0.25"/>
</g>
<text x="56" y="118" fill="{c["text"]}" font-family="{FONT}" font-size="54" font-weight="700">Midhun Krishnan</text>
<text x="56" y="158" fill="{c["violet"]}" font-family="{FONT}" font-size="22">Python &amp; Generative AI</text>
<text x="56" y="190" fill="{c["muted"]}" font-family="{FONT}" font-size="16">Backend and AI apps · Thiruvananthapuram</text>
<text x="56" y="222" fill="{c["gold"]}" font-family="{FONT}" font-size="15">Open to Python and GenAI internships</text>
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
    steps = [
        ("01", "IT support", "ICICI Prudential. A non-IT start."),
        ("02", "Self-taught Python", "Backends, APIs, and LLM clients."),
        ("03", "Generative AI", "BCA at Yenepoya University, 2028."),
    ]
    body = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="720" height="250" viewBox="0 0 720 250" role="img" aria-labelledby="title desc">',
        '<title id="title">Journey</title>',
        '<desc id="desc">From IT support at ICICI Prudential, to self-taught Python, to Generative AI. BCA at Yenepoya University, 2028. Open to internships.</desc>',
        MOTION,
        f'<rect width="720" height="250" rx="24" fill="{c["bg"]}"/>',
        f'<path d="M48,48 V200" stroke="{c["line"]}" stroke-width="2"/>',
    ]
    for i, (num, title, detail) in enumerate(steps):
        y = 56 + i * 62
        body.append(
            f'<circle class="anim pulse" style="animation-delay:{i * 0.4:.1f}s" cx="48" cy="{y}" r="7" fill="{c["bg"]}" stroke="{c["violet"]}" stroke-width="3"/>'
            f'<text x="76" y="{y - 8}" fill="{c["rose"]}" font-family="{FONT}" font-size="12">{num}</text>'
            f'<text x="108" y="{y - 8}" fill="{c["text"]}" font-family="{FONT}" font-size="18" font-weight="700">{esc(title)}</text>'
            f'<text x="76" y="{y + 16}" fill="{c["muted"]}" font-family="{FONT}" font-size="14">{esc(detail)}</text>'
        )
    body.append(
        f'<text x="48" y="230" fill="{c["gold"]}" font-family="{FONT}" font-size="14">Open to Python and GenAI internships</text>'
        "</svg>"
    )
    return "\n".join(body)


def rule(c: dict[str, str]) -> str:
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="720" height="18" viewBox="0 0 720 18" role="presentation">
{MOTION}
<line x1="0" y1="9" x2="720" y2="9" stroke="{c["line"]}" stroke-width="2"/>
<line class="anim flow" x1="0" y1="9" x2="720" y2="9" stroke="{c["violet"]}" stroke-width="2" stroke-dasharray="48 672" stroke-linecap="round"/>
<circle class="anim packet" cx="0" cy="9" r="3.5" fill="{c["gold"]}"/>
</svg>
'''


def now(c: dict[str, str]) -> str:
    names = ["CodeDoctor AI", "DevAssist", "MYX AI"]
    lines = []
    for i, name in enumerate(names):
        lines.append(
            f'<text class="cycle" style="--d:-{i * 2.5:.1f}s" x="196" y="46" fill="{c["text"]}" '
            f'font-family="{FONT}" font-size="22" font-weight="700" opacity="0">{esc(name)}</text>'
        )
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="640" height="78" viewBox="0 0 640 78" role="img" aria-labelledby="title desc">
<title id="title">Now building</title>
<desc id="desc">Cycles CodeDoctor AI, DevAssist, and MYX AI.</desc>
{MOTION}
<rect width="640" height="78" rx="20" fill="{c["bg"]}"/>
<rect x="1" y="1" width="638" height="76" rx="19" fill="none" stroke="{c["line"]}" stroke-width="1.5"/>
<text x="28" y="46" fill="{c["violet"]}" font-family="{FONT}" font-size="16">Now</text>
<text x="84" y="46" fill="{c["muted"]}" font-family="{FONT}" font-size="16">building</text>
{''.join(lines)}
<text class="static" x="196" y="46" fill="{c["text"]}" font-family="{FONT}" font-size="16" font-weight="700">CodeDoctor AI · DevAssist · MYX AI</text>
</svg>
'''


PROJECTS = [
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
        "rule-dark.svg": rule(DARK),
        "rule-light.svg": rule(LIGHT),
        "now-dark.svg": now(DARK),
        "now-light.svg": now(LIGHT),
    }
    for slug, title, a, b, d, tags in PROJECTS:
        files[f"card-{slug}-dark.svg"] = card(DARK, title, a, b, d, tags)
        files[f"card-{slug}-light.svg"] = card(LIGHT, title, a, b, d, tags)
    for name, svg in files.items():
        path = OUT / name
        path.write_text(svg, encoding="utf-8")
        print(f"{name:24} {path.stat().st_size:6}")


if __name__ == "__main__":
    main()
