"""Generate an animated CSS-only SVG (blank -> fill -> tilt & extrude 3D) with <title> hover tooltips."""

import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import update_skyline_2yr as base


def render_animated_svg(username: str, daily: dict[str, int]) -> str:
    """Render pure-CSS animated 2-year skyline SVG (blank -> color fill -> rise into 3D)."""
    weeks, year1_split = base.build_weeks_from_daily(daily)
    all_counts = [c for w in weeks for c in w]
    total_2yr = sum(daily.values()) if daily else sum(all_counts)
    active_days = sum(1 for v in daily.values() if v > 0)
    peak_day = max(daily.values()) if daily else 0
    log_max = math.log1p(max(peak_day, 50))

    # Build date lookup matching build_weeks_from_daily
    import datetime
    end_date = datetime.date(2026, 12, 5)
    if daily:
        latest = max(datetime.date.fromisoformat(d) for d in daily)
        end_date = latest + datetime.timedelta(days=(5 - latest.weekday()) % 7)
    start_date = end_date - datetime.timedelta(days=104 * 7 - 1)

    width = 960
    height = 460
    ox, oy = 176.0, 158.0
    ux, uy = 6.55, 2.25
    vx, vy = -11.8, 5.4
    dx_w, dy_w = 0.39 * ux, 0.39 * uy
    dx_d, dy_d = 0.39 * vx, 0.39 * vy

    # Build 12-second looping CSS animation:
    # 0% - 8%: blank grid
    # 8% - 35%: staggered weekly color fill
    # 35% - 55%: tilt & rise into 3D skyline
    # 55% - 92%: hold full 3D skyline
    # 92% - 100%: fade back to blank for replay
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
    <clipPath id="skyClip">
      <rect x="2" y="2" width="956" height="456" rx="16"/>
    </clipPath>
  </defs>
  <style>
    .mono { font-family: 'Fira Code', 'JetBrains Mono', monospace; }
    .sans { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }
    @keyframes tiltBoard {
      0%, 48% { transform: translate(0px, -18px) skewX(8deg) scaleY(0.86); }
      100% { transform: translate(0px, 0px) skewX(0deg) scaleY(1); }
    }
    @keyframes fillIn {
      0% { opacity: 0; }
      100% { opacity: 1; }
    }
    @keyframes rise3D {
      0%, 52% { transform: scaleY(0.04); }
      100% { transform: scaleY(1); }
    }
    .board { animation: tiltBoard 4.8s cubic-bezier(0.22, 1, 0.36, 1) 1 both; transform-origin: 480px 260px; }
    .col-fill { animation: fillIn 0.45s ease-out 1 both; }
    .col-rise { animation: rise3D 4.8s cubic-bezier(0.22, 1, 0.36, 1) 1 both; transform-box: fill-box; transform-origin: center bottom; }
    .cell:hover polygon { filter: brightness(1.45); stroke: #00f5d4; stroke-width: 0.9; }
  </style>
  <g clip-path="url(#skyClip)">
    <rect x="0" y="0" width="960" height="460" fill="url(#skyBg)"/>''',
    ]

    parts.append(f'''
    <text x="34" y="38" fill="#f43f5e" font-size="12" font-weight="700" letter-spacing="1.8" class="mono">TRYHACKME 3D SKYLINE // 2025–2026 ANIMATED (104 WEEKS)</text>
    <text x="34" y="57" fill="#94a3b8" font-size="11" class="mono">tryhackme.com/p/{username} • BLANK → FILL → TILT &amp; 3D EXTRUDE</text>
    <text x="926" y="42" fill="#f8fafc" font-size="26" font-weight="800" text-anchor="end" class="sans">{total_2yr:,}</text>
    <text x="926" y="59" fill="#94a3b8" font-size="10.5" text-anchor="end" class="mono">2025–2026 EVENTS • <tspan fill="#34d399">{active_days} ACTIVE DAYS</tspan> • PEAK <tspan fill="#00f5d4">{peak_day}/DAY</tspan></text>
    <g class="board">
''')

    # Blank base grid (always visible from t=0)
    for w in range(104):
        for d in range(7):
            cx = ox + w * ux + d * vx
            cy = oy + w * uy + d * vy
            tx, ty = cx - dx_w - dx_d, cy - dy_w - dy_d
            rx, ry = cx + dx_w - dx_d, cy + dy_w - dy_d
            fx, fy = cx + dx_w + dx_d, cy + dy_w + dy_d
            lx, ly = cx - dx_w + dx_d, cy - dy_w + dy_d
            parts.append(
                f'      <polygon points="{tx:.1f},{ty:.1f} {rx:.1f},{ry:.1f} {fx:.1f},{fy:.1f} {lx:.1f},{ly:.1f}" '
                f'fill="#121633" stroke="#1e244d" stroke-width="0.35"/>'
            )

    # Colored fill & 3D rising buildings grouped by week for staggered fill (plays once and stays)
    for w in range(104):
        delay = 0.4 + (w / 104.0) * 1.9
        parts.append(f'      <g class="col-fill" style="animation-delay:{delay:.2f}s">')
        for d in range(7):
            cur = start_date + datetime.timedelta(days=w * 7 + d)
            cnt = weeks[w][d]
            if cnt <= 0:
                continue
            cx = ox + w * ux + d * vx
            cy = oy + w * uy + d * vy
            tx, ty = cx - dx_w - dx_d, cy - dy_w - dy_d
            rx, ry = cx + dx_w - dx_d, cy + dy_w - dy_d
            fx, fy = cx + dx_w + dx_d, cy + dy_w + dy_d
            lx, ly = cx - dx_w + dx_d, cy - dy_w + dy_d

            h = 7.0 + (math.log1p(cnt) / log_max) * 82.0
            c_top, c_left, c_right = base.tier_palette(cnt)
            ttx, tty = tx, ty - h
            rrx, rry = rx, ry - h
            ffx, ffy = fx, fy - h
            llx, lly = lx, ly - h

            day_name = cur.strftime("%a, %b %d, %Y")
            parts.append(f'        <g class="cell col-rise"><title>{day_name} — {cnt} TryHackMe event{"s" if cnt != 1 else ""}</title>')
            parts.append(
                f'          <polygon points="{llx:.1f},{lly:.1f} {ffx:.1f},{ffy:.1f} {fx:.1f},{fy:.1f} {lx:.1f},{ly:.1f}" fill="{c_left}"/>'
            )
            parts.append(
                f'          <polygon points="{ffx:.1f},{ffy:.1f} {rrx:.1f},{rry:.1f} {rx:.1f},{ry:.1f} {fx:.1f},{fy:.1f}" fill="{c_right}"/>'
            )
            parts.append(
                f'          <polygon points="{ttx:.1f},{tty:.1f} {rrx:.1f},{rry:.1f} {ffx:.1f},{ffy:.1f} {llx:.1f},{lly:.1f}" fill="{c_top}"/>'
            )
            parts.append('        </g>')
        parts.append('      </g>')

    parts.append('''    </g>
  </g>
  <rect x="2" y="2" width="956" height="456" rx="16" fill="none" stroke="url(#skyBorder)" stroke-width="1.5"/>
</svg>''')
    return "\n".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate animated 2-year TryHackMe 3D skyline SVG")
    parser.add_argument("--username", default="Anuragtiwari")
    parser.add_argument("--data", default=os.path.join(os.path.dirname(__file__), "thm_2yr_data.json"))
    parser.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "assets", "cosmic-skyline-2yr-animated.svg"))
    args = parser.parse_args()

    with open(os.path.abspath(args.data), "r", encoding="utf-8") as f:
        daily = {k: int(v) for k, v in json.load(f).items()}

    svg = render_animated_svg(args.username, daily)
    out_path = os.path.abspath(args.out)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Generated animated SVG at {out_path}")


if __name__ == "__main__":
    main()
