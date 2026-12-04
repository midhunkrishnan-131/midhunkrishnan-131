#!/usr/bin/env python3
"""Build the Lumen Field metrics dashboard from public GitHub data.

Reads the account midhunkrishnan-131 through the REST and GraphQL APIs and
writes assets/metrics-dark.svg and assets/metrics-light.svg. Numbers come
from the API response only. Fields the token cannot read are left out.

    GITHUB_TOKEN=... python3 scripts/build_metrics.py
    python3 scripts/build_metrics.py --self-test

Uses the stdlib. The workflow passes the built-in GITHUB_TOKEN. Locally the
script falls back to `gh auth token` when GITHUB_TOKEN is unset.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo

USER = "midhunkrishnan-131"
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
API = "https://api.github.com"
FONT = "Segoe UI, Helvetica, Arial, sans-serif"
IST = ZoneInfo("Asia/Kolkata")

QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    createdAt
    followers { totalCount }
    packages { totalCount }
    repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER) {
      totalCount
      nodes {
        name
        isFork
        stargazerCount
        forkCount
        diskUsage
        watchers { totalCount }
        licenseInfo { spdxId }
        releases { totalCount }
        languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { contributionCount date }
        }
      }
    }
    repositoriesContributedTo(
      first: 1
      privacy: PUBLIC
      contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, REPOSITORY]
    ) {
      totalCount
    }
  }
}
"""


@dataclass
class Metrics:
    login: str
    name: str
    created_at: datetime
    followers: int
    public_repos: int
    stars: int
    forks: int
    watchers: int
    disk_kb: int
    releases: int
    packages: int
    license_name: str
    license_note: str
    contributed_to: int
    total_contributions: int
    weeks: list[list[int]]
    calendar_since: str
    current_streak: int
    longest_streak: int
    best_day: int
    hours: list[int] | None
    weekdays: list[int] | None
    push_events: int
    languages: list[tuple[str, int]] = field(default_factory=list)
    language_bytes: int = 0
    updated: str = ""


DARK = {
    "bg": "#12101c",
    "panel": "#1b1730",
    "panel2": "#221c38",
    "violet": "#a78bfa",
    "rose": "#fb7185",
    "gold": "#fbbf24",
    "ice": "#7dd3fc",
    "text": "#f5f3ff",
    "muted": "#b7b0c9",
    "dim": "#8a849c",
    "line": "#3a3454",
    "zero": "#3a3454",
    "levels": ["#3b2a6e", "#6d28d9", "#a78bfa", "#e9d5ff"],
    "side": ["#2a1d52", "#4c1d95", "#7c3aed", "#c4b5fd"],
    "side2": ["#1c1438", "#3b0764", "#5b21b6", "#8b5cf6"],
    "langs": ["#a78bfa", "#fb7185", "#fbbf24", "#7dd3fc", "#f0abfc", "#86efac"],
}

LIGHT = {
    "bg": "#f7f4ff",
    "panel": "#ffffff",
    "panel2": "#f3efff",
    "violet": "#6d28d9",
    "rose": "#be123c",
    "gold": "#b45309",
    "ice": "#0369a1",
    "text": "#1e1b2e",
    "muted": "#5b5670",
    "dim": "#8a849c",
    "line": "#ddd6fe",
    "zero": "#ece7fb",
    "levels": ["#ddd6fe", "#c4b5fd", "#7c3aed", "#5b21b6"],
    "side": ["#c4b5fd", "#a78bfa", "#6d28d9", "#4c1d95"],
    "side2": ["#ddd6fe", "#8b5cf6", "#5b21b6", "#3b0764"],
    "langs": ["#6d28d9", "#be123c", "#b45309", "#0369a1", "#a21caf", "#047857"],
}


