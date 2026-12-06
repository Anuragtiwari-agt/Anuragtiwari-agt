"""Fetch last 30 days of GitHub contributions and render cosmic-activity-chart.svg."""

import argparse
import datetime
import html
import json
import os
import urllib.error
import urllib.request


GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""


def fetch_contributions_graphql(username: str, token: str) -> tuple[list[tuple[str, int]], int]:
    """Fetch daily contribution counts via GitHub GraphQL API."""
    body = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "CosmicOrbitActivityBot/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = []
    for week in cal["weeks"]:
        for day in week["contributionDays"]:
            days.append((day["date"], int(day["contributionCount"])))
    return days[-30:], int(cal["totalContributions"])


def render_chart_svg(username: str, days: list[tuple[str, int]], year_total: int) -> str:
    """Render Cosmic Orbit activity area chart SVG from daily contribution pairs."""
    if not days:
        today = datetime.date.today()
        days = [((today - datetime.timedelta(days=29 - i)).isoformat(), (i * 3) % 9 + 1) for i in range(30)]

    counts = [c for _, c in days]
    max_val = max(max(counts), 4)
    # Round top tick up to a clean multiple of 4
    y_max = ((max_val + 3) // 4) * 4

    x0, x1 = 68.0, 868.0
    y_top, y_bot = 68.0, 188.0
    n = len(days)
    step_x = (x1 - x0) / max(n - 1, 1)

    pts = []
    for idx, (_, cnt) in enumerate(days):
        px = x0 + idx * step_x
        py = y_bot - (cnt / y_max) * (y_bot - y_top)
        pts.append((px, py, cnt))

    line_d = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py, _ in pts)
    area_d = f"M {x0:.1f} {y_bot:.1f} " + " ".join(f"L {px:.1f} {py:.1f}" for px, py, _ in pts) + f" L {x1:.1f} {y_bot:.1f} Z"

    # Peak circles for top points
    peak_nodes = []
    sorted_pts = sorted(pts, key=lambda item: item[2], reverse=True)[:5]
    for px, py, cnt in sorted_pts:
        if cnt > 0:
            peak_nodes.append(f'    <circle cx="{px:.1f}" cy="{py:.1f}" r="3.8" fill="#f0abfc" class="peak"/>')

    # Y ticks
    y_ticks = [y_max, (y_max * 2) // 3, y_max // 3, 0]
    y_labels = [
        f'      <text x="56" y="72">{y_ticks[0]}</text>',
        f'      <text x="56" y="112">{y_ticks[1]}</text>',
        f'      <text x="56" y="152">{y_ticks[2]}</text>',
        f'      <text x="56" y="192">{y_ticks[3]}</text>',
    ]

    # X labels (6 spaced dates)
    x_indices = [0, 6, 12, 18, 24, n - 1]
    x_labels = []
    for idx in x_indices:
        if 0 <= idx < n:
            px = x0 + idx * step_x
            label = "Today" if idx == n - 1 else days[idx][0][5:]
            x_labels.append(f'      <text x="{px:.1f}" y="214">{html.escape(label)}</text>')

    total_30 = sum(counts)
    best_day = max(counts)
    u = html.escape(username)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 245" width="100%" height="100%">
  <defs>
    <linearGradient id="actBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#090c1e"/>
      <stop offset="100%" stop-color="#121432"/>
    </linearGradient>
    <linearGradient id="lineGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="50%" stop-color="#818cf8"/>
      <stop offset="100%" stop-color="#f0abfc"/>
    </linearGradient>
    <linearGradient id="areaGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#6366f1" stop-opacity="0.42"/>
      <stop offset="65%" stop-color="#38bdf8" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#090c1e" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="actBorder" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.55"/>
      <stop offset="50%" stop-color="#818cf8" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#f0abfc" stop-opacity="0.55"/>
    </linearGradient>
    <filter id="lineGlow" x="-10%" y="-20%" width="120%" height="140%">
      <feGaussianBlur stdDeviation="3.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <clipPath id="actClip">
      <rect x="2" y="2" width="896" height="241" rx="14"/>
    </clipPath>
  </defs>

  <style>
    .mono {{ font-family: 'Fira Code', 'JetBrains Mono', monospace; }}
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
    @keyframes sweepX {{
      0% {{ transform: translateX(0px); opacity: 0; }}
      10% {{ opacity: 0.55; }}
      90% {{ opacity: 0.55; }}
      100% {{ transform: translateX(780px); opacity: 0; }}
    }}
    @keyframes nodeBeat {{
      0%, 100% {{ r: 3.5; opacity: 0.85; }}
      50% {{ r: 5; opacity: 1; }}
    }}
    .scanner {{ animation: sweepX 6s linear infinite; }}
    .peak {{ animation: nodeBeat 2.4s ease-in-out infinite; }}
  </style>

  <g clip-path="url(#actClip)">
    <rect x="0" y="0" width="900" height="245" fill="url(#actBg)"/>

    <text x="32" y="34" fill="#a5b4fc" font-size="11.5" font-weight="700" letter-spacing="1.6" class="mono">COSMIC TELEMETRY // 30-DAY ACTIVITY CHART</text>
    <text x="868" y="34" fill="#94a3b8" font-size="11" text-anchor="end" class="mono">30D: <tspan fill="#7dd3fc">{total_30}</tspan>  •  PEAK: <tspan fill="#f0abfc">{best_day}/day</tspan>  •  YEAR: <tspan fill="#34d399">{year_total}</tspan></text>

    <g stroke="#312e81" stroke-width="0.9" stroke-dasharray="4 6" opacity="0.7">
      <line x1="68" y1="68" x2="868" y2="68"/>
      <line x1="68" y1="108" x2="868" y2="108"/>
      <line x1="68" y1="148" x2="868" y2="148"/>
      <line x1="68" y1="188" x2="868" y2="188"/>
    </g>

    <g fill="#64748b" font-size="10" text-anchor="end" class="mono">
{chr(10).join(y_labels)}
    </g>

    <path d="{area_d}" fill="url(#areaGrad)"/>
    <path d="{line_d}" fill="none" stroke="url(#lineGrad)" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round" filter="url(#lineGlow)"/>

{chr(10).join(peak_nodes)}

    <line x1="68" y1="60" x2="68" y2="192" stroke="#38bdf8" stroke-width="1.5" class="scanner"/>

    <g fill="#64748b" font-size="10" text-anchor="middle" class="mono">
{chr(10).join(x_labels)}
    </g>

    <text x="32" y="232" fill="#94a3b8" font-size="10.5" class="mono">
      USER: <tspan fill="#a5b4fc">@{u}</tspan> • AUTO-UPDATED DAILY
    </text>
    <text x="868" y="232" fill="#7dd3fc" font-size="10.5" text-anchor="end" class="mono">
      GITHUB CONTRIBUTIONS • LIVE TELEMETRY
    </text>
  </g>

  <rect x="2" y="2" width="896" height="241" rx="14" fill="none" stroke="url(#actBorder)" stroke-width="1.4"/>
</svg>
'''


def main() -> None:
    parser = argparse.ArgumentParser(description="Update Cosmic Orbit Activity Chart SVG")
    parser.add_argument("--username", default=os.environ.get("GITHUB_USER", "Anuragtiwari-agt"))
    parser.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "assets", "cosmic-activity-chart.svg"))
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN", "")
    days: list[tuple[str, int]] = []
    year_total = 0

    if token:
        try:
            days, year_total = fetch_contributions_graphql(args.username, token)
        except (urllib.error.URLError, KeyError, ValueError) as exc:
            print(f"Warning: GraphQL fetch failed ({exc}); using fallback data.")

    svg = render_chart_svg(args.username, days, year_total)
    out_path = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Updated {out_path}")


if __name__ == "__main__":
    main()
