"""Fetch TryHackMe public stats and render assets/tryhackme-streak.svg."""

import argparse
import html
import json
import os
import urllib.error
import urllib.request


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


def render_svg(username: str, streak: str, rank: str, points: str, level: str) -> str:
    """Render the Cosmic Orbit TryHackMe streak SVG."""
    u = html.escape(username)
    st = html.escape(str(streak))
    rk = html.escape(str(rank))
    pts = html.escape(str(points))
    lvl = html.escape(str(level))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 175" width="100%" height="100%">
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
    <linearGradient id="thmBorder" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f43f5e" stop-opacity="0.6"/>
      <stop offset="50%" stop-color="#818cf8" stop-opacity="0.6"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.6"/>
    </linearGradient>
    <clipPath id="thmClip">
      <rect x="2" y="2" width="896" height="171" rx="14"/>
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
    .orb {{ animation: spinOrbit 16s linear infinite; transform-origin: 96px 88px; }}
    .flame {{ animation: flamePulse 2s ease-in-out infinite; transform-box: fill-box; transform-origin: center bottom; }}
  </style>

  <g clip-path="url(#thmClip)">
    <rect x="0" y="0" width="900" height="175" fill="url(#thmBg)"/>

    <circle cx="290" cy="30" r="1.2" fill="#e2e8f0" opacity="0.5"/>
    <circle cx="540" cy="26" r="1.4" fill="#a5b4fc" opacity="0.6"/>
    <circle cx="790" cy="34" r="1.2" fill="#f0abfc" opacity="0.5"/>
    <circle cx="840" cy="142" r="1.4" fill="#7dd3fc" opacity="0.5"/>

    <circle cx="96" cy="88" r="46" fill="none" stroke="#f43f5e" stroke-width="1.2" stroke-dasharray="4 6" opacity="0.55"/>
    <circle cx="96" cy="88" r="34" fill="#18122b" stroke="#818cf8" stroke-width="1"/>
    <g class="orb">
      <circle cx="96" cy="42" r="4" fill="#f43f5e"/>
      <circle cx="96" cy="134" r="4" fill="#38bdf8"/>
    </g>
    <path d="M 96 62 C 106 74, 112 83, 110 95 C 108 106, 102 112, 96 112 C 89 112, 82 105, 82 95 C 82 86, 88 79, 91 74 C 92 79, 95 82, 97 80 C 96 73, 94 67, 96 62 Z"
          fill="url(#flameGrad)" class="flame"/>

    <text x="172" y="42" fill="#f43f5e" font-size="11.5" font-weight="700" letter-spacing="1.8" class="mono">TRYHACKME // CYBER TRAINING ORBIT</text>
    <text x="866" y="42" fill="#94a3b8" font-size="11.5" text-anchor="end" class="mono">@{u}</text>

    <line x1="172" y1="56" x2="866" y2="56" stroke="#312e81" stroke-width="1"/>
    <line x1="402" y1="70" x2="402" y2="148" stroke="#312e81" stroke-width="1"/>
    <line x1="634" y1="70" x2="634" y2="148" stroke="#312e81" stroke-width="1"/>

    <text x="287" y="84" fill="#94a3b8" font-size="11" text-anchor="middle" class="mono">CURRENT STREAK</text>
    <text x="287" y="122" fill="#fde047" font-size="30" font-weight="800" text-anchor="middle" class="sans">{st} Days</text>
    <text x="287" y="144" fill="#f97316" font-size="10.5" text-anchor="middle" class="mono">Daily Cyber Practice</text>

    <text x="518" y="84" fill="#94a3b8" font-size="11" text-anchor="middle" class="mono">GLOBAL RANK</text>
    <text x="518" y="122" fill="#38bdf8" font-size="30" font-weight="800" text-anchor="middle" class="sans">#{rk}</text>
    <text x="518" y="144" fill="#a5b4fc" font-size="10.5" text-anchor="middle" class="mono">TryHackMe Leaderboard</text>

    <text x="750" y="84" fill="#94a3b8" font-size="11" text-anchor="middle" class="mono">POINTS &amp; LEVEL</text>
    <text x="750" y="122" fill="#f0abfc" font-size="30" font-weight="800" text-anchor="middle" class="sans">{pts} pts</text>
    <text x="750" y="144" fill="#34d399" font-size="10.5" text-anchor="middle" class="mono">{lvl}</text>
  </g>

  <rect x="2" y="2" width="896" height="171" rx="14" fill="none" stroke="url(#thmBorder)" stroke-width="1.4"/>
</svg>
'''


def main() -> None:
    parser = argparse.ArgumentParser(description="Update Cosmic Orbit TryHackMe streak SVG")
    parser.add_argument("--username", default=os.environ.get("THM_USERNAME", "YOUR_THM_USERNAME"))
    parser.add_argument("--streak", default=None)
    parser.add_argument("--rank", default=None)
    parser.add_argument("--points", default=None)
    parser.add_argument("--level", default=None)
    parser.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "assets", "tryhackme-streak.svg"))
    args = parser.parse_args()

    streak, rank, points, level = "--", "--", "--", "Active Security Labs"
    if args.streak or args.rank or args.points:
        streak = args.streak or "--"
        rank = args.rank or "--"
        points = args.points or "--"
        level = args.level or "Active Security Labs"
    elif args.username and args.username != "YOUR_THM_USERNAME":
        try:
            data = fetch_thm_stats(args.username)
            streak = str(data.get("currentStreak", data.get("streak", "--")))
            rank = str(data.get("rank", "--"))
            points = str(data.get("points", "--"))
            lvl_num = data.get("level")
            level = f"Level {lvl_num}" if lvl_num is not None else "Active Security Labs"
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            print(f"Warning: could not fetch live TryHackMe stats ({exc}); keeping fallback values.")

    svg = render_svg(args.username, streak, rank, points, level)
    out_path = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Updated {out_path}")


if __name__ == "__main__":
    main()
