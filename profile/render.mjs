import { createHash } from "node:crypto";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
import * as simpleIcons from "simple-icons";

const require = createRequire(import.meta.url);
const subsetFont = require("subset-font");

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const CONFIG_PATH = path.join(ROOT, "profile/config.json");
const DATA_PATH = path.join(ROOT, "profile/data/github.json");
const CARD_DIR = path.join(ROOT, "profile/cards");
const FONT_REGULAR = path.join(ROOT, "profile/fonts/JetBrainsMono-Regular.ttf");
const FONT_BOLD = path.join(ROOT, "profile/fonts/JetBrainsMono-Bold.ttf");

const ACCENT = "#DE1218";
const ACCENT_INK = "#F0262C";

function hexRgb(hex) {
  const n = Number.parseInt(hex.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

function rgbHex(r, g, b) {
  const channel = (value) =>
    Math.max(0, Math.min(255, Math.round(value))).toString(16).padStart(2, "0").toUpperCase();
  return `#${channel(r)}${channel(g)}${channel(b)}`;
}

function mix(from, to, t) {
  const a = hexRgb(from);
  const b = hexRgb(to);
  return rgbHex(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t);
}

function linearChannel(value) {
  const c = value / 255;
  return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
}

function srgbChannel(value) {
  const c = value <= 0.0031308 ? value * 12.92 : 1.055 * value ** (1 / 2.4) - 0.055;
  return c * 255;
}

function mixLinear(from, to, t) {
  const a = hexRgb(from).map(linearChannel);
  const b = hexRgb(to).map(linearChannel);
  return rgbHex(...a.map((value, index) => srgbChannel(value + (b[index] - value) * t)));
}

function contrast(foreground, background) {
  const luminance = (hex) => {
    const [r, g, b] = hexRgb(hex);
    return 0.2126 * linearChannel(r) + 0.7152 * linearChannel(g) + 0.0722 * linearChannel(b);
  };
  const lighter = Math.max(luminance(foreground), luminance(background));
  const darker = Math.min(luminance(foreground), luminance(background));
  return (lighter + 0.05) / (darker + 0.05);
}

function readableInk(accent, background) {
  if (contrast(accent, background) >= 4.5) return accent;
  if (contrast(ACCENT_INK, background) >= 4.5) return ACCENT_INK;
  throw new Error(`Accent ${accent} stays below 4.5:1 on ${background}.`);
}

function contributionShades(card, accent, dark) {
  const stops = dark ? [0.027, 0.147, 0.397, 0.69] : [0.069, 0.211, 0.447, 0.682];
  const blend = dark ? mixLinear : mix;
  const shades = [...stops.map((t) => blend(card, accent, t)), accent];
  if (shades[4] !== accent || new Set(shades).size !== shades.length) {
    throw new Error(`Contribution ramp for ${card} is not a 5-step scale ending on ${accent}.`);
  }
  return shades;
}

function languageShades(accent, dark) {
  const toward = dark ? "#FFF8F6" : "#160203";
  const stops = dark ? [1, 0.88, 0.76, 0.64, 0.52, 0.4, 0.28, 0.16] : [1, 0.86, 0.72, 0.58, 0.44, 0.32, 0.22, 0.12];
  const colors = stops.map((t) => (t === 1 ? accent : mix(toward, accent, t)));
  if (colors[0] !== accent || new Set(colors).size !== colors.length) {
    throw new Error("Language colors must stay distinct and start on the accent.");
  }
  return colors;
}

function buildTheme(id) {
  const dark = id === "dark";
  const card = dark ? "#140A0B" : "#FBF3EC";
  return {
    id,
    card,
    border: dark ? "#2E1A1C" : "#EAD3CC",
    text: dark ? "#FBF3EC" : "#1E0B0C",
    muted: dark ? "#A98F8B" : "#7A5E5A",
    tile: dark ? "#1C1012" : "#FFFFFF",
    accent: ACCENT,
    ink: readableInk(ACCENT, card),
    shades: contributionShades(card, ACCENT, dark),
    languages: languageShades(ACCENT, dark),
  };
}

const THEMES = {
  dark: buildTheme("dark"),
  light: buildTheme("light"),
};

for (const theme of Object.values(THEMES)) {
  if (theme.languages.some((color) => contrast(color, theme.card) < 3)) {
    throw new Error(`A ${theme.id} language color is below 3:1 on ${theme.card}.`);
  }
}

const GLYPH = {
  A: ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
  B: ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
  C: ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
  D: ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
  E: ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
  F: ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
  G: ["01111", "10000", "10000", "10111", "10001", "10001", "01111"],
  H: ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
  I: ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
  J: ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
  K: ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
  L: ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
  M: ["10001", "11011", "10101", "10001", "10001", "10001", "10001"],
  N: ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
  O: ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
  P: ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
  Q: ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
  R: ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
  S: ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
  T: ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
  U: ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
  V: ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
  W: ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
  X: ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
  Y: ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
  Z: ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
};

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

const bySlug = new Map(
  Object.values(simpleIcons)
    .filter((icon) => icon && icon.slug)
    .map((icon) => [icon.slug, icon]),
);

const fontBytes = {
  400: await readFile(FONT_REGULAR),
  700: await readFile(FONT_BOLD),
};
const subsetCache = new Map();

function esc(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function num(value) {
  return Math.round(value * 100) / 100;
}

function measure(text, size) {
  return [...String(text)].length * size * 0.6;
}

function luminance(hex) {
  const n = Number.parseInt(hex, 16);
  const r = (n >> 16) & 255;
  const g = (n >> 8) & 255;
  const b = n & 255;
  return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255;
}

function brandFill(hex, theme) {
  if (!hex || luminance(hex) < 0.18) return theme.text;
  return `#${hex}`;
}

function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function hashCode(text) {
  return createHash("sha256").update(text).digest().readUInt32BE(0);
}

function shade(theme, level) {
  return theme.shades[Math.max(0, Math.min(4, level))];
}

function square(x, y, size, fill, extra = "") {
  const radius = Math.max(1, Math.round(size * 0.18));
  return `<rect x="${num(x)}" y="${num(y)}" width="${num(size)}" height="${num(size)}" rx="${radius}" fill="${fill}"${extra ? ` ${extra}` : ""}/>`;
}

function wrap(text, size, maxWidth) {
  const maxChars = Math.max(8, Math.floor(maxWidth / (size * 0.6)));
  const lines = [];
  let line = "";
  for (const word of String(text).split(/\s+/)) {
    const next = line ? `${line} ${word}` : word;
    if (line && next.length > maxChars) {
      lines.push(line);
      line = word;
    } else {
      line = next;
    }
  }
  if (line) lines.push(line);
  return lines.slice(0, 3);
}

function attentionGrid() {
  const grid = Array.from({ length: 40 }, () => Array(40).fill(0));
  const paint = (ox, oy, kind) => {
    const size = 16;
    for (let q = 0; q < size; q += 1) {
      for (let k = 0; k < size; k += 1) {
        if (k > q) continue;
        const dist = q - k;
        let level = 1;
        if (kind === 0) level = dist === 0 ? 4 : dist < 2 ? 3 : dist < 5 ? 2 : 1;
        else if (kind === 1) level = k === 0 ? 4 : dist === 0 ? 3 : dist < 3 ? 2 : 1;
        else if (kind === 2) level = dist === 0 ? 4 : k % 4 === 0 ? 3 : dist < 4 ? 2 : 1;
        else {
          const t = (q + (size - dist)) / (2 * size);
          level = dist === 0 ? 4 : t > 0.72 ? 3 : t > 0.45 ? 2 : 1;
        }
        grid[oy + q][ox + k] = level;
      }
    }
  };
  paint(4, 4, 0);
  paint(22, 4, 1);
  paint(4, 22, 2);
  paint(22, 22, 3);
  for (let i = 18; i <= 21; i += 1) {
    for (let j = 4; j < 36; j += 1) {
      if (grid[i][j] === 0) grid[i][j] = 1;
      if (grid[j][i] === 0) grid[j][i] = 1;
    }
  }
  grid[19][19] = 4;
  grid[19][20] = 4;
  grid[20][19] = 4;
  grid[20][20] = 4;
  for (let i = 0; i < 40; i += 1) {
    for (let j = 0; j < 40; j += 1) {
      const frame = i === 1 || i === 2 || i === 37 || i === 38 || j === 1 || j === 2 || j === 37 || j === 38;
      if (frame && grid[i][j] === 0) grid[i][j] = 1;
    }
  }
  return grid;
}

function artDelay(x, y) {
  if (x <= 2 || y <= 2 || x >= 37 || y >= 37) return (x + y) * 0.004;
  if ((x >= 20 && x <= 21) || (y >= 20 && y <= 21)) return 1.85;
  const headCol = x >= 22 ? 1 : 0;
  const headRow = y >= 22 ? 1 : 0;
  const localY = y - (headRow ? 22 : 4);
  return 0.18 + (headRow * 2 + headCol) * 0.36 + Math.max(0, localY) * 0.014;
}

function nameColumns(text) {
  const columns = [];
  for (const char of [...text.toUpperCase()]) {
    if (columns.length) columns.push(null);
    if (char === " ") {
      columns.push(null);
      continue;
    }
    const rows = GLYPH[char];
    if (!rows) throw new Error(`No 5x7 glyph for "${char}" in the header name.`);
    for (let col = 0; col < 5; col += 1) columns.push(rows.map((bits) => bits[col] === "1"));
  }
  return columns;
}

function weekday(date) {
  return new Date(`${date}T00:00:00Z`).getUTCDay();
}

function monthLabel(date) {
  return MONTHS[Number(date.slice(5, 7)) - 1];
}

function formatDay(date) {
  return `${monthLabel(date)} ${Number(date.slice(8, 10))}`;
}

function formatRange(start, end) {
  if (!start || !end) return "";
  const sameYear = start.slice(0, 4) === end.slice(0, 4);
  if (sameYear) return `${formatDay(start)} - ${formatDay(end)}, ${end.slice(0, 4)}`;
  return `${formatDay(start)}, ${start.slice(0, 4)} - ${formatDay(end)}, ${end.slice(0, 4)}`;
}

function contributionLevel(count, max) {
  if (count <= 0) return 0;
  const t = count / Math.max(1, max);
  if (t > 0.75) return 4;
  if (t > 0.5) return 3;
  if (t > 0.25) return 2;
  return 1;
}

function streaks(weeks) {
  const days = weeks.flat();
  let best = { length: 0, start: null, end: null, dates: [] };
  let run = [];
  for (const day of days) {
    if (day.count > 0) {
      run.push(day.date);
      if (run.length >= best.length) {
        best = { length: run.length, start: run[0], end: run.at(-1), dates: run.slice() };
      }
    } else {
      run = [];
    }
  }
  let index = days.length - 1;
  if (index >= 0 && days[index].count === 0) index -= 1;
  const current = { length: 0, start: null, end: index >= 0 ? days[index].date : null };
  while (index >= 0 && days[index].count > 0) {
    current.length += 1;
    current.start = days[index].date;
    index -= 1;
  }
  return { longest: best, current, total: days.reduce((sum, day) => sum + day.count, 0) };
}

function languageShares(languages) {
  const total = languages.reduce((sum, language) => sum + language.bytes, 0);
  if (!total) return [];
  const rows = languages.map((language) => {
    const exact = (language.bytes / total) * 100;
    return { ...language, exact, squares: Math.floor(exact), frac: exact - Math.floor(exact) };
  });
  let remaining = 100 - rows.reduce((sum, row) => sum + row.squares, 0);
  const order = rows
    .map((row, index) => index)
    .sort((a, b) => rows[b].frac - rows[a].frac || rows[b].bytes - rows[a].bytes);
  for (let i = 0; i < remaining; i += 1) rows[order[i]].squares += 1;
  return rows.filter((row) => row.squares > 0);
}

function blockCount(value, values, maxBlocks) {
  if (value <= 0) return 0;
  const max = Math.max(...values, 1);
  const height = Math.log(1 + value) / Math.log(1 + max);
  return Math.max(1, Math.round(height * maxBlocks));
}

function customIcon(slug, color) {
  if (slug === "linkedin") {
    return `<g fill="none" stroke="${color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8" cy="8.2" r="0.9" fill="${color}" stroke="none"/><path d="M8 11.2V16.5M12 16.5V13c0-1.6 1-2.4 2.2-2.4 1.3 0 1.8.9 1.8 2.3v3.6M12 11.2V16.5"/></g>`;
  }
  if (slug === "groq") {
    return `<g fill="none" stroke="${color}" stroke-width="1.7" stroke-linecap="round"><rect x="7" y="7" width="10" height="10" rx="1.2"/><path d="M10 7V4M14 7V4M10 17v3M14 17v3M7 10H4M7 14H4M17 10h3M17 14h3"/></g>`;
  }
  if (slug === "portfolio") {
    return `<g fill="none" stroke="${color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 9.2h18M7 13h6"/></g>`;
  }
  return "";
}

function iconMarkup(slug, cx, cy, size, theme) {
  const scale = size / 24;
  const transform = `translate(${num(cx)} ${num(cy)}) scale(${num(scale)}) translate(-12 -12)`;
  if (slug === "linkedin") {
    return `<g transform="${transform}">${customIcon(slug, "#0A66C4")}</g>`;
  }
  if (slug === "groq" || slug === "portfolio") {
    const color = slug === "portfolio" ? theme.accent : theme.text;
    return `<g transform="${transform}">${customIcon(slug, color)}</g>`;
  }
  const icon = bySlug.get(slug);
  if (!icon) throw new Error(`No logo for "${slug}". Add a line icon or a simple-icons slug.`);
  return `<g transform="${transform}"><path fill="${brandFill(icon.hex, theme)}" d="${icon.path}"/></g>`;
}

async function embedFonts(text, weights) {
  const faces = [];
  for (const weight of weights) {
    const chars = [...new Set(text)].sort().join("");
    const key = `${weight}:${chars}`;
    let encoded = subsetCache.get(key);
    if (!encoded) {
      const subset = await subsetFont(fontBytes[weight], chars, { targetFormat: "truetype" });
      encoded = Buffer.from(subset).toString("base64");
      subsetCache.set(key, encoded);
    }
    faces.push(
      `@font-face{font-family:'JetBrains Mono';font-style:normal;font-weight:${weight};src:url(data:font/ttf;base64,${encoded}) format('truetype');}`,
    );
  }
  return faces.join("");
}

function motionCss(duration) {
  return `
.pop{opacity:1}
.fade{opacity:1}
.drop{opacity:1}
.flip{opacity:1}
.branch{stroke-dashoffset:0}
.sweep{opacity:0}
@media (prefers-reduced-motion: no-preference) {
  .pop{animation:pop ${duration}s linear infinite;animation-fill-mode:backwards}
  .fade{animation:fade ${duration}s linear infinite;animation-fill-mode:backwards}
  .drop{animation:drop ${duration}s cubic-bezier(.2,.7,.2,1) infinite;animation-fill-mode:backwards}
  .flip{transform-box:fill-box;transform-origin:center;animation:flip ${duration}s ease-in-out infinite;animation-fill-mode:backwards}
  .branch{animation:draw ${duration}s linear infinite}
  .sweep{animation:sweep ${duration}s linear infinite}
}
@keyframes pop{0%,3%{opacity:0}9%,78%{opacity:1}90%,100%{opacity:0}}
@keyframes fade{0%,2%{opacity:0}10%,78%{opacity:1}90%,100%{opacity:0}}
@keyframes drop{0%{opacity:0;transform:translateY(-28px)}10%,78%{opacity:1;transform:translateY(0)}90%,100%{opacity:0;transform:translateY(-28px)}}
@keyframes flip{0%{opacity:0;transform:rotateX(90deg)}10%,76%{opacity:1;transform:rotateX(0deg)}88%,100%{opacity:0;transform:rotateX(90deg)}}
@keyframes draw{0%{stroke-dashoffset:var(--len)}20%,76%{stroke-dashoffset:0}92%,100%{stroke-dashoffset:var(--len)}}
@keyframes sweep{0%,42%{opacity:0;transform:translateX(0)}48%,62%{opacity:.9}62%{transform:translateX(var(--travel))}70%,100%{opacity:0;transform:translateX(var(--travel))}}
`;
}

class Card {
  constructor(theme, duration) {
    this.theme = theme;
    this.duration = duration;
    this.parts = [];
    this.texts = [];
    this.weights = new Set();
  }

  raw(markup) {
    this.parts.push(markup);
  }

  text(value, x, y, size, fill, weight = 400, anchor = "start", cls = "") {
    const content = String(value);
    this.texts.push(content);
    this.weights.add(weight >= 700 ? 700 : 400);
    const anchorAttr = anchor === "start" ? "" : ` text-anchor="${anchor}"`;
    const weightAttr = weight >= 700 ? ` font-weight="700"` : "";
    const classAttr = cls ? ` class="${cls}"` : "";
    this.parts.push(
      `<text x="${num(x)}" y="${num(y)}" fill="${fill}" font-family="JetBrains Mono" font-size="${size}"${weightAttr}${anchorAttr}${classAttr}>${esc(content)}</text>`,
    );
  }

  async finalize({ width, height, title, desc }) {
    const theme = this.theme;
    const fonts = await embedFonts(this.texts.join(""), [...this.weights].sort());
    return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-labelledby="title desc">
<title id="title">${esc(title)}</title>
<desc id="desc">${esc(desc)}</desc>
<defs>
<style><![CDATA[${fonts}${motionCss(this.duration)}]]></style>
<linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">
<stop offset="0" stop-color="${theme.accent}" stop-opacity="0"/>
<stop offset="0.5" stop-color="${theme.accent}" stop-opacity="0.55"/>
<stop offset="1" stop-color="${theme.accent}" stop-opacity="0"/>
</linearGradient>
<clipPath id="clip"><rect width="${width}" height="${height}" rx="18"/></clipPath>
</defs>
<rect width="${width}" height="${height}" rx="18" fill="${theme.card}"/>
<g clip-path="url(#clip)">
${this.parts.join("\n")}
</g>
<rect x="1.25" y="1.25" width="${width - 2.5}" height="${height - 2.5}" rx="17" fill="none" stroke="${theme.border}" stroke-width="2"/>
</svg>
`;
  }
}

function popSquare(x, y, size, from, to, delay) {
  const delayAttr = `style="animation-delay:${num(delay)}s"`;
  return `${square(x, y, size, from)}${square(x, y, size, to, `class="pop" ${delayAttr}`)}`;
}

function label(card, x, baseline, word, command) {
  const theme = card.theme;
  card.raw(square(x, baseline - 12, 11, theme.accent));
  card.text(word, x + 18, baseline, 16, theme.ink, 700);
  card.text(command, x + 18 + measure(word, 16) + 14, baseline, 14, theme.muted, 400);
}

function headerCard(config, theme) {
  const card = new Card(theme, 13);
  const width = 1280;
  const height = 460;
  const pad = 28;
  const cell = 8;
  const gap = 2;
  const grid = 40 * cell + 39 * gap;
  const gx = pad;
  const gy = Math.round((height - grid) / 2);
  const empty = shade(theme, 0);
  const art = attentionGrid();
  for (let y = 0; y < 40; y += 1) {
    for (let x = 0; x < 40; x += 1) {
      const level = art[y][x];
      const px = gx + x * (cell + gap);
      const py = gy + y * (cell + gap);
      if (level === 0) card.raw(square(px, py, cell, empty));
      else card.raw(popSquare(px, py, cell, empty, shade(theme, level), artDelay(x, y)));
    }
  }
  card.raw(
    `<rect class="sweep" style="--travel:${grid + 36}px" x="${gx - 28}" y="${gy}" width="36" height="${grid}" fill="url(#sheen)"/>`,
  );

  const columns = nameColumns(config.displayName);
  const nameX = gx + grid + 40;
  const maxWidth = width - nameX - pad;
  let nameCell = 18;
  let nameGap = 3;
  while (columns.length * nameCell + (columns.length - 1) * nameGap > maxWidth && nameCell > 8) nameCell -= 1;
  const nameWidth = columns.length * nameCell + (columns.length - 1) * nameGap;
  const nameHeight = 7 * nameCell + 6 * nameGap;
  const blockHeight = nameHeight + 22 + 26 + 8 + 22 + 16 + 22;
  let cursorY = gy + Math.max(0, Math.round((grid - blockHeight) / 2));
  const rand = mulberry32(hashCode(config.displayName));
  for (let row = 0; row < 7; row += 1) {
    for (let col = 0; col < columns.length; col += 1) {
      const px = nameX + col * (nameCell + nameGap);
      const py = cursorY + row * (nameCell + nameGap);
      const noise = shade(theme, Math.floor(rand() * 3));
      const on = columns[col]?.[row] === true;
      const final = on ? theme.accent : empty;
      card.raw(popSquare(px, py, nameCell, noise, final, col * 0.038));
    }
  }
  card.raw(
    `<rect class="sweep" style="--travel:${nameWidth + 40}px" x="${nameX - 30}" y="${cursorY}" width="42" height="${nameHeight}" fill="url(#sheen)"/>`,
  );
  cursorY += nameHeight + 36;
  card.text(config.role, nameX, cursorY, 22, theme.text, 700, "start", "fade");
  cursorY += 30;
  card.text(config.focus, nameX, cursorY, 16, theme.muted, 400, "start", "fade");
  cursorY += 28;
  card.raw(square(nameX, cursorY - 12, 10, theme.accent, 'class="pop" style="animation-delay:0.55s"'));
  card.text(config.location, nameX + 18, cursorY, 16, theme.muted, 400, "start", 'fade" style="animation-delay:0.55s');

  const desc = `${config.fullName}, ${config.role} in ${config.location}. ${config.focus}. The square portrait is four transformer attention heads assembling themselves, and ${config.displayName} lights up out of a contribution grid.`;
  return card.finalize({ width, height, title: config.fullName, desc });
}

function aboutCard(config, theme) {
  const card = new Card(theme, 13);
  const width = 1280;
  const top = 56;
  const row = 42;
  const height = top + config.about.length * row + 28;
  label(card, 28, 36, "about", "git log --graph");
  const dotX = 36;
  const firstY = top + 8;
  const lastY = firstY + (config.about.length - 1) * row;
  const length = Math.max(1, lastY - firstY);
  card.raw(
    `<line class="branch" style="--len:${length}" x1="${dotX + 5}" y1="${firstY + 5}" x2="${dotX + 5}" y2="${lastY + 5}" stroke="${theme.accent}" stroke-width="2" stroke-dasharray="${length}"/>`,
  );
  config.about.forEach((entry, index) => {
    const y = firstY + index * row;
    const delay = 0.12 + index * 0.22;
    card.raw(square(dotX, y, 11, theme.accent, `class="pop" style="animation-delay:${num(delay)}s"`));
    let x = 64;
    if (entry.head) {
      const head = "(HEAD -> main)";
      card.text(head, x, y + 11, 15, theme.ink, 700, "start", `fade" style="animation-delay:${num(delay)}s`);
      x += measure(head, 15) + 14;
    }
    card.text(entry.message, x, y + 11, 16, theme.text, 400, "start", `fade" style="animation-delay:${num(delay)}s`);
    card.text(entry.date, width - 32, y + 11, 15, theme.muted, 400, "end", `fade" style="animation-delay:${num(delay)}s`);
  });
  const desc = config.about.map((entry) => `${entry.date}: ${entry.message}`).join(". ");
  return card.finalize({
    width,
    height,
    title: "About Midhun Krishnan",
    desc: `A git log of Midhun Krishnan. ${desc}`,
  });
}

function stackCard(config, theme) {
  const card = new Card(theme, 12);
  const width = 1280;
  const columns = 8;
  const tile = 136;
  const tileGap = 14;
  const tileH = 122;
  const rows = Math.ceil(config.stack.length / columns);
  const gridWidth = columns * tile + (columns - 1) * tileGap;
  const originX = Math.round((width - gridWidth) / 2);
  const originY = 64;
  const height = originY + rows * tileH + (rows - 1) * tileGap + 28;
  label(card, 32, 38, "stack", `${config.stack.length} tools`);
  config.stack.forEach((tool, index) => {
    const col = index % columns;
    const row = Math.floor(index / columns);
    const x = originX + col * (tile + tileGap);
    const y = originY + row * (tileH + tileGap);
    const delay = index * 0.11;
    card.raw(`<g class="flip" style="animation-delay:${num(delay)}s">`);
    card.raw(
      `<rect x="${x}" y="${y}" width="${tile}" height="${tileH}" rx="16" fill="${theme.tile}" stroke="${theme.border}" stroke-width="1.5"/>`,
    );
    card.raw(iconMarkup(tool.icon, x + tile / 2, y + 46, 40, theme));
    card.text(tool.name, x + tile / 2, y + 96, 13, theme.text, 400, "middle");
    card.raw("</g>");
  });
  const names = config.stack.map((tool) => tool.name).join(", ");
  return card.finalize({
    width,
    height,
    title: "Stack",
    desc: `Tools Midhun Krishnan uses: ${names}.`,
  });
}

function statsCard(config, data, theme) {
  const card = new Card(theme, 12);
  const width = 630;
  const height = 330;
  const metrics = [
    ["commits", data.commits],
    ["PRs", data.pullRequests],
    ["issues", data.issues],
    ["stars", data.stars],
    ["repos", data.repos],
  ];
  label(card, 24, 36, "stats", data.sample ? "sample data" : "public");
  const values = metrics.map((metric) => metric[1]);
  const maxBlocks = 8;
  const block = 16;
  const gap = 3;
  const step = block + gap;
  const base = 268;
  const colW = (width - 36) / metrics.length;
  metrics.forEach(([labelText, value], index) => {
    const count = blockCount(value, values, maxBlocks);
    const cx = 18 + colW * index + colW / 2;
    for (let i = 0; i < count; i += 1) {
      const y = base - (i + 1) * step;
      const level = Math.min(4, 1 + Math.floor((i / Math.max(1, count - 1)) * 3));
      card.raw(
        square(cx - block / 2, y, block, shade(theme, level), `class="drop" style="animation-delay:${num(index * 0.14 + i * 0.06)}s"`),
      );
    }
    const numberY = base - count * step - 14;
    card.text(String(value), cx, numberY, 20, theme.text, 700, "middle", `fade" style="animation-delay:${num(0.25 + index * 0.14 + count * 0.06)}s`);
    card.text(labelText, cx, 304, 14, theme.muted, 400, "middle");
  });
  const summary = metrics.map(([labelText, value]) => `${value} ${labelText}`).join(", ");
  const windowNote = data.sample
    ? "Sample data, not real GitHub counts."
    : "Commit contributions are the past year. Pull requests, issues, stars, and repositories are public all-time counts. The account was created in July 2026, so the past year covers every commit contribution GitHub attributes.";
  return card.finalize({
    width,
    height,
    title: "GitHub stats",
    desc: `${config.fullName}: ${summary}. ${windowNote}`,
  });
}

function languagesCard(data, theme) {
  const card = new Card(theme, 11);
  const width = 630;
  const height = 330;
  const shares = languageShares(data.languages);
  if (shares.reduce((sum, row) => sum + row.squares, 0) !== 100) {
    throw new Error("Language squares do not add up to 100.");
  }
  label(card, 24, 36, "languages", "100 squares");
  const cell = 18;
  const gap = 4;
  const originX = 24;
  const originY = 64;
  const cells = [];
  shares.forEach((row, languageIndex) => {
    for (let i = 0; i < row.squares; i += 1) cells.push(theme.languages[languageIndex % theme.languages.length]);
  });
  cells.forEach((color, index) => {
    const x = originX + (index % 10) * (cell + gap);
    const y = originY + Math.floor(index / 10) * (cell + gap);
    card.raw(popSquare(x, y, cell, shade(theme, 0), color, index * 0.012));
  });
  const legendX = originX + 10 * cell + 9 * gap + 28;
  shares.forEach((row, index) => {
    const y = originY + 8 + index * 32;
    card.raw(square(legendX, y, 14, theme.languages[index % theme.languages.length]));
    card.text(`${row.name}`, legendX + 22, y + 12, 13, theme.text);
    card.text(`${row.squares}%`, width - 24, y + 12, 13, theme.muted, 400, "end");
  });
  const detail = shares
    .map((row) => `${row.name} ${row.squares}% (${row.bytes.toLocaleString("en-US")} bytes)`)
    .join(", ");
  return card.finalize({
    width,
    height,
    title: "Languages",
    desc: `Share of code by bytes in public repositories: ${detail}. Each square is one percent after largest-remainder rounding.`,
  });
}

function streakCard(config, data, theme) {
  const card = new Card(theme, 14);
  const width = 1280;
  const height = 320;
  const stats = streaks(data.weeks);
  if (!data.sample && stats.total !== data.contributions) {
    console.warn(`Calendar sum ${stats.total} differs from API total ${data.contributions}. Showing the calendar sum.`);
  }
  label(card, 28, 36, "streak", data.sample ? "sample data" : "past year");
  const weeks = data.weeks;
  const side = 250;
  const labelW = 32;
  const gap = 3;
  const usable = width - 56 - labelW - 24 - side;
  const cell = Math.floor((usable - (weeks.length - 1) * gap) / weeks.length);
  const graphW = weeks.length * cell + (weeks.length - 1) * gap;
  const graphX = 28 + labelW;
  const graphY = 78;
  const max = Math.max(1, ...weeks.flat().map((day) => day.count));
  const lit = new Set(stats.longest.dates);
  const litOrder = new Map(stats.longest.dates.map((date, index) => [date, index]));
  weeks.forEach((week, weekIndex) => {
    const first = week[0];
    if (weekIndex === 0 || (first && monthLabel(first.date) !== monthLabel(weeks[weekIndex - 1][0].date))) {
      card.text(monthLabel(first.date), graphX + weekIndex * (cell + gap), graphY - 10, 11, theme.muted);
    }
    for (const day of week) {
      const row = weekday(day.date);
      const x = graphX + weekIndex * (cell + gap);
      const y = graphY + row * (cell + gap);
      const level = contributionLevel(day.count, max);
      card.raw(popSquare(x, y, cell, shade(theme, 0), shade(theme, level), weekIndex * 0.018));
      if (lit.has(day.date)) {
        card.raw(
          square(
            x,
            y,
            cell,
            theme.accent,
            `class="pop" style="animation-delay:${num(1.5 + litOrder.get(day.date) * 0.12)}s"`,
          ),
        );
      }
    }
  });
  for (const [row, text] of [[1, "Mon"], [3, "Wed"], [5, "Fri"]]) {
    card.text(text, 28, graphY + row * (cell + gap) + cell - 1, 10, theme.muted);
  }
  const panelX = graphX + graphW + 36;
  const blocks = [
    [String(stats.total), "contributions", "past year"],
    [String(stats.current.length), stats.current.length === 1 ? "day current" : "day current streak", stats.current.length ? formatRange(stats.current.start, stats.current.end) : "none right now"],
    [String(stats.longest.length), stats.longest.length === 1 ? "day longest" : "day longest streak", stats.longest.length ? formatRange(stats.longest.start, stats.longest.end) : "none in this year"],
  ];
  blocks.forEach(([value, caption, detail], index) => {
    const y = 92 + index * 70;
    card.text(value, panelX, y, 28, theme.text, 700, "start", `fade" style="animation-delay:${num(0.3 + index * 0.15)}s`);
    card.text(caption, panelX, y + 20, 13, theme.muted);
    card.text(detail, panelX, y + 36, 12, theme.muted);
  });
  const current = stats.current.length
    ? `${stats.current.length} days, ${formatRange(stats.current.start, stats.current.end)}`
    : "no current streak";
  const longest = stats.longest.length
    ? `${stats.longest.length} days, ${formatRange(stats.longest.start, stats.longest.end)}`
    : "no streak";
  return card.finalize({
    width,
    height,
    title: "Contribution streak",
    desc: `${config.fullName} has ${stats.total} contributions in the past year. Current streak: ${current}. Longest streak: ${longest}. The longest streak lights up one day at a time.`,
  });
}

function projectsHeading(config, theme) {
  const card = new Card(theme, 10);
  label(card, 28, 40, "projects", `${config.projects.length} repositories`);
  return card.finalize({
    width: 1280,
    height: 72,
    title: "Projects",
    desc: "Four repositories: MYX AI, CodeDoctor AI, LUMO, and the 3D portfolio.",
  });
}

function projectCard(project, theme, index) {
  const card = new Card(theme, 11);
  const width = 630;
  const height = 236;
  card.raw(`<g class="fade" style="animation-delay:${num(0.05 + index * 0.08)}s">`);
  card.text(project.name, 28, 48, 24, card.theme.text, 700);
  card.text(project.repo, 28, 74, 13, card.theme.muted);
  const lines = wrap(project.description, 15, width - 56);
  lines.forEach((line, lineIndex) => {
    card.text(line, 28, 112 + lineIndex * 22, 15, card.theme.text);
  });
  const foot = 198;
  card.raw(square(28, foot - 10, 12, theme.accent));
  card.text(project.language, 48, foot, 13, theme.text);
  let chipX = 48 + measure(project.language, 13) + 16;
  for (const tag of project.tags) {
    const chipW = measure(tag, 12) + 16;
    if (chipX + chipW > width - 24) break;
    card.raw(
      `<rect x="${num(chipX)}" y="${foot - 14}" width="${num(chipW)}" height="20" rx="6" fill="${theme.tile}" stroke="${theme.border}"/>`,
    );
    card.text(tag, chipX + 8, foot, 12, theme.muted);
    chipX += chipW + 8;
  }
  card.raw("</g>");
  return card.finalize({
    width,
    height,
    title: project.name,
    desc: `${project.name} (${project.repo}). ${project.description} Main language: ${project.language}. Tags: ${project.tags.join(", ")}.`,
  });
}

function linkCard(link, theme) {
  const card = new Card(theme, 10);
  const width = 460;
  const height = 112;
  card.raw(`<g class="flip">`);
  card.raw(iconMarkup(link.icon, 48, height / 2, 34, theme));
  card.text(link.name, 84, height / 2 + 6, 20, theme.text, 700);
  card.raw("</g>");
  return card.finalize({
    width,
    height,
    title: link.name,
    desc: `${link.name}: ${link.url}`,
  });
}

function footerCard(theme) {
  const card = new Card(theme, 12);
  const width = 1280;
  const height = 168;
  card.raw(square(360, 40, 12, theme.accent));
  card.text("git", 380, 51, 16, theme.ink, 700, "start", "fade");
  card.text("push origin main", 380 + measure("git ", 16), 51, 16, theme.text, 400, "start", "fade");
  const count = 36;
  const size = 14;
  const gap = 4;
  const barW = count * size + (count - 1) * gap;
  const x0 = Math.round((width - barW) / 2);
  for (let i = 0; i < count; i += 1) {
    const level = 2 + (i % 3 === 0 ? 2 : i % 2);
    card.raw(popSquare(x0 + i * (size + gap), 78, size, shade(theme, 0), shade(theme, Math.min(4, level)), 0.25 + i * 0.028));
  }
  card.text("Everything up-to-date", width / 2, 132, 16, theme.ink, 700, "middle", 'fade" style="animation-delay:1.55s');
  return card.finalize({
    width,
    height,
    title: "git push origin main",
    desc: "git push origin main, a square progress bar, then Everything up-to-date.",
  });
}

const ACHIEVEMENT_ICONS = {
  "pull-shark": ["000000400000", "000004440000", "000044444400", "440444444440", "044404444444", "004444440000", "000044000000", "000004000000"],
  "pair-extraordinaire": ["040000040", "444000444", "040030040", "044333440", "004000400", "004000400", "044000440"],
  yolo: ["0004000", "0044400", "0442440", "4444444", "0442440", "0044400", "0004000", "0000000", "0004000"],
  quickdraw: ["0004440", "0004400", "0044400", "0444000", "4440000", "0440000", "0040000"],
  "developer-program": ["0303030", "3444443", "0422240", "3424243", "0422240", "3444443", "0303030"],
};

function letterIcon(name) {
  const letter = (name.match(/[A-Za-z]/) || ["A"])[0].toUpperCase();
  const rows = GLYPH[letter];
  if (!rows) return ["444", "404", "444"];
  return rows.map((bits) => [...bits].map((bit) => (bit === "1" ? "4" : "1")).join(""));
}

function drawGlyph(card, rows, originX, originY, cell, gap, theme, delay) {
  rows.forEach((row, y) => {
    [...row].forEach((symbol, x) => {
      const level = Number(symbol) || 0;
      const px = originX + x * (cell + gap);
      const py = originY + y * (cell + gap);
      if (level <= 0) card.raw(square(px, py, cell, shade(theme, 0)));
      else card.raw(popSquare(px, py, cell, shade(theme, 0), shade(theme, level), delay + (y * row.length + x) * 0.01));
    });
  });
}

function achievementsCard(data, theme) {
  const card = new Card(theme, 12);
  const items = data.achievements || [];
  const highlights = data.highlights || [];
  const width = 1280;
  const columns = Math.min(4, Math.max(items.length, 1));
  const gap = 16;
  const side = 32;
  const tileW = Math.floor((width - side * 2 - gap * (columns - 1)) / columns);
  const tileH = 196;
  const rows = Math.max(1, Math.ceil(items.length / 4));
  const originY = 64;
  const highlightH = highlights.length ? 24 + highlights.length * 36 : 0;
  const height = originY + rows * tileH + Math.max(0, rows - 1) * gap + highlightH + 32;
  label(card, side, 38, "achievements", `${items.length} earned`);

  items.forEach((item, index) => {
    const column = index % 4;
    const row = Math.floor(index / 4);
    const x = side + column * (tileW + gap);
    const y = originY + row * (tileH + gap);
    const delay = index * 0.16;
    const glyph = ACHIEVEMENT_ICONS[item.slug] || letterIcon(item.name);
    const glyphW = Math.max(...glyph.map((line) => line.length));
    const cell = 8;
    const iconGap = 2;
    const pixelW = glyphW * cell + (glyphW - 1) * iconGap;
    const ix = x + (tileW - pixelW) / 2;
    const iy = y + 16;
    card.raw(`<g class="flip" style="animation-delay:${num(delay)}s">`);
    card.raw(`<rect x="${x}" y="${y}" width="${tileW}" height="${tileH}" rx="16" fill="${theme.tile}" stroke="${theme.border}" stroke-width="1.5"/>`);
    drawGlyph(card, glyph, ix, iy, cell, iconGap, theme, delay);
    const nameY = item.tier ? y + tileH - 40 : y + tileH - 24;
    card.text(item.name, x + tileW / 2, nameY, 15, theme.text, 700, "middle");
    if (item.tier) card.text(item.tier, x + tileW / 2, y + tileH - 18, 14, theme.ink, 700, "middle");
    card.raw("</g>");
  });

  highlights.forEach((highlight, index) => {
    const y = originY + rows * tileH + Math.max(0, rows - 1) * gap + 28 + index * 36;
    const glyph = ACHIEVEMENT_ICONS["developer-program"];
    drawGlyph(card, glyph, side, y - 16, 4, 1, theme, 0.7 + index * 0.12);
    card.text("highlight", side + 46, y, 13, theme.ink, 700, "start", `fade" style="animation-delay:${num(0.7 + index * 0.12)}s`);
    card.text(highlight, side + 46 + measure("highlight ", 13), y, 16, theme.text, 400, "start", `fade" style="animation-delay:${num(0.75 + index * 0.12)}s`);
  });

  const earned = items.map((item) => (item.tier ? `${item.name} ${item.tier}` : item.name)).join(", ");
  const highlightText = highlights.length ? ` Highlight: ${highlights.join(", ")}.` : "";
  return card.finalize({
    width,
    height,
    title: "GitHub achievements",
    desc: `Earned GitHub achievements: ${earned || "none"}.${highlightText}`,
  });
}

function picture(srcDark, srcLight, width, alt) {
  return `<picture>
  <source media="(prefers-color-scheme: dark)" srcset="${srcDark}" />
  <source media="(prefers-color-scheme: light)" srcset="${srcLight}" />
  <img src="${srcDark}" width="${width}" alt="${esc(alt)}" />
</picture>`;
}

function readme(config, alts) {
  const card = (name, width) => picture(`profile/cards/${name}-dark.svg`, `profile/cards/${name}-light.svg`, width, alts[name]);
  const pair = (left, right) => `<p align="center">\n${card(left, "49%")} ${card(right, "49%")}\n</p>`;
  const project = (project, index) => `<a href="${esc(project.url)}">\n${card(`project-${index + 1}`, "49%")}\n</a>`;
  const link = (link, index) => `<a href="${esc(link.url)}">\n${card(`link-${index + 1}`, "23%")}\n</a>`;
  const projects = config.projects;
  const links = config.links;
  return `<div align="center">

<!--
  Square profile cards. Edit profile/config.json, then push.
  Numbers are fetched from the public GitHub API by profile/fetch.mjs.
  The daily workflow uses the built-in GITHUB_TOKEN and commits nothing secret.
-->

${card("header", "100%")}

${card("about", "100%")}

${card("stack", "100%")}

${pair("stats", "languages")}

${card("streak", "100%")}

${alts.achievements ? `${card("achievements", "100%")}\n\n` : ""}
${card("projects", "100%")}

<p align="center">
${project(projects[0], 0)}
${project(projects[1], 1)}
</p>

<p align="center">
${project(projects[2], 2)}
${project(projects[3], 3)}
</p>

<p align="center">
${links.map((item, index) => link(item, index)).join("\n")}
</p>

${card("footer", "100%")}

</div>
`;
}

function preview(config, showAchievements) {
  const dark = [];
  const light = [];
  const push = (name, width) => {
    dark.push(`<img src="cards/${name}-dark.svg" width="${width}" alt="">`);
    light.push(`<img src="cards/${name}-light.svg" width="${width}" alt="">`);
  };
  push("header", "100%");
  push("about", "100%");
  push("stack", "100%");
  dark.push(`<div class="row">${["stats", "languages"].map((name) => `<img src="cards/${name}-dark.svg" alt="">`).join("")}</div>`);
  light.push(`<div class="row">${["stats", "languages"].map((name) => `<img src="cards/${name}-light.svg" alt="">`).join("")}</div>`);
  push("streak", "100%");
  if (showAchievements) push("achievements", "100%");
  push("projects", "100%");
  dark.push(`<div class="row">${[1, 2, 3, 4].map((n) => `<img src="cards/project-${n}-dark.svg" alt="">`).join("")}</div>`);
  light.push(`<div class="row">${[1, 2, 3, 4].map((n) => `<img src="cards/project-${n}-light.svg" alt="">`).join("")}</div>`);
  dark.push(`<div class="links">${config.links.map((_, i) => `<img src="cards/link-${i + 1}-dark.svg" alt="">`).join("")}</div>`);
  light.push(`<div class="links">${config.links.map((_, i) => `<img src="cards/link-${i + 1}-light.svg" alt="">`).join("")}</div>`);
  push("footer", "100%");
  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>${esc(config.fullName)} profile preview</title>
<style>
  body { margin: 0; }
  section { padding: 28px 0 48px; }
  .dark { background: #0d1117; }
  .light { background: #ffffff; }
  .col { width: 928px; margin: 0 auto; }
  h2 { font: 600 13px/1 ui-sans-serif, sans-serif; letter-spacing: .08em; text-transform: uppercase; margin: 0 0 16px; }
  .dark h2 { color: #f0f6fc; }
  .light h2 { color: #1f2328; }
  img { display: block; width: 100%; height: auto; margin: 0 0 12px; }
  .row, .links { display: flex; flex-wrap: wrap; gap: 12px; margin: 0 0 12px; }
  .row img { width: calc(50% - 6px); margin: 0; }
  .links img { width: calc(25% - 9px); margin: 0; }
</style>
</head>
<body>
<section class="dark"><div class="col"><h2>Dark</h2>${dark.join("\n")}</div></section>
<section class="light"><div class="col"><h2>Light</h2>${light.join("\n")}</div></section>
</body>
</html>
`;
}

function sampleData() {
  const weeks = [];
  const start = Date.UTC(2025, 11, 14);
  for (let week = 0; week < 53; week += 1) {
    const days = [];
    for (let day = 0; day < 7; day += 1) {
      const time = start + (week * 7 + day) * 86400000;
      if (time > Date.UTC(2026, 11, 16)) break;
      const date = new Date(time).toISOString().slice(0, 10);
      const count = (week * 3 + day) % 11 === 0 ? 3 : 0;
      days.push({ date, count });
    }
    weeks.push(days);
  }
  return {
    sample: true,
    commits: 120,
    pullRequests: 24,
    issues: 6,
    stars: 18,
    repos: 10,
    contributions: weeks.flat().reduce((sum, day) => sum + day.count, 0),
    languages: [
      { name: "Python", bytes: 5200 },
      { name: "TypeScript", bytes: 3100 },
      { name: "JavaScript", bytes: 1700 },
    ],
    weeks,
  };
}

async function loadData() {
  try {
    const data = JSON.parse(await readFile(DATA_PATH, "utf8"));
    if (!data || data.sample) return sampleData();
    return data;
  } catch (error) {
    if (error.code === "ENOENT") {
      console.log("No profile/data/github.json. Rendering sample data.");
      return sampleData();
    }
    throw error;
  }
}

async function main() {
  const config = JSON.parse(await readFile(CONFIG_PATH, "utf8"));
  const data = await loadData();
  await mkdir(CARD_DIR, { recursive: true });
  const alts = {};
  const jobs = [];
  const renderAchievements = !data.sample && !data.achievementsUnavailable && ((data.achievements || []).length > 0 || (data.highlights || []).length > 0);

  for (const [themeName, theme] of Object.entries(THEMES)) {
    const specs = [
      ["header", headerCard(config, theme)],
      ["about", aboutCard(config, theme)],
      ["stack", stackCard(config, theme)],
      ["stats", statsCard(config, data, theme)],
      ["languages", languagesCard(data, theme)],
      ["streak", streakCard(config, data, theme)],
      ...(renderAchievements ? [["achievements", achievementsCard(data, theme)]] : []),
      ["projects", projectsHeading(config, theme)],
      ...config.projects.map((project, index) => [`project-${index + 1}`, projectCard(project, theme, index)]),
      ...config.links.map((link, index) => [`link-${index + 1}`, linkCard(link, theme)]),
      ["footer", footerCard(theme)],
    ];
    for (const [name, pending] of specs) {
      jobs.push(
        pending.then(async (markup) => {
          const match = markup.match(/<desc id="desc">([\s\S]*?)<\/desc>/);
          if (themeName === "dark" && match) alts[name] = match[1].replaceAll("&amp;", "&").replaceAll("&lt;", "<").replaceAll("&gt;", ">").replaceAll("&quot;", '"');
          await writeFile(path.join(CARD_DIR, `${name}-${themeName}.svg`), markup);
        }),
      );
    }
  }
  await Promise.all(jobs);
  if (data.achievementsUnavailable) {
    try {
      const existing = await readFile(path.join(CARD_DIR, "achievements-dark.svg"), "utf8");
      const match = existing.match(/<desc id="desc">([\s\S]*?)<\/desc>/);
      if (match) {
        alts.achievements = match[1].replaceAll("&amp;", "&").replaceAll("&lt;", "<").replaceAll("&gt;", ">").replaceAll("&quot;", '"');
      }
      console.log("Achievements page was unavailable. Kept the last achievements card.");
    } catch {
      console.log("Achievements page was unavailable, and there is no card to keep.");
    }
  }
  if (Object.keys(alts).length === 0) throw new Error("Cards did not produce alt text.");
  await writeFile(path.join(ROOT, "README.md"), readme(config, alts));
  await writeFile(path.join(ROOT, "profile/preview.html"), preview(config, Boolean(alts.achievements)));
  const summary = streaks(data.weeks);
  console.log(
    `${data.sample ? "Sample" : "Live"} cards: ${data.commits} commits, ${data.pullRequests} PRs, ${data.issues} issues, ${data.stars} stars, ${data.repos} repos, ${summary.total} contributions, current streak ${summary.current.length}, longest ${summary.longest.length}.`,
  );
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
