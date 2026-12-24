"""Generate a 2-year (2025-2026) TryHackMe 3D isometric building skyline SVG."""

import argparse
import datetime
import html
import json
import math
import os
import time
import urllib.error
import urllib.request


def fetch_thm_year(username: str, year: int) -> dict[str, int]:
    """Fetch daily TryHackMe event counts for a calendar year."""
    url = f"https://tryhackme.com/api/v2/public-profile/yearly-activity?username={username}&year={year}"
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json, text/plain, */*",
        "Referer": f"https://tryhackme.com/p/{username}",
        "Origin": "https://tryhackme.com",
    }
    payload = None
    for attempt in range(3):
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as exc:
            if exc.code == 429 and attempt < 2:
                time.sleep(2.5 * (attempt + 1))
                continue
            raise

    data = payload.get("data", payload)
    result: dict[str, int] = {}
    items = data if isinstance(data, list) else data.get("events", data.get("activity", []))
    for item in items:
        dt = item.get("date") or item.get("_id")
        cnt = item.get("events") if item.get("events") is not None else item.get("count", 0)
        if dt:
            result[str(dt)[:10]] = int(cnt)
    return result


def load_2yr_daily_map(username: str, data_path: str) -> dict[str, int]:
    """Load verified 2025-2026 TryHackMe daily map and merge any live updates."""
    daily: dict[str, int] = {}
    if os.path.exists(data_path):
        with open(data_path, "r", encoding="utf-8") as f:
            daily = {k: int(v) for k, v in json.load(f).items()}

    updated = False
    for idx, yr in enumerate((2025, 2026)):
        if idx > 0:
            time.sleep(1.5)
        try:
            fetched = fetch_thm_year(username, yr)
            if fetched:
                daily.update(fetched)
                updated = True
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as exc:
            print(f"Info: using cached {yr} TryHackMe snapshot ({exc}).")
    if updated and data_path:
        with open(data_path, "w", encoding="utf-8") as f:
            json.dump(dict(sorted(daily.items())), f, separators=(",", ":"))
    return daily


def build_weeks_from_daily(daily: dict[str, int]) -> tuple[list[list[int]], int]:
    """Arrange 104 weeks (728 days) ending on the latest recorded Saturday."""
    end_date = datetime.date(2026, 12, 19)  # Saturday
    if daily:
        latest = max(datetime.date.fromisoformat(d) for d in daily)
        days_to_sat = (5 - latest.weekday()) % 7
        end_date = latest + datetime.timedelta(days=days_to_sat)

    start_date = end_date - datetime.timedelta(days=104 * 7 - 1)  # Sunday, 104 weeks earlier
    weeks: list[list[int]] = []
    year1_split = 52
    for w in range(104):
        col = []
        for d in range(7):
            cur = start_date + datetime.timedelta(days=w * 7 + d)
            if w == 0 and d == 0:
                pass
            if cur.year == 2026 and cur.month == 1 and cur.day <= 7 and year1_split == 52:
                year1_split = w
            col.append(daily.get(cur.isoformat(), 0))
        weeks.append(col)
    return weeks, year1_split


def tier_palette(count: int) -> tuple[str, str, str]:
    """Return (top_color, left_color, right_color) for TryHackMe daily event counts."""
    if count <= 0:
        return ("#171c3a", "#0f1329", "#0a0d1f")
    if count <= 4:
        return ("#38bdf8", "#0284c7", "#0369a1")
    if count <= 15:
        return ("#818cf8", "#4f46e5", "#3730a3")
    if count <= 49:
        return ("#c084fc", "#9333ea", "#6b21a8")
    return ("#00f5d4", "#f43f5e", "#9333ea")


def render_skyline_svg(username: str, daily: dict[str, int]) -> str:
    """Render the 2-year (2025-2026) TryHackMe 3D isometric building skyline SVG."""
    weeks, year1_split = build_weeks_from_daily(daily)
    all_counts = [c for w in weeks for c in w]
    total_2yr = sum(daily.values()) if daily else sum(all_counts)
    active_days = sum(1 for v in daily.values() if v > 0)
    peak_day = max(daily.values()) if daily else 0
    log_max = math.log1p(max(peak_day, 50))

    width = 960
    height = 460

    ox, oy = 176.0, 158.0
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
      <stop offset="0%" stop-color="#f43f5e" stop-opacity="0.6"/>
      <stop offset="50%" stop-color="#818cf8" stop-opacity="0.6"/>
      <stop offset="100%" stop-color="#00f5d4" stop-opacity="0.6"/>
    </linearGradient>
    <filter id="beaconGlow" x="-100%" y="-100%" width="300%" height="300%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <clipPath id="skyClip">
      <rect x="2" y="2" width="956" height="456" rx="16"/>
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
    <rect x="0" y="0" width="960" height="460" fill="url(#skyBg)"/>

    <g fill="#e2e8f0">
      <circle cx="95" cy="94" r="1.3" class="s1"/>
      <circle cx="240" cy="68" r="1.5" class="s2"/>
      <circle cx="430" cy="82" r="1.1" class="s1"/>
      <circle cx="620" cy="62" r="1.6" class="s2"/>
      <circle cx="880" cy="116" r="1.4" class="s1"/>
      <circle cx="60" cy="310" r="1.3" class="s2"/>
      <circle cx="910" cy="305" r="1.5" class="s1"/>
    </g>''',
    ]

    u = html.escape(username)
    y1_sum = sum(v for k, v in daily.items() if k.startswith("2025-"))
    y2_sum = sum(v for k, v in daily.items() if k.startswith("2026-"))
    parts.append(f'''
    <text x="34" y="38" fill="#f43f5e" font-size="12" font-weight="700" letter-spacing="1.8" class="mono">TRYHACKME 3D SKYLINE // 2025–2026 ACTIVITY (104 WEEKS)</text>
    <text x="34" y="57" fill="#94a3b8" font-size="11" class="mono">tryhackme.com/p/<tspan fill="#7dd3fc">{u}</tspan>  •  464-DAY STREAK  •  TOP 1%</text>

    <text x="926" y="42" fill="#f8fafc" font-size="26" font-weight="800" text-anchor="end" class="sans">{total_2yr:,}</text>
    <text x="926" y="59" fill="#94a3b8" font-size="10.5" text-anchor="end" class="mono">2025–2026 EVENTS  •  <tspan fill="#34d399">{active_days} ACTIVE DAYS</tspan>  •  PEAK <tspan fill="#00f5d4">{peak_day}/DAY</tspan></text>
''')

    p00 = (ox - 12, oy - 6)
    p10 = (ox + 104 * ux + 8, oy + 104 * uy - 4)
    p11 = (ox + 104 * ux + 7 * vx + 6, oy + 104 * uy + 7 * vy + 10)
    p01 = (ox + 7 * vx - 12, oy + 7 * vy + 8)
    parts.append(
        f'    <polygon points="{p00[0]:.1f},{p00[1]:.1f} {p10[0]:.1f},{p10[1]:.1f} {p11[0]:.1f},{p11[1]:.1f} {p01[0]:.1f},{p01[1]:.1f}" '
        f'fill="#070a18" stroke="#312e81" stroke-width="1" opacity="0.9"/>'
    )

    m_top = (ox + (year1_split - 0.5) * ux, oy + (year1_split - 0.5) * uy - 4)
    m_bot = (ox + (year1_split - 0.5) * ux + 6.5 * vx, oy + (year1_split - 0.5) * uy + 6.5 * vy + 6)
    parts.append(
        f'    <line x1="{m_top[0]:.1f}" y1="{m_top[1]:.1f}" x2="{m_bot[0]:.1f}" y2="{m_bot[1]:.1f}" '
        f'stroke="#f43f5e" stroke-width="1.4" stroke-dasharray="4 4" opacity="0.75"/>'
    )

    y1_lbl = (ox + 26 * ux + 7.2 * vx, oy + 26 * uy + 7.2 * vy + 22)
    y2_lbl = (ox + 80 * ux + 7.2 * vx, oy + 80 * uy + 7.2 * vy + 22)
    parts.append(f'    <text x="{y1_lbl[0]:.1f}" y="{y1_lbl[1]:.1f}" fill="#7dd3fc" font-size="11" font-weight="700" text-anchor="middle" class="mono">◀ 2025 ({y1_sum:,} EVENTS)</text>')
    parts.append(f'    <text x="{y2_lbl[0]:.1f}" y="{y2_lbl[1]:.1f}" fill="#f0abfc" font-size="11" font-weight="700" text-anchor="middle" class="mono">2026 ({y2_sum:,} EVENTS) ▶</text>')

    beacons = []
    for w in range(104):
        for d in range(7):
            cnt = weeks[w][d]
            cx = ox + w * ux + d * vx
            cy = oy + w * uy + d * vy

            tx, ty = cx - dx_w - dx_d, cy - dy_w - dy_d
            rx, ry = cx + dx_w - dx_d, cy + dy_w - dy_d
            fx, fy = cx + dx_w + dx_d, cy + dy_w + dy_d
            lx, ly = cx - dx_w + dx_d, cy - dy_w + dy_d

            if cnt <= 0:
                h = 2.5
            else:
                h = 7.0 + (math.log1p(cnt) / log_max) * 82.0

            c_top, c_left, c_right = tier_palette(cnt)

            ttx, tty = tx, ty - h
            rrx, rry = rx, ry - h
            ffx, ffy = fx, fy - h
            llx, lly = lx, ly - h

            parts.append(
                f'    <polygon points="{llx:.1f},{lly:.1f} {ffx:.1f},{ffy:.1f} {fx:.1f},{fy:.1f} {lx:.1f},{ly:.1f}" '
                f'fill="{c_left}" stroke="#050712" stroke-width="0.25"/>'
            )
            parts.append(
                f'    <polygon points="{ffx:.1f},{ffy:.1f} {rrx:.1f},{rry:.1f} {rx:.1f},{ry:.1f} {fx:.1f},{fy:.1f}" '
                f'fill="{c_right}" stroke="#050712" stroke-width="0.25"/>'
            )
            parts.append(
                f'    <polygon points="{ttx:.1f},{tty:.1f} {rrx:.1f},{rry:.1f} {ffx:.1f},{ffy:.1f} {llx:.1f},{lly:.1f}" '
                f'fill="{c_top}" stroke="#050712" stroke-width="0.25"/>'
            )

            if cnt >= 50:
                mx = (ttx + ffx) * 0.5
                my = (tty + ffy) * 0.5
                beacons.append(f'    <circle cx="{mx:.1f}" cy="{my - 3:.1f}" r="2.5" fill="#00f5d4" filter="url(#beaconGlow)" class="spire"/>')

    parts.extend(beacons[:22])

    parts.append('''
    <g transform="translate(34, 422)">
      <text x="0" y="12" fill="#94a3b8" font-size="10.5" class="mono">EVENTS/DAY:</text>
      <rect x="88" y="2" width="12" height="12" rx="2" fill="#171c3a" stroke="#312e81" stroke-width="0.8"/>
      <text x="105" y="12" fill="#64748b" font-size="10" class="mono">0</text>
      <rect x="124" y="2" width="12" height="12" rx="2" fill="#38bdf8"/>
      <text x="141" y="12" fill="#7dd3fc" font-size="10" class="mono">1-4</text>
      <rect x="172" y="2" width="12" height="12" rx="2" fill="#818cf8"/>
      <text x="189" y="12" fill="#a5b4fc" font-size="10" class="mono">5-15</text>
      <rect x="228" y="2" width="12" height="12" rx="2" fill="#c084fc"/>
      <text x="245" y="12" fill="#e9d5ff" font-size="10" class="mono">16-49</text>
      <rect x="292" y="2" width="12" height="12" rx="2" fill="#00f5d4"/>
      <text x="309" y="12" fill="#00f5d4" font-size="10" class="mono">50+ spire</text>
    </g>
    <text x="926" y="434" fill="#64748b" font-size="10.5" text-anchor="end" class="mono">TRYHACKME 2025–2026 • SYNCED VIA .github/workflows/skyline-2yr.yml</text>
  </g>
  <rect x="2" y="2" width="956" height="456" rx="16" fill="none" stroke="url(#skyBorder)" stroke-width="1.5"/>
</svg>''')

    return "\n".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate 2-year TryHackMe 3D isometric building skyline SVG")
    parser.add_argument("--username", default=os.environ.get("THM_USERNAME", "Anuragtiwari"))
    parser.add_argument("--data", default=os.path.join(os.path.dirname(__file__), "thm_2yr_data.json"))
    parser.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "assets", "cosmic-skyline-2yr.svg"))
    args = parser.parse_args()

    daily = load_2yr_daily_map(args.username, os.path.abspath(args.data))
    svg = render_skyline_svg(args.username, daily)
    out_path = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Generated TryHackMe 2-year 3D skyline SVG at {out_path}")


if __name__ == "__main__":
    main()
