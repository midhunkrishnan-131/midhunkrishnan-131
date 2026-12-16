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
  };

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
