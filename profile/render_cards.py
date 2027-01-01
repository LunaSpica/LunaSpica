#!/usr/bin/env python3
"""Render the GitHub stats card and the most-used-languages card (light + dark).

Every number comes from the GitHub REST API; nothing depends on a third-party
service. In GitHub Actions the GITHUB_TOKEN environment variable is used;
locally the script works unauthenticated within the 60 requests/hour limit.

Usage: python3 profile/render_cards.py
Output: assets/profile/{stats,languages}-{light,dark}.svg
"""
import colorsys
import hashlib
import json
import math
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from theme import SANS, THEMES

USER = "LunaSpica"
TITLE_STATS = "GitHub stats"
TITLE_LANGS = "Most used languages"
TOP_N = 5
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "profile")
API = "https://api.github.com"

# Colors follow GitHub's language colors so the dots look familiar.
LANG_COLORS = {
    "TypeScript": "#3178c6", "JavaScript": "#f1e05a", "Python": "#3572A5", "Rust": "#dea584",
    "C#": "#178600", "C": "#555555", "C++": "#f34b7d", "Java": "#b07219", "Kotlin": "#A97BFF",
    "Lua": "#000080", "Go": "#00ADD8", "Shell": "#89e051", "HTML": "#e34c26", "CSS": "#663399",
    "Vue": "#41b883", "Svelte": "#ff3e00", "Astro": "#ff5a03", "Batchfile": "#C1F12E",
    "PowerShell": "#012456", "Markdown": "#083fa1", "Ruby": "#701516", "PHP": "#4F5D95",
    "Swift": "#F05138", "Dart": "#00B4AB", "Zig": "#ec915c", "Makefile": "#427819",
    "CMake": "#DA3434", "Dockerfile": "#384d54", "YAML": "#cb171e", "JSON": "#292929",
}
OTHER_COLOR = "#8A87A8"

W, X0, X1 = 495, 25, 470


# ---------- data ----------

def api(path, params=None, retries=3):
    """GET a GitHub API resource as JSON, with a small retry on abuse limits."""
    url = API + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "lunaspica-profile-cards",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.headers.get("x-ratelimit-remaining") == "0":
                raise SystemExit(
                    f"GitHub API rate limit reached (resets at {e.headers.get('x-ratelimit-reset')}). "
                    "Set GITHUB_TOKEN or wait and run again."
                ) from e
            if e.code in (403, 429) and attempt < retries - 1:
                wait = int(e.headers.get("Retry-After") or 0) or 5 * (attempt + 1)
                print(f"rate limited ({e.code}), retrying in {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            raise
    raise RuntimeError("unreachable")


def fetch_repos():
    repos, page = [], 1
    while True:
        batch = api(f"/users/{USER}/repos", {"per_page": 100, "type": "owner", "page": page})
        if not batch:
            break
        repos.extend(batch)
        page += 1
    return repos


def search_count(kind, query):
    return api(f"/search/{kind}", {"q": query, "per_page": 1})["total_count"]


def fetch_languages(repos):
    totals = {}
    for repo in repos:
        if repo.get("fork"):
            continue
        name = urllib.parse.quote(repo["name"])
        for lang, size in api(f"/repos/{USER}/{name}/languages").items():
            totals[lang] = totals.get(lang, 0) + size
    return totals


def build_stats(repos, followers, commits, prs, issues):
    owned = [r for r in repos if not r.get("fork")]
    return [
        ("star", "Stars earned", sum(r.get("stargazers_count", 0) for r in owned)),
        ("commit", "Total commits", commits),
        ("pr", "Total PRs", prs),
        ("issue", "Total issues", issues),
        ("repo", "Public repos", len(owned)),
        ("followers", "Followers", followers),
    ]


def build_languages(totals):
    """Top languages by bytes, with everything else folded into one row."""
    ranked = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))
    if len(ranked) > TOP_N + 1:
        head, rest = ranked[:TOP_N], ranked[TOP_N:]
        rows = [(name, size, lang_color(name)) for name, size in head]
        rows.append(("Other", sum(size for _, size in rest), OTHER_COLOR))
    else:
        rows = [(name, size, lang_color(name)) for name, size in ranked]
    return rows


