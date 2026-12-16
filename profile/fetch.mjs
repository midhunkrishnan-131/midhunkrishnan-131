import { mkdir, readFile, rename, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const CONFIG_PATH = path.join(ROOT, "profile/config.json");
const OUT_PATH = path.join(ROOT, "profile/data/github.json");

const QUERY = `
query($login: String!, $cursor: String) {
  user(login: $login) {
    login
    createdAt
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { date contributionCount }
        }
      }
    }
    repositories(
      first: 100
      after: $cursor
      privacy: PUBLIC
      ownerAffiliations: OWNER
      isFork: false
    ) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        stargazerCount
        languages(first: 20, orderBy: { field: SIZE, direction: DESC }) {
          edges { size node { name } }
        }
      }
    }
  }
}
`;

async function gql(token, variables) {
  const response = await fetch("https://api.github.com/graphql", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "User-Agent": "midhun-profile-cards",
      Accept: "application/vnd.github+json",
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ query: QUERY, variables }),
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    const message = body.message || `HTTP ${response.status}`;
    throw new Error(`GitHub GraphQL request failed: ${message}`);
  }
  if (body.errors?.length) {
    throw new Error(body.errors.map((error) => error.message).join("; "));
  }
  return body.data;
}

function decodeHtml(value) {
  return value
    .replaceAll("&amp;", "&")
    .replaceAll("&lt;", "<")
    .replaceAll("&gt;", ">")
    .replaceAll("&quot;", '"')
    .replaceAll("&#39;", "'");
}

export async function scrapeAchievements(login) {
  const url = `https://github.com/${encodeURIComponent(login)}?tab=achievements`;
  const response = await fetch(url, {
    headers: {
      "User-Agent": "midhun-profile-cards",
      Accept: "text/html",
    },
  });
  if (!response.ok) throw new Error(`Achievements page returned HTTP ${response.status}`);
  const html = await response.text();
  if (!html.includes("profiles_achievements")) {
    throw new Error("Response was not the public achievements tab.");
  }

  const achievements = [];
  const seen = new Set();
  const pattern = /js-achievement-card-details[^>]*data-achievement-slug="([^"]+)"/g;
  for (const match of html.matchAll(pattern)) {
    const slug = match[1];
    if (seen.has(slug)) continue;
    const window = html.slice(match.index, match.index + 2200);
    if (/achievement-state-locked|aria-label="Locked"|Not yet earned/i.test(window)) continue;
    seen.add(slug);
    const alt = window.match(/alt="Achievement: ([^"]+)"/);
    const summary = window.match(/data-achievement-slug="[^"]+"\s*>\s*([^<]+)/);
    const name = decodeHtml((alt?.[1] || summary?.[1] || slug).replace(/\sx\d+\s*$/, "")).trim();
    const tier = window.match(/achievement-tier-label[^>]*>\s*(x\d+)\s*</)?.[1] || null;
    achievements.push({ slug, name, tier });
  }

  const highlights = [];
  const highlightList = html.split(/<h2[^>]*>\s*Highlights\s*<\/h2>/i)[1]?.split(/<\/ul>/i)[0];
  if (highlightList) {
    for (const item of highlightList.matchAll(/<li\b[\s\S]*?<\/li>/g)) {
      const text = decodeHtml(item[0].replace(/<[^>]+>/g, " ").replace(/\s+/g, " ")).trim();
      if (text) highlights.push(text);
    }
  }
  return { achievements, highlights };
}

async function main() {
  const token = process.env.GITHUB_TOKEN;
  if (!token) {
    console.log("No GITHUB_TOKEN set. Skipping fetch. Render will use sample data.");
    return;
  }

  const config = JSON.parse(await readFile(CONFIG_PATH, "utf8"));
  const login = config.username;
  const repos = [];
  let user = null;
  let cursor = null;

  do {
    const data = await gql(token, { login, cursor });
    if (!data.user) throw new Error(`GitHub user ${login} was not found.`);
    user = data.user;
    repos.push(...data.user.repositories.nodes);
    const page = data.user.repositories.pageInfo;
    cursor = page.hasNextPage ? page.endCursor : null;
  } while (cursor);

  const languages = new Map();
  let stars = 0;
  for (const repo of repos) {
    stars += repo.stargazerCount || 0;
    for (const edge of repo.languages?.edges || []) {
      const name = edge.node.name;
      languages.set(name, (languages.get(name) || 0) + edge.size);
    }
  }

  const calendar = user.contributionsCollection.contributionCalendar;
  const payload = {
    sample: false,
    login: user.login,
    createdAt: user.createdAt,
    followers: user.followers.totalCount,
    commits: user.contributionsCollection.totalCommitContributions,
    pullRequests: user.pullRequests.totalCount,
    issues: user.issues.totalCount,
    stars,
    repos: user.repositories.totalCount,
    contributions: calendar.totalContributions,
    languages: [...languages.entries()]
      .map(([name, bytes]) => ({ name, bytes }))
      .sort((a, b) => b.bytes - a.bytes || a.name.localeCompare(b.name)),
    weeks: calendar.weeks.map((week) =>
      week.contributionDays.map((day) => ({
        date: day.date,
        count: day.contributionCount,
      })),
    ),
    achievements: [],
    highlights: [],
    achievementsUnavailable: false,
  };

  try {
    const scraped = await scrapeAchievements(login);
    payload.achievements = scraped.achievements;
    payload.highlights = scraped.highlights;
    const earned = scraped.achievements.map((item) => (item.tier ? `${item.name} ${item.tier}` : item.name));
    console.log(`Achievements: ${earned.join(", ") || "(none earned)"}.`);
    if (scraped.highlights.length) console.log(`Highlights: ${scraped.highlights.join(", ")}.`);
  } catch (error) {
    payload.achievementsUnavailable = true;
    console.warn(`Achievements scrape failed (${error.message}). Keeping the last achievements card.`);
    try {
      const previous = JSON.parse(await readFile(OUT_PATH, "utf8"));
      if (Array.isArray(previous.achievements)) {
        payload.achievements = previous.achievements;
        payload.highlights = Array.isArray(previous.highlights) ? previous.highlights : [];
        payload.achievementsUnavailable = false;
        console.warn("Reused the achievements from the last successful local fetch.");
      }
    } catch {
      // No earlier fetch on disk. Render leaves the committed SVG untouched.
    }
  }

  await mkdir(path.dirname(OUT_PATH), { recursive: true });
  const temporary = `${OUT_PATH}.tmp`;
  await writeFile(temporary, `${JSON.stringify(payload, null, 2)}\n`);
  await rename(temporary, OUT_PATH);
  console.log(
    `Wrote ${path.relative(ROOT, OUT_PATH)}: ${payload.commits} commits, ${payload.pullRequests} PRs, ${payload.issues} issues, ${payload.stars} stars, ${payload.repos} repos, ${payload.contributions} contributions.`,
  );
}

main().catch((error) => {
  console.error(error.message);
  process.exit(1);
});
