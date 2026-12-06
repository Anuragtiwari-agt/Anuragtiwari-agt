"""Generate a 3D isometric building skyline SVG for a complete 2-year (104-week) GitHub contribution chart."""

import argparse
import datetime
import html
import json
import math
import os
import urllib.error
import urllib.request


GRAPHQL_YEAR_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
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


def fetch_year_weeks(username: str, token: str, start_dt: datetime.datetime, end_dt: datetime.datetime) -> tuple[list[list[int]], int]:
    """Fetch weekly contribution counts (up to 53 weeks) for a 1-year window via GitHub GraphQL."""
    body = json.dumps({
        "query": GRAPHQL_YEAR_QUERY,
        "variables": {
            "login": username,
            "from": start_dt.strftime("%Y-%m-%dT00:00:00Z"),
            "to": end_dt.strftime("%Y-%m-%dT23:59:59Z"),
        },
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "CosmicSkyline2YrBot/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    cal = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = []
    for week in cal["weeks"]:
        days = [int(d["contributionCount"]) for d in week["contributionDays"]]
        while len(days) < 7:
            days.append(0)
        weeks.append(days[:7])
    return weeks, int(cal["totalContributions"])


def build_sample_2yr_weeks(num_weeks: int = 104) -> list[list[int]]:
    """Create a deterministic, natural-looking 104-week dataset for offline preview."""
    weeks = []
    for w in range(num_weeks):
        col = []
        for d in range(7):
            # Simulate realistic weekday/weekend rhythm + multi-month waves
            wave = math.sin(w * 0.22 + d * 0.4) + math.cos(w * 0.11 - d * 0.25)
            growth = (w / num_weeks) * 3.2
            weekend_penalty = -2.0 if d in (0, 6) else 1.2
            raw = wave * 2.1 + growth + weekend_penalty
            # Deterministic pseudo-spikes
            spike = 7 if ((w * 7 + d) % 37 == 0) else (4 if ((w * 11 + d) % 19 == 0) else 0)
            val = max(0, int(round(raw)) + spike)
            col.append(min(val, 16))
        weeks.append(col)
    return weeks


def tier_palette(count: int) -> tuple[str, str, str]:
    """Return (top_color, left_color, right_color) for a contribution count."""
    if count <= 0:
        return ("#171c3a", "#0f1329", "#0a0d1f")
    if count <= 2:
        return ("#38bdf8", "#0284c7", "#0369a1")
    if count <= 5:
        return ("#818cf8", "#4f46e5", "#3730a3")
    if count <= 9:
        return ("#c084fc", "#9333ea", "#6b21a8")
    return ("#00f5d4", "#a855f7", "#6d28d9")


def render_skyline_svg(username: str, weeks: list[list[int]], year1_total: int, year2_total: int) -> str:
    """Render the 2-year 3D isometric building skyline SVG."""
    weeks = weeks[-104:]
    while len(weeks) < 104:
        weeks.insert(0, [0] * 7)

    all_counts = [c for w in weeks for c in w]
    total_2yr = year1_total + year2_total if (year1_total or year2_total) else sum(all_counts)
    active_days = sum(1 for c in all_counts if c > 0)
    peak_day = max(all_counts) if all_counts else 0
    max_scale = max(peak_day, 10)

    width = 960
    height = 450

    # Isometric grid setup for 104 weeks x 7 days
    ox, oy = 176.0, 148.0
    ux, uy = 6.55, 2.25
    vx, vy = -11.8, 5.4
    dx_w, dy_w = 0.39 * ux, 0.39 * uy
    dx_d, dy_d = 0.39 * vx, 0.39 * vy

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">',
        '''  <defs>
    <radialGradient id="skyBg" cx="65%" cy="35%" r="80%">
      <stop offset="0%" stop-color="#191642"/>
      <stop offset="55%" stop-color="#0b0f24"/>
      <stop offset="100%" stop-color="#050712"/>
    </radialGradient>
    <linearGradient id="skyBorder" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.55"/>
      <stop offset="50%" stop-color="#818cf8" stop-opacity="0.6"/>
      <stop offset="100%" stop-color="#f0abfc" stop-opacity="0.55"/>
    </linearGradient>
    <filter id="beaconGlow" x="-100%" y="-100%" width="300%" height="300%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <clipPath id="skyClip">
      <rect x="2" y="2" width="956" height="446" rx="16"/>
    </clipPath>
  </defs>
  <style>
    .mono { font-family: 'Fira Code', 'JetBrains Mono', monospace; }
    .sans { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }
    @keyframes twinkle {
      0%, 100% { opacity: 0.25; }
      50% { opacity: 0.95; }
    }
    @keyframes spirePulse {
      0%, 100% { opacity: 0.55; r: 2.2; }
      50% { opacity: 1; r: 3.4; }
    }
    .s1 { animation: twinkle 3.2s ease-in-out infinite; }
    .s2 { animation: twinkle 4.5s ease-in-out infinite 1.1s; }
    .spire { animation: spirePulse 2.2s ease-in-out infinite; }
  </style>
  <g clip-path="url(#skyClip)">
    <rect x="0" y="0" width="960" height="450" fill="url(#skyBg)"/>

    <!-- Background Stars -->
    <g fill="#e2e8f0">
      <circle cx="95" cy="86" r="1.3" class="s1"/>
      <circle cx="240" cy="64" r="1.5" class="s2"/>
      <circle cx="430" cy="78" r="1.1" class="s1"/>
      <circle cx="620" cy="56" r="1.6" class="s2"/>
      <circle cx="880" cy="110" r="1.4" class="s1"/>
      <circle cx="60" cy="300" r="1.3" class="s2"/>
      <circle cx="910" cy="295" r="1.5" class="s1"/>
    </g>''',
    ]

    u = html.escape(username)
    parts.append(f'''
    <!-- Header -->
    <text x="34" y="38" fill="#a5b4fc" font-size="12" font-weight="700" letter-spacing="1.8" class="mono">COSMIC SKYLINE // 2-YEAR 3D BUILDING CHART (104 WEEKS)</text>
    <text x="34" y="57" fill="#64748b" font-size="11" class="mono">USER: <tspan fill="#7dd3fc">@{u}</tspan>  •  728 DAYS ISOMETRIC CONTRIBUTION METROPOLIS</text>

    <!-- Top-Right KPI Readout -->
    <text x="926" y="42" fill="#f8fafc" font-size="26" font-weight="800" text-anchor="end" class="sans">{total_2yr:,}</text>
    <text x="926" y="59" fill="#94a3b8" font-size="10.5" text-anchor="end" class="mono">2-YEAR CONTRIBUTIONS  •  <tspan fill="#34d399">{active_days} ACTIVE DAYS</tspan>  •  PEAK <tspan fill="#f0abfc">{peak_day}/DAY</tspan></text>
''')

    # Base Isometric Floor Platform + Year 1 / Year 2 Divider
    p00 = (ox - 12, oy - 6)
    p10 = (ox + 104 * ux + 8, oy + 104 * uy - 4)
    p11 = (ox + 104 * ux + 7 * vx + 6, oy + 104 * uy + 7 * vy + 10)
    p01 = (ox + 7 * vx - 12, oy + 7 * vy + 8)
    parts.append(
        f'    <polygon points="{p00[0]:.1f},{p00[1]:.1f} {p10[0]:.1f},{p10[1]:.1f} {p11[0]:.1f},{p11[1]:.1f} {p01[0]:.1f},{p01[1]:.1f}" '
        f'fill="#070a18" stroke="#312e81" stroke-width="1" opacity="0.9"/>'
    )

    # Mid-point Year 1 / Year 2 glowing boundary at week 52
    m_top = (ox + 51.5 * ux, oy + 51.5 * uy - 4)
    m_bot = (ox + 51.5 * ux + 6.5 * vx, oy + 51.5 * uy + 6.5 * vy + 6)
    parts.append(
        f'    <line x1="{m_top[0]:.1f}" y1="{m_top[1]:.1f}" x2="{m_bot[0]:.1f}" y2="{m_bot[1]:.1f}" '
        f'stroke="#38bdf8" stroke-width="1.3" stroke-dasharray="4 4" opacity="0.7"/>'
    )

    # Year Labels along bottom edge of floor
    y1_lbl = (ox + 24 * ux + 7.2 * vx, oy + 24 * uy + 7.2 * vy + 22)
    y2_lbl = (ox + 78 * ux + 7.2 * vx, oy + 78 * uy + 7.2 * vy + 22)
    parts.append(f'    <text x="{y1_lbl[0]:.1f}" y="{y1_lbl[1]:.1f}" fill="#7dd3fc" font-size="11" font-weight="700" text-anchor="middle" class="mono">◀ YEAR 1 (WEEKS 1–52)</text>')
    parts.append(f'    <text x="{y2_lbl[0]:.1f}" y="{y2_lbl[1]:.1f}" fill="#f0abfc" font-size="11" font-weight="700" text-anchor="middle" class="mono">YEAR 2 (WEEKS 53–104) ▶</text>')

    # Draw 3D isometric buildings back-to-front (w=0..103, d=0..6)
    beacons = []
    for w in range(104):
        for d in range(7):
            cnt = weeks[w][d]
            cx = ox + w * ux + d * vx
            cy = oy + w * uy + d * vy

            # Base diamond corners aligned to (ux, uy) and (vx, vy): top (back), right, bottom (front), left
            tx, ty = cx - dx_w - dx_d, cy - dy_w - dy_d
            rx, ry = cx + dx_w - dx_d, cy + dy_w - dy_d
            fx, fy = cx + dx_w + dx_d, cy + dy_w + dy_d
            lx, ly = cx - dx_w + dx_d, cy - dy_w + dy_d

            if cnt <= 0:
                h = 2.5
            else:
                h = 7.0 + (cnt / max_scale) * 76.0

            c_top, c_left, c_right = tier_palette(cnt)

            # Top cap lifted by h
            ttx, tty = tx, ty - h
            rrx, rry = rx, ry - h
            ffx, ffy = fx, fy - h
            llx, lly = lx, ly - h

            # Left face (front-left)
            parts.append(
                f'    <polygon points="{llx:.1f},{lly:.1f} {ffx:.1f},{ffy:.1f} {fx:.1f},{fy:.1f} {lx:.1f},{ly:.1f}" '
                f'fill="{c_left}" stroke="#050712" stroke-width="0.25"/>'
            )
            # Right face (front-right)
            parts.append(
                f'    <polygon points="{ffx:.1f},{ffy:.1f} {rrx:.1f},{rry:.1f} {rx:.1f},{ry:.1f} {fx:.1f},{fy:.1f}" '
                f'fill="{c_right}" stroke="#050712" stroke-width="0.25"/>'
            )
            # Top face
            parts.append(
                f'    <polygon points="{ttx:.1f},{tty:.1f} {rrx:.1f},{rry:.1f} {ffx:.1f},{ffy:.1f} {llx:.1f},{lly:.1f}" '
                f'fill="{c_top}" stroke="#050712" stroke-width="0.25"/>'
            )

            # Glowing spire on high-activity skyscrapers
            if cnt >= 10:
                mx = (ttx + ffx) * 0.5
                my = (tty + ffy) * 0.5
                beacons.append(f'    <circle cx="{mx:.1f}" cy="{my - 3:.1f}" r="2.5" fill="#00f5d4" filter="url(#beaconGlow)" class="spire"/>')

    parts.extend(beacons[:18])

    # Bottom Legend
    parts.append('''
    <!-- Legend -->
    <g transform="translate(34, 412)">
      <text x="0" y="12" fill="#94a3b8" font-size="10.5" class="mono">INTENSITY:</text>
      <rect x="82" y="2" width="12" height="12" rx="2" fill="#171c3a" stroke="#312e81" stroke-width="0.8"/>
      <text x="99" y="12" fill="#64748b" font-size="10" class="mono">0</text>
      <rect x="118" y="2" width="12" height="12" rx="2" fill="#38bdf8"/>
      <text x="135" y="12" fill="#7dd3fc" font-size="10" class="mono">1-2</text>
      <rect x="166" y="2" width="12" height="12" rx="2" fill="#818cf8"/>
      <text x="183" y="12" fill="#a5b4fc" font-size="10" class="mono">3-5</text>
      <rect x="214" y="2" width="12" height="12" rx="2" fill="#c084fc"/>
      <text x="231" y="12" fill="#e9d5ff" font-size="10" class="mono">6-9</text>
      <rect x="262" y="2" width="12" height="12" rx="2" fill="#00f5d4"/>
      <text x="279" y="12" fill="#00f5d4" font-size="10" class="mono">10+ spire</text>
    </g>
    <text x="926" y="424" fill="#64748b" font-size="10.5" text-anchor="end" class="mono">AUTO-SYNCED VIA .github/workflows/skyline-2yr.yml</text>
  </g>
  <rect x="2" y="2" width="956" height="446" rx="16" fill="none" stroke="url(#skyBorder)" stroke-width="1.5"/>
</svg>''')

    return "\n".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate 2-year 3D isometric building contribution skyline SVG")
    parser.add_argument("--username", default=os.environ.get("GITHUB_USER", "Anuragtiwari-agt"))
    parser.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "assets", "cosmic-skyline-2yr.svg"))
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN", "")
    weeks: list[list[int]] = []
    y1_total, y2_total = 0, 0

    if token:
        try:
            now = datetime.datetime.now(datetime.timezone.utc)
            y1_start = now - datetime.timedelta(days=729)
            y1_end = now - datetime.timedelta(days=366)
            y2_start = now - datetime.timedelta(days=365)
            y2_end = now
            w1, y1_total = fetch_year_weeks(args.username, token, y1_start, y1_end)
            w2, y2_total = fetch_year_weeks(args.username, token, y2_start, y2_end)
            weeks = (w1 + w2)[-104:]
        except (urllib.error.URLError, KeyError, ValueError) as exc:
            print(f"Warning: GraphQL 2-year fetch failed ({exc}); using sample skyline.")

    if not weeks:
        weeks = build_sample_2yr_weeks(104)

    svg = render_skyline_svg(args.username, weeks, y1_total, y2_total)
    out_path = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Generated 2-year 3D skyline SVG at {out_path}")


if __name__ == "__main__":
    main()