# ---------- drawing ----------

def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def n(value):
    """Format a coordinate with one decimal, without float noise."""
    return f"{value:.1f}"


def lang_color(name):
    if name in LANG_COLORS:
        return LANG_COLORS[name]
    hue = int(hashlib.sha1(name.encode("utf-8")).hexdigest()[:4], 16) / 0xFFFF
    r, g, b = colorsys.hsv_to_rgb(hue, 0.55, 0.72)
    return f"#{round(r * 255):02X}{round(g * 255):02X}{round(b * 255):02X}"


def adjust(color, dark):
    """Lift very dark language colors so they stay visible on the dark card."""
    if not dark:
        return color
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    if (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255 >= 0.3:
        return color
    r, g, b = (round(c + (255 - c) * 0.45) for c in (r, g, b))
    return f"#{r:02X}{g:02X}{b:02X}"


def icon_star(cx, cy, c, bg):
    pts = []
    for i in range(10):
        r = 7.5 if i % 2 == 0 else 3.2
        a = -math.pi / 2 + i * math.pi / 5
        pts.append(f"{n(cx + r * math.cos(a))},{n(cy + r * math.sin(a))}")
    return f'<polygon points="{" ".join(pts)}" fill="{c}"/>'


def icon_commit(cx, cy, c, bg):
    return (f'<line x1="{n(cx - 8)}" y1="{n(cy)}" x2="{n(cx + 8)}" y2="{n(cy)}" stroke="{c}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<circle cx="{n(cx)}" cy="{n(cy)}" r="4.2" fill="{bg}" stroke="{c}" stroke-width="1.8"/>')


def icon_pr(cx, cy, c, bg):
    return (f'<circle cx="{n(cx - 4.5)}" cy="{n(cy - 5)}" r="2.2" fill="none" stroke="{c}" stroke-width="1.6"/>'
            f'<circle cx="{n(cx - 4.5)}" cy="{n(cy + 5)}" r="2.2" fill="none" stroke="{c}" stroke-width="1.6"/>'
            f'<circle cx="{n(cx + 4.5)}" cy="{n(cy + 5)}" r="2.2" fill="none" stroke="{c}" stroke-width="1.6"/>'
            f'<line x1="{n(cx - 4.5)}" y1="{n(cy - 2.8)}" x2="{n(cx - 4.5)}" y2="{n(cy + 2.8)}" stroke="{c}" stroke-width="1.6"/>'
            f'<path d="M {n(cx + 4.5)} {n(cy + 2.8)} V {n(cy - 1)} Q {n(cx + 4.5)} {n(cy - 5)} {n(cx + 0.5)} {n(cy - 5)} H {n(cx - 2.3)}" fill="none" stroke="{c}" stroke-width="1.6" stroke-linecap="round"/>')


def icon_issue(cx, cy, c, bg):
    return (f'<circle cx="{n(cx)}" cy="{n(cy)}" r="6.5" fill="none" stroke="{c}" stroke-width="1.6"/>'
            f'<circle cx="{n(cx)}" cy="{n(cy)}" r="1.7" fill="{c}"/>')


def icon_repo(cx, cy, c, bg):
    return (f'<rect x="{n(cx - 6)}" y="{n(cy - 7)}" width="12" height="14" rx="2" fill="none" stroke="{c}" stroke-width="1.6"/>'
            f'<line x1="{n(cx - 6)}" y1="{n(cy - 2.5)}" x2="{n(cx + 6)}" y2="{n(cy - 2.5)}" stroke="{c}" stroke-width="1.6"/>')


def icon_followers(cx, cy, c, bg):
    return (f'<circle cx="{n(cx)}" cy="{n(cy - 3)}" r="3" fill="none" stroke="{c}" stroke-width="1.6"/>'
            f'<path d="M {n(cx - 6.5)} {n(cy + 6.5)} Q {n(cx)} {n(cy - 0.5)} {n(cx + 6.5)} {n(cy + 6.5)}" fill="none" stroke="{c}" stroke-width="1.6" stroke-linecap="round"/>')


ICONS = {"star": icon_star, "commit": icon_commit, "pr": icon_pr, "issue": icon_issue,
         "repo": icon_repo, "followers": icon_followers}


def card_head(t, title, height):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" role="img" aria-label="{esc(title)}">',
        f"<title>{esc(title)}</title>",
        f"<style>.sans{{font-family:{SANS}}}</style>",
        f'<rect width="{W}" height="{height}" rx="10" fill="{t["card"]}"/>',
        f'<text x="{X0}" y="38" class="sans" font-size="20" font-weight="700" fill="{t["ink"]}">{esc(title)}</text>',
        f'<line x1="{X0}" y1="52" x2="{X1}" y2="52" stroke="{t["line"]}" stroke-width="1"/>',
    ]


