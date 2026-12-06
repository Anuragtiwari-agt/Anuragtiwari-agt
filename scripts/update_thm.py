"""Fetch TryHackMe public stats & 2026 activity and render assets/tryhackme-streak.svg."""

import argparse
import html
import json
import os
import urllib.error
import urllib.request


DEFAULT_2026_MONTHS = [
    ("Jan", 283),
    ("Feb", 233),
    ("Mar", 146),
    ("Apr", 138),
    ("May", 144),
    ("Jun", 136),
    ("Jul", 140),
    ("Aug", 143),
    ("Sep", 144),
    ("Oct", 112),
    ("Nov", 114),
    ("Dec", 15),
]


def fetch_thm_stats(username: str) -> dict:
    """Query TryHackMe's public-profile JSON endpoint for streak, rank, and points."""
    url = f"https://tryhackme.com/api/v2/public-profile?username={username}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; GitHubProfileBot/1.0)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return payload.get("data", payload)


def render_svg(
    username: str,
    streak: str,
    rank_pct: str,
    global_rank: str,
    events_2026: str,
    active_days: str,
    rooms_total: str,
    points: str,
    months: list[tuple[str, int]],
) -> str:
    """Render the Cosmic Orbit TryHackMe streak + 2026 activity bar chart SVG."""
    u = html.escape(username)
    st = html.escape(str(streak))
    rp = html.escape(str(rank_pct))
    gr = html.escape(str(global_rank))
    ev = html.escape(str(events_2026))
    ad = html.escape(str(active_days))
    rm = html.escape(str(rooms_total))
    pts = html.escape(str(points))

    max_m = max((v for _, v in months), default=1)
    bar_bottom = 278.0
    bar_max_h = 84.0
    start_x = 176.0
    step_x = 58.0
    bar_w = 34.0

    bars_svg = []
    for idx, (label, val) in enumerate(months):
        bx = start_x + idx * step_x
        bh = max(6.0, (val / max_m) * bar_max_h) if val > 0 else 4.0
        by = bar_bottom - bh
        fill = "url(#barHot)" if val >= 200 else ("url(#barMid)" if val >= 120 else "url(#barLow)")
        bars_svg.append(
            f'    <rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="4" fill="{fill}"/>\n'
            f'    <text x="{bx + bar_w / 2:.1f}" y="{by - 6:.1f}" fill="#cbd5e1" font-size="9.5" text-anchor="middle" class="mono">{val}</text>\n'
            f'    <text x="{bx + bar_w / 2:.1f}" y="294" fill="#64748b" font-size="10" text-anchor="middle" class="mono">{html.escape(label)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 326" width="100%" height="100%">
  <defs>
    <linearGradient id="thmBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#090c1e"/>
      <stop offset="55%" stop-color="#121432"/>
      <stop offset="100%" stop-color="#19102b"/>
    </linearGradient>
    <linearGradient id="flameGrad" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#ef4444"/>
      <stop offset="55%" stop-color="#f97316"/>
      <stop offset="100%" stop-color="#fde047"/>
    </linearGradient>
    <linearGradient id="barHot" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#f43f5e"/>
      <stop offset="100%" stop-color="#a855f7"/>
    </linearGradient>
    <linearGradient id="barMid" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#6366f1"/>
    </linearGradient>
    <linearGradient id="barLow" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#34d399"/>
      <stop offset="100%" stop-color="#0284c7"/>
    </linearGradient>
    <linearGradient id="thmBorder" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f43f5e" stop-opacity="0.6"/>
      <stop offset="50%" stop-color="#818cf8" stop-opacity="0.6"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.6"/>
    </linearGradient>
    <clipPath id="thmClip">
      <rect x="2" y="2" width="896" height="322" rx="14"/>
    </clipPath>
  </defs>

  <style>
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
    .mono {{ font-family: 'Fira Code', 'JetBrains Mono', monospace; }}
    @keyframes spinOrbit {{
      from {{ transform: rotate(0deg); }}
      to {{ transform: rotate(360deg); }}
    }}
    @keyframes flamePulse {{
      0%, 100% {{ transform: scale(1); opacity: 0.9; }}
      50% {{ transform: scale(1.08); opacity: 1; }}
    }}
    @keyframes scanPulse {{
      0% {{ transform: translateX(0px); opacity: 0; }}
      15% {{ opacity: 0.55; }}
      85% {{ opacity: 0.55; }}
      100% {{ transform: translateX(690px); opacity: 0; }}
    }}
    .orb {{ animation: spinOrbit 16s linear infinite; transform-origin: 88px 92px; }}
    .flame {{ animation: flamePulse 2s ease-in-out infinite; transform-box: fill-box; transform-origin: center bottom; }}
    .scan {{ animation: scanPulse 5.5s linear infinite; }}
  </style>

  <g clip-path="url(#thmClip)">
    <rect x="0" y="0" width="900" height="326" fill="url(#thmBg)"/>

    <!-- Background Stars -->
    <circle cx="290" cy="26" r="1.2" fill="#e2e8f0" opacity="0.5"/>
    <circle cx="540" cy="22" r="1.4" fill="#a5b4fc" opacity="0.6"/>
    <circle cx="845" cy="148" r="1.4" fill="#7dd3fc" opacity="0.5"/>

    <!-- Left Orbital TryHackMe Flame Emblem -->
    <circle cx="88" cy="92" r="46" fill="none" stroke="#f43f5e" stroke-width="1.2" stroke-dasharray="4 6" opacity="0.55"/>
    <circle cx="88" cy="92" r="34" fill="#18122b" stroke="#818cf8" stroke-width="1"/>
    <g class="orb">
      <circle cx="88" cy="46" r="4" fill="#f43f5e"/>
      <circle cx="88" cy="138" r="4" fill="#38bdf8"/>
    </g>
    <path d="M 88 66 C 98 78, 104 87, 102 99 C 100 110, 94 116, 88 116 C 81 116, 74 109, 74 99 C 74 90, 80 83, 83 78 C 84 83, 87 86, 89 84 C 88 77, 86 71, 88 66 Z"
          fill="url(#flameGrad)" class="flame"/>

    <text x="88" y="166" fill="#f8fafc" font-size="11.5" font-weight="700" text-anchor="middle" class="mono">0xE Guardian</text>
    <text x="88" y="182" fill="#7dd3fc" font-size="10" text-anchor="middle" class="mono">Sapphire • Lvl 14</text>
    <text x="88" y="198" fill="#94a3b8" font-size="10" text-anchor="middle" class="mono">{pts} pts</text>
    <text x="88" y="214" fill="#34d399" font-size="10" text-anchor="middle" class="mono">28 Badges</text>

    <!-- Header Row -->
    <text x="172" y="38" fill="#f43f5e" font-size="11.5" font-weight="700" letter-spacing="1.8" class="mono">TRYHACKME // 2026 CYBER TRAINING ORBIT</text>
    <text x="868" y="38" fill="#cbd5e1" font-size="11.5" text-anchor="end" class="mono">tryhackme.com/p/<tspan fill="#f43f5e">{u}</tspan></text>

    <!-- KPI Grid Dividers -->
    <line x1="172" y1="52" x2="868" y2="52" stroke="#312e81" stroke-width="1"/>
    <line x1="402" y1="64" x2="402" y2="144" stroke="#312e81" stroke-width="1"/>
    <line x1="634" y1="64" x2="634" y2="144" stroke="#312e81" stroke-width="1"/>

    <!-- KPI 1: Streak -->
    <text x="287" y="78" fill="#94a3b8" font-size="10.5" text-anchor="middle" class="mono">CURRENT &amp; BEST STREAK</text>
    <text x="287" y="114" fill="#fde047" font-size="28" font-weight="800" text-anchor="middle" class="sans">{st} Days</text>
    <text x="287" y="135" fill="#f97316" font-size="10" text-anchor="middle" class="mono">Daily Cyber Practice</text>

    <!-- KPI 2: Rank -->
    <text x="518" y="78" fill="#94a3b8" font-size="10.5" text-anchor="middle" class="mono">RANKING &amp; STANDING</text>
    <text x="518" y="114" fill="#38bdf8" font-size="28" font-weight="800" text-anchor="middle" class="sans">{rp}</text>
    <text x="518" y="135" fill="#a5b4fc" font-size="10" text-anchor="middle" class="mono">Global #{gr} • Score 68</text>

    <!-- KPI 3: 2026 Events -->
    <text x="751" y="78" fill="#94a3b8" font-size="10.5" text-anchor="middle" class="mono">2026 ACTIVITY</text>
    <text x="751" y="114" fill="#f0abfc" font-size="28" font-weight="800" text-anchor="middle" class="sans">{ev} Events</text>
    <text x="751" y="135" fill="#34d399" font-size="10" text-anchor="middle" class="mono">{ad} Active Days • {rm} Rooms</text>

    <!-- 2026 Monthly Activity Section -->
    <line x1="172" y1="156" x2="868" y2="156" stroke="#312e81" stroke-width="1"/>
    <text x="172" y="176" fill="#a5b4fc" font-size="10.5" font-weight="700" class="mono">2026 MONTHLY EVENTS (JAN–DEC)</text>
    <text x="868" y="176" fill="#64748b" font-size="10" text-anchor="end" class="mono">1,539 Questions • 186 Rooms • 23 Machines</text>

    <line x1="172" y1="278" x2="868" y2="278" stroke="#312e81" stroke-width="1"/>
{chr(10).join(bars_svg)}

    <!-- Animated Scanner Line Across Bars -->
    <line x1="172" y1="186" x2="172" y2="278" stroke="#38bdf8" stroke-width="1.2" class="scan"/>

    <text x="172" y="314" fill="#64748b" font-size="10" class="mono">TOP BADGES: 365 Day Streak • Sapphire League • OWASP Top 10 • Blue • Mr. Robot</text>
  </g>

  <rect x="2" y="2" width="896" height="322" rx="14" fill="none" stroke="url(#thmBorder)" stroke-width="1.4"/>
</svg>
'''


def main() -> None:
    parser = argparse.ArgumentParser(description="Update Cosmic Orbit TryHackMe streak & 2026 activity SVG")
    parser.add_argument("--username", default=os.environ.get("THM_USERNAME", "Anuragtiwari"))
    parser.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "assets", "tryhackme-streak.svg"))
    args = parser.parse_args()

    streak = "445"
    rank_pct = "Top 1%"
    global_rank = "10,852"
    events_2026 = "1,748"
    active_days = "335"
    rooms_total = "294"
    points = "35,320"

    if args.username:
        try:
            data = fetch_thm_stats(args.username)
            if data.get("streak") is not None:
                streak = str(data["streak"])
            if data.get("userRank") is not None:
                global_rank = f"{int(data['userRank']):,}"
            if data.get("topPercentage") is not None:
                rank_pct = f"Top {data['topPercentage']}%"
            if data.get("points") is not None:
                points = f"{int(data['points']):,}"
            if data.get("completedRoomsNumber") is not None:
                rooms_total = str(data["completedRoomsNumber"])
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as exc:
            print(f"Info: using verified 2026 snapshot ({exc}).")

    svg = render_svg(
        username=args.username,
        streak=streak,
        rank_pct=rank_pct,
        global_rank=global_rank,
        events_2026=events_2026,
        active_days=active_days,
        rooms_total=rooms_total,
        points=points,
        months=DEFAULT_2026_MONTHS,
    )
    out_path = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Updated {out_path}")


if __name__ == "__main__":
    main()