def token() -> str:
    for key in ("GITHUB_TOKEN", "GH_TOKEN"):
        value = os.environ.get(key, "").strip()
        if value:
            return value
    result = subprocess.run(
        ["gh", "auth", "token"],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode == 0 and result.stdout.strip():
        return result.stdout.strip()
    sys.exit("GITHUB_TOKEN is not set and `gh auth token` failed.")


def request(method: str, url: str, tok: str, body: dict | None = None) -> tuple[int, dict | list]:
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {tok}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "lumen-metrics",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            raw = response.read().decode()
            return response.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as error:
        detail = error.read().decode(errors="replace")
        raise SystemExit(f"{method} {url} failed: HTTP {error.code} {detail[:500]}") from error


def age_label(created: datetime, now: datetime) -> str:
    days = (now.date() - created.astimezone(now.tzinfo).date()).days
    months = (now.year - created.year) * 12 + (now.month - created.month)
    if now.day < created.day:
        months -= 1
    months = max(months, 0)
    if months >= 24:
        years, rem = divmod(months, 12)
        if rem == 0:
            return f"{years} years"
        return f"{years}y {rem}mo"
    if months == 12:
        return "1 year"
    if months > 12:
        years, rem = divmod(months, 12)
        if rem == 0:
            return f"{years} years"
        return f"{years}y {rem}mo"
    if months == 1:
        return "1 month"
    if months > 1:
        return f"{months} months"
    if days == 1:
        return "1 day"
    return f"{max(days, 0)} days"


def disk_label(kb: int) -> str:
    if kb < 1024:
        return f"{kb} KB"
    mb = kb / 1024
    if mb < 10:
        return f"{mb:.1f} MB"
    return f"{round(mb)} MB"


def streaks(counts: list[int]) -> tuple[int, int]:
    """Current streak, allowing today to still be empty, and the longest run."""
    longest = run = 0
    for count in counts:
        if count > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    current = 0
    tail = counts[:-1] if counts and counts[-1] == 0 else counts
    for count in reversed(tail):
        if count <= 0:
            break
        current += 1
    return current, longest


def level_for(count: int, peak: int) -> int:
    if count <= 0 or peak <= 0:
        return 0
    return min(4, 1 + (4 * (count - 1) // peak))


def fetch(tok: str) -> Metrics:
    status, payload = request("POST", f"{API}/graphql", tok, {"query": QUERY, "variables": {"login": USER}})
    if status != 200 or not isinstance(payload, dict):
        raise SystemExit(f"GraphQL HTTP {status}")
    if payload.get("errors"):
        raise SystemExit("GraphQL errors: " + json.dumps(payload["errors"])[:800])
    user = payload["data"]["user"]
    if user is None:
        raise SystemExit(f"GitHub user {USER} was not found.")

    created = datetime.fromisoformat(user["createdAt"].replace("Z", "+00:00"))
    repos = user["repositories"]["nodes"]
    stars = forks = watchers = disk = releases = 0
    licenses: Counter[str] = Counter()
    languages: Counter[str] = Counter()
    for repo in repos:
        stars += int(repo["stargazerCount"] or 0)
        forks += int(repo["forkCount"] or 0)
        watchers += int((repo.get("watchers") or {}).get("totalCount") or 0)
        disk += int(repo["diskUsage"] or 0)
        releases += int((repo.get("releases") or {}).get("totalCount") or 0)
        spdx = (repo.get("licenseInfo") or {}).get("spdxId") or ""
        licenses[spdx or "None"] += 1
        if repo["isFork"]:
            continue
        for edge in (repo.get("languages") or {}).get("edges") or []:
            name = (edge.get("node") or {}).get("name")
            size = int(edge.get("size") or 0)
            if name and size > 0:
                languages[name] += size

    if licenses:
        license_name, license_count = licenses.most_common(1)[0]
        if license_name in {"", "None", "NOASSERTION"}:
            license_name = "No license"
        license_note = f"{license_count} of {sum(licenses.values())} repos"
    else:
        license_name, license_note = "No license", "no public repos"

    created_day = created.astimezone(timezone.utc).date()
    weeks: list[list[int]] = []
    for week in user["contributionsCollection"]["contributionCalendar"]["weeks"]:
        days = week["contributionDays"]
        last = datetime.fromisoformat(days[-1]["date"]).date()
        if last < created_day:
            continue
        weeks.append([int(day["contributionCount"]) for day in days])
    flat = [
        int(day["contributionCount"])
        for week in user["contributionsCollection"]["contributionCalendar"]["weeks"]
        for day in week["contributionDays"]
    ]
    current, longest = streaks(flat)
    now = datetime.now(IST)

    hours, weekdays, pushes = fetch_pushes(tok)
    return Metrics(
        login=USER,
        name=(user.get("name") or "").strip(),
        created_at=created,
        followers=int(user["followers"]["totalCount"]),
        public_repos=int(user["repositories"]["totalCount"]),
        stars=stars,
        forks=forks,
        watchers=watchers,
        disk_kb=disk,
        releases=releases,
        packages=int((user.get("packages") or {}).get("totalCount") or 0),
        license_name=license_name,
        license_note=license_note,
        contributed_to=int(user["repositoriesContributedTo"]["totalCount"]),
        total_contributions=int(
            user["contributionsCollection"]["contributionCalendar"]["totalContributions"]
        ),
        weeks=weeks,
        calendar_since=created.astimezone(IST).strftime("%-d %b %Y"),
        current_streak=current,
        longest_streak=longest,
        best_day=max(flat) if flat else 0,
        hours=hours,
        weekdays=weekdays,
        push_events=pushes,
        languages=languages.most_common(5),
        language_bytes=sum(languages.values()),
        updated=now.strftime("%-d %b %Y"),
    )


def fetch_pushes(tok: str) -> tuple[list[int] | None, list[int] | None, int]:
    """Hour and weekday counts from the public events feed. None if it cannot be read."""
    hours = [0] * 24
    weekdays = [0] * 7
    seen = 0
    try:
        for page in (1, 2, 3):
            _, payload = request(
                "GET",
                f"{API}/users/{USER}/events/public?per_page=100&page={page}",
                tok,
            )
            if not isinstance(payload, list) or not payload:
                break
            for event in payload:
                if event.get("type") != "PushEvent":
                    continue
                stamp = event.get("created_at") or ""
                try:
                    when = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
                except ValueError:
                    continue
                commits = (event.get("payload") or {}).get("commits") or []
                weight = len(commits) if commits else 1
                hours[when.hour] += weight
                weekdays[when.weekday()] += weight
                seen += 1
    except SystemExit:
        return None, None, 0
    if seen == 0:
        return None, None, 0
    return hours, weekdays, seen


def esc(value: object) -> str:
    return escape(str(value), quote=True)


def svg(theme: dict[str, object], data: Metrics) -> str:
    joined = data.created_at.astimezone(IST).strftime("%-d %b %Y")
    on_github = age_label(data.created_at, datetime.now(IST))
    title_name = data.name or data.login
    parts: list[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<!-- generated by scripts/build_metrics.py; do not edit by hand -->",
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 640" width="900" height="640" role="img">',
        f"<title>{esc(title_name)} GitHub metrics</title>",
        (
            "<desc>Public GitHub metrics for "
            f"{esc(data.login)}. Contributions, streaks, languages by bytes, "
            "and recent public push times. Lines added and removed are omitted "
            "because the stats API did not return them.</desc>"
        ),
        "<style>",
        f"text {{ font-family: {FONT}; }}",
        ".chip { animation: fade .7s ease both; }",
        ".bar { transform-box: fill-box; transform-origin: center bottom; animation: grow .9s cubic-bezier(.2,.7,.2,1) both; }",
        ".lang { transform-box: fill-box; transform-origin: left center; animation: growx 1s ease both; }",
        ".wk { animation: rise .8s ease both; }",
        ".glow { animation: pulse 3.8s ease-in-out infinite; }",
        ".sweep { stroke-dasharray: 120 780; animation: sweep 7s linear infinite; }",
        "@keyframes fade { from { opacity: 0; transform: translateY(6px);} to { opacity: 1; transform: none;} }",
        "@keyframes grow { from { transform: scaleY(.05);} to { transform: scaleY(1);} }",
        "@keyframes growx { from { transform: scaleX(0);} to { transform: scaleX(1);} }",
        "@keyframes rise { from { opacity: 0; transform: translateY(7px);} to { opacity: 1; transform: none;} }",
        "@keyframes pulse { 50% { opacity: .45;} }",
        "@keyframes sweep { to { stroke-dashoffset: -900;} }",
        "@media (prefers-reduced-motion: reduce) {",
        "  .chip,.bar,.lang,.wk,.glow,.sweep {",
        "    animation: none !important; opacity: 1 !important; transform: none !important;",
        "  }",
        "}",
        "</style>",
        f'<rect width="900" height="640" rx="22" fill="{theme["bg"]}"/>',
        f'<rect x="14" y="14" width="872" height="612" rx="18" fill="{theme["panel"]}" stroke="{theme["line"]}"/>',
        f'<line class="sweep" x1="36" y1="48" x2="864" y2="48" stroke="{theme["violet"]}" stroke-width="1.5" stroke-linecap="round" opacity="0.85"/>',
        text(36, 38, "LUMEN FIELD", 11, theme["violet"], 600, 1.6),
        text(760, 38, data.updated + " IST", 11, theme["dim"], 500, 0, "end"),
    ]

    chips = [
        (str(data.public_repos), "Public repos"),
        (str(data.stars), "Stars"),
        (str(data.followers), "Followers"),
        (str(data.total_contributions), "Contributions"),
        (str(data.current_streak), "Day streak"),
        (str(data.contributed_to), "Contributed to"),
    ]
    chip_w = 136
    for index, (value, label) in enumerate(chips):
        x = 32 + index * (chip_w + 8)
        delay = f"{0.05 * index:.2f}s"
        parts.append(
            f'<g class="chip" style="animation-delay:{delay}">'
            f'<rect x="{x}" y="64" width="{chip_w}" height="62" rx="12" fill="{theme["panel2"]}" stroke="{theme["line"]}"/>'
            f"{text(x + 14, 92, value, 22, theme['text'], 650)}"
            f"{text(x + 14, 112, label, 11, theme['muted'], 500)}"
            "</g>"
        )

    parts.append(column_facts(theme, data, joined, on_github))
    parts.append(column_activity(theme, data))
    parts.append(column_calendar(theme, data))
    parts.append(
        text(
            36,
            608,
            "Lines added and removed are left out. The stats API did not return them.",
            11,
            theme["dim"],
            500,
        )
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def text(
    x: float,
    y: float,
    value: object,
    size: int,
    fill: object,
    weight: int = 500,
    spacing: float = 0,
    anchor: str = "start",
) -> str:
    extra = f' letter-spacing="{spacing}"' if spacing else ""
    anchor_attr = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return (
        f'<text x="{x:.0f}" y="{y:.0f}" fill="{fill}" font-size="{size}" '
        f'font-weight="{weight}"{extra}{anchor_attr}>{esc(value)}</text>'
    )


def column_facts(theme: dict[str, object], data: Metrics, joined: str, on_github: str) -> str:
    rows = [
        ("Joined", joined),
        ("On GitHub", on_github),
        ("Forks", str(data.forks)),
        ("Watchers", str(data.watchers)),
        ("Disk", disk_label(data.disk_kb)),
        ("Releases", str(data.releases)),
        ("Packages", str(data.packages)),
        ("Top license", data.license_name),
        ("On repos", data.license_note),
        ("Best day", f"{data.best_day} contributions"),
    ]
    lines = [
        f'<rect x="32" y="142" width="268" height="442" rx="14" fill="{theme["bg"]}" stroke="{theme["line"]}"/>',
        text(48, 168, data.name or data.login, 16, theme["text"], 650),
        text(48, 186, data.login, 12, theme["muted"], 500),
    ]
    y = 216
    for label, value in rows:
        lines.append(text(48, y, label, 12, theme["dim"], 500))
        lines.append(text(284, y, value, 12, theme["text"], 600, 0, "end"))
        y += 32
    return "\n".join(lines)


def column_activity(theme: dict[str, object], data: Metrics) -> str:
    lines = [
        f'<rect x="312" y="142" width="280" height="442" rx="14" fill="{theme["bg"]}" stroke="{theme["line"]}"/>',
        text(328, 168, "Recent pushes", 14, theme["text"], 650),
    ]
    if data.hours is None or data.weekdays is None:
        lines.append(text(328, 196, "Public push times were not", 12, theme["muted"]))
        lines.append(text(328, 214, "available from the events API.", 12, theme["muted"]))
        lang_y = 250
    else:
        lines.append(
            text(
                328,
                186,
                f"{data.push_events} public push events · UTC",
                11,
                theme["dim"],
            )
        )
        lines.append(bars(theme, data.hours, 328, 200, 248, 70, max(data.hours), "hour"))
        lines.append(text(328, 286, "By hour", 11, theme["dim"]))
        lines.append(bars(theme, data.weekdays, 328, 304, 248, 58, max(data.weekdays), "day"))
        lines.append(day_labels(theme, 328, 384, 248))
        lang_y = 412
    lines.append(text(328, lang_y, "Languages by bytes", 14, theme["text"], 650))
    lines.append(text(328, lang_y + 18, "Owned public repos. Forks excluded.", 11, theme["dim"]))
    lines.append(language_rows(theme, data.languages, data.language_bytes, lang_y + 34))
    return "\n".join(lines)


def day_labels(theme: dict[str, object], x: float, y: float, width: float) -> str:
    labels = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    gap = 3
    bar_w = (width - gap * 6) / 7
    return "\n".join(
        text(x + index * (bar_w + gap) + bar_w / 2, y, label, 10, theme["dim"], 500, 0, "middle")
        for index, label in enumerate(labels)
    )


def bars(
    theme: dict[str, object],
    values: list[int],
    x: float,
    y: float,
    width: float,
    height: float,
    peak: int,
    kind: str,
) -> str:
    count = len(values)
    gap = 3 if kind == "day" else 2
    bar_w = (width - gap * (count - 1)) / count
    chunks = [f'<line x1="{x}" y1="{y + height}" x2="{x + width}" y2="{y + height}" stroke="{theme["line"]}"/>']
    accent = theme["violet"] if kind == "hour" else theme["rose"]
    for index, value in enumerate(values):
        bar_h = 2 if peak <= 0 or value <= 0 else max(4, height * value / peak)
        bx = x + index * (bar_w + gap)
        by = y + height - bar_h
        delay = f"{0.02 * index:.2f}s"
        chunks.append(
            f'<g class="bar" style="animation-delay:{delay}">'
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="1.5" fill="{accent}"/>'
            "</g>"
        )
    return "\n".join(chunks)


def language_rows(
    theme: dict[str, object],
    languages: list[tuple[str, int]],
    total: int,
    y: float,
) -> str:
    if not languages or total <= 0:
        return text(328, y + 16, "No language bytes on owned repos.", 12, theme["muted"])
    colors: list[str] = list(theme["langs"])  # type: ignore[arg-type]
    peak = max(size for _, size in languages)
    rows: list[str] = []
    for index, (name, size) in enumerate(languages):
        share = size / total
        width = max(6, 160 * size / peak)
        row_y = y + index * 26
        delay = f"{0.08 * index:.2f}s"
        rows.append(text(328, row_y, name, 11, theme["text"], 600))
        rows.append(text(576, row_y, f"{share * 100:.0f}%", 11, theme["muted"], 500, 0, "end"))
        rows.append(
            f'<g class="lang" style="animation-delay:{delay}">'
            f'<rect x="328" y="{row_y + 5}" width="{width:.1f}" height="5" rx="2.5" fill="{colors[index % len(colors)]}"/>'
            "</g>"
        )
    return "\n".join(rows)


def column_calendar(theme: dict[str, object], data: Metrics) -> str:
    lines = [
        f'<rect x="604" y="142" width="268" height="442" rx="14" fill="{theme["bg"]}" stroke="{theme["line"]}"/>',
        text(620, 168, "Contributions", 14, theme["text"], 650),
        text(620, 186, f"Since {data.calendar_since}", 11, theme["dim"]),
        f'<text class="glow" x="620" y="222" fill="{theme["gold"]}" font-size="28" font-weight="650">{esc(data.total_contributions)}</text>',
        text(620, 240, "in the last year", 12, theme["muted"]),
        calendar_blocks(theme, data.weeks),
        text(620, 468, "Less", 11, theme["dim"]),
        legend(theme, 658, 458),
        text(792, 468, "More", 11, theme["dim"], 500, 0, "end"),
        text(620, 500, f"Current streak  {data.current_streak} days", 12, theme["text"], 600),
        text(620, 522, f"Longest streak  {data.longest_streak} days", 12, theme["muted"]),
    ]
    return "\n".join(lines)


def legend(theme: dict[str, object], x: float, y: float) -> str:
    colors = [theme["zero"], *list(theme["levels"])]  # type: ignore[misc]
    return "".join(
        f'<rect x="{x + index * 14}" y="{y}" width="10" height="10" rx="2" fill="{color}"/>'
        for index, color in enumerate(colors)
    )


def calendar_blocks(theme: dict[str, object], weeks: list[list[int]]) -> str:
    count = max(len(weeks), 1)
    cell_w = min(8.0, 210 / (count + 5))
    cell_d = cell_w * 0.58
    span = (count - 1 + 6) * cell_w
    ox = 620 + (236 - span) / 2 + 6 * cell_w
    oy = 292
    peak = max((value for week in weeks for value in week), default=0)
    levels: list[str] = list(theme["levels"])  # type: ignore[arg-type]
    sides: list[str] = list(theme["side"])  # type: ignore[arg-type]
    sides2: list[str] = list(theme["side2"])  # type: ignore[arg-type]
    groups: list[str] = []
    for week_index, days in enumerate(weeks):
        polys: list[str] = []
        for day_index, value in enumerate(days):
            rank = level_for(value, peak)
            height = 1.6 if rank == 0 else 5 + rank * 3.2
            top = theme["zero"] if rank == 0 else levels[rank - 1]
            left = theme["line"] if rank == 0 else sides[rank - 1]
            right = theme["line"] if rank == 0 else sides2[rank - 1]
            polys.append(
                cube(
                    week_index,
                    day_index,
                    height,
                    cell_w,
                    cell_d,
                    ox,
                    oy,
                    str(top),
                    str(left),
                    str(right),
                )
            )
        delay = f"{min(0.04 * week_index, 1.2):.2f}s"
        groups.append(f'<g class="wk" style="animation-delay:{delay}">' + "".join(polys) + "</g>")
    return "\n".join(groups)


def cube(
    col: int,
    row: int,
    height: float,
    w: float,
    d: float,
    ox: float,
    oy: float,
    top: str,
    left: str,
    right: str,
) -> str:
    def point(c: float, r: float, z: float) -> str:
        x = ox + (c - r) * w
        y = oy + (c + r) * d - z
        return f"{x:.1f},{y:.1f}"

    ground = [
        point(col, row, height),
        point(col + 1, row, height),
        point(col + 1, row + 1, height),
        point(col, row + 1, height),
    ]
    south = [
        point(col, row + 1, height),
        point(col + 1, row + 1, height),
        point(col + 1, row + 1, 0),
        point(col, row + 1, 0),
    ]
    east = [
        point(col + 1, row, height),
        point(col + 1, row + 1, height),
        point(col + 1, row + 1, 0),
        point(col + 1, row, 0),
    ]
    return (
        f'<polygon points="{" ".join(south)}" fill="{left}"/>'
        f'<polygon points="{" ".join(east)}" fill="{right}"/>'
        f'<polygon points="{" ".join(ground)}" fill="{top}"/>'
    )


def render(data: Metrics) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    dark = OUT / "metrics-dark.svg"
    light = OUT / "metrics-light.svg"
    dark.write_text(svg(DARK, data), encoding="utf-8")
    light.write_text(svg(LIGHT, data), encoding="utf-8")
    print(
        json.dumps(
            {
                "dark": str(dark),
                "light": str(light),
                "dark_bytes": dark.stat().st_size,
                "light_bytes": light.stat().st_size,
                "repos": data.public_repos,
                "stars": data.stars,
                "followers": data.followers,
                "contributions": data.total_contributions,
                "streak": data.current_streak,
                "longest": data.longest_streak,
                "contributed_to": data.contributed_to,
                "languages": data.languages,
                "pushes": data.push_events,
                "license": data.license_name,
                "disk_kb": data.disk_kb,
            },
            indent=2,
        )
    )


def self_test() -> None:
    assert streaks([0, 1, 1, 1, 0, 2, 2]) == (2, 3)
    assert streaks([1, 1, 0, 0]) == (0, 2)
    assert streaks([0, 0, 0]) == (0, 0)
    assert streaks([4]) == (1, 1)
    assert level_for(0, 10) == 0
    assert level_for(1, 10) == 1
    assert level_for(10, 10) == 4
    created = datetime(2026, 7, 21, tzinfo=timezone.utc)
    now = datetime(2026, 12, 4, tzinfo=IST)
    assert age_label(created, now) == "4 months"
    assert disk_label(512) == "512 KB"
    assert disk_label(168 * 1024) == "168 MB"
    empty = Metrics(
        login="midhunkrishnan-131",
        name="Midhun Krishnan",
        created_at=created,
        followers=0,
        public_repos=1,
        stars=0,
        forks=0,
        watchers=0,
        disk_kb=10,
        releases=0,
        packages=0,
        license_name="None",
        license_note="1 of 1 repos",
        contributed_to=0,
        total_contributions=0,
        weeks=[[0] * 7],
        calendar_since="21 Jul 2026",
        current_streak=0,
        longest_streak=0,
        best_day=0,
        hours=None,
        weekdays=None,
        push_events=0,
        languages=[],
        updated="4 Dec 2026",
    )
    sample = svg(DARK, empty)
    assert "<script" not in sample
    assert "foreignObject" not in sample
    assert "prefers-reduced-motion" in sample
    print("self-test ok")


def main() -> None:
    if "--self-test" in sys.argv:
        self_test()
        return
    render(fetch(token()))


if __name__ == "__main__":
    main()