def stats_card(t, stats, height):
    out = card_head(t, TITLE_STATS, height)
    top, bottom = 86, height - 22
    pitch = (bottom - top) / max(len(stats) - 1, 1)
    for i, (icon, label, value) in enumerate(stats):
        y = round(top + i * pitch, 1)
        out.append(ICONS[icon](X0 + 8, round(y - 5.3, 1), t["accent"], t["card"]))
        out.append(f'<text x="{X0 + 25}" y="{n(y)}" class="sans" font-size="15" fill="{t["sub"]}">{esc(label)}</text>')
        out.append(f'<text x="{X1}" y="{n(y)}" text-anchor="end" class="sans" font-size="15" font-weight="700" fill="{t["ink"]}">{value:,}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def languages_card(t, langs, height, dark):
    out = card_head(t, TITLE_LANGS, height)
    total = sum(size for _, size, _ in langs) or 1
    bar_y, bar_h = 66, 10
    out.append(f'<clipPath id="bar"><rect x="{X0}" y="{bar_y}" width="{X1 - X0}" height="{bar_h}" rx="5"/></clipPath>')
    out.append('<g clip-path="url(#bar)">')
    x = X0
    for _, size, color in langs:
        w = (X1 - X0) * size / total
        out.append(f'<rect x="{n(x)}" y="{bar_y}" width="{n(w)}" height="{bar_h}" fill="{adjust(color, dark)}"/>')
        x += w
    out.append("</g>")
    for i, (name, size, color) in enumerate(langs):
        y = 104 + i * 26
        pct = 100 * size / total
        label = f"{pct:.1f}%" if pct >= 0.1 else "&lt;0.1%"
        out.append(f'<circle cx="{X0 + 5}" cy="{n(y - 5.3)}" r="5" fill="{adjust(color, dark)}"/>')
        out.append(f'<text x="{X0 + 20}" y="{y}" class="sans" font-size="15" fill="{t["sub"]}">{esc(name)}</text>')
        out.append(f'<text x="{X1}" y="{y}" text-anchor="end" class="sans" font-size="15" font-weight="700" fill="{t["ink"]}">{label}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def card_height(rows):
    """Both cards share one height so they line up side by side."""
    return max(238, 104 + (rows - 1) * 26 + 28)


def write_cards(stats, langs):
    os.makedirs(OUT, exist_ok=True)
    height = card_height(len(langs))
    for name, theme in THEMES.items():
        dark = name == "dark"
        for kind, svg in (("stats", stats_card(theme, stats, height)),
                          ("languages", languages_card(theme, langs, height, dark))):
            path = os.path.join(OUT, f"{kind}-{name}.svg")
            with open(path, "w", encoding="utf-8") as f:
                f.write(svg)
            print("wrote", os.path.normpath(path))


def main():
    repos = fetch_repos()
    stats = build_stats(
        repos,
        followers=api(f"/users/{USER}")["followers"],
        commits=search_count("commits", f"author:{USER}"),
        prs=search_count("issues", f"author:{USER} type:pr"),
        issues=search_count("issues", f"author:{USER} type:issue"),
    )
    write_cards(stats, build_languages(fetch_languages(repos)))


if __name__ == "__main__":
    main()
