import html
import json
import math
import os
import urllib.request
from datetime import datetime, timedelta, timezone

# ---------------- CONFIGURATION ----------------
USERNAME = os.getenv("GITHUB_USERNAME", "revin00765432-bit")
DISPLAY_NAME = "REVIN SAMUEL"
CITY_NAME = "Penang"
LATITUDE = 5.4141
LONGITUDE = 100.3288
UTC_OFFSET_HOURS = 8  # Malaysia (UTC+8)
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")

# Colors for language / BI books on the shelf
LANG_COLORS = {
    "Python": "#3572A5",
    "SQL": "#e38c00",
    "TSQL": "#e38c00",
    "PLpgSQL": "#336791",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "C++": "#f34b7d",
    "MATLAB": "#e16737",
    "Jupyter Notebook": "#DA5B0B",
    "Power BI": "#F2C811",
    "Apps Script": "#0F9D58",
}

FALLBACK_BOOKS = ["SQL", "Python", "Power BI", "Apps Script", "C++"]


def fetch_json(url, headers=None):
    req_headers = {"User-Agent": "pixel-workspace-generator"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_weather():
    """Fetch live weather from Open-Meteo (free, no API key)."""
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={LATITUDE}&longitude={LONGITUDE}"
        f"&current=temperature_2m,weather_code,is_day"
    )
    try:
        data = fetch_json(url).get("current", {})
        return {
            "temp": round(data.get("temperature_2m", 29)),
            "code": int(data.get("weather_code", 0)),
            "is_day": bool(data.get("is_day", 1)),
        }
    except Exception:
        return {"temp": 29, "code": 0, "is_day": False}


def get_github_data():
    """Fetch recent commits, top languages, and basic stats."""
    headers = {"Accept": "application/vnd.github+json"}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    commits = []
    lang_counts = {}

    try:
        events = fetch_json(
            f"https://api.github.com/users/{USERNAME}/events/public?per_page=30",
            headers,
        )
        for ev in events:
            if ev.get("type") == "PushEvent":
                repo = ev.get("repo", {}).get("name", "").split("/")[-1]
                for c in ev.get("payload", {}).get("commits", []):
                    msg = c.get("message", "").splitlines()[0]
                    line = f"{repo}: {msg}"
                    commits.append(line[:42])
                    if len(commits) >= 6:
                        break
            if len(commits) >= 6:
                break
    except Exception:
        pass

    try:
        repos = fetch_json(
            f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated",
            headers,
        )
        for r in repos:
            lang = r.get("language")
            if lang:
                lang_counts[lang] = lang_counts.get(lang, 0) + 1
    except Exception:
        pass

    if not commits:
        commits = [
            "sql-hospitality: feat(cte): QoQ retention",
            "stra-compliance: fix(pandas): 180d cap",
            "bakery-storefront: perf(cache): onEdit",
            "bi-portfolio: feat(looker): KPI cards",
            "weekly-report: chore(automate): PDF flow",
        ]

    top_langs = [k for k, _ in sorted(lang_counts.items(), key=lambda x: -x[1])[:6]]
    for b in FALLBACK_BOOKS:
        if len(top_langs) < 6 and b not in top_langs:
            top_langs.append(b)

    return commits[:6], top_langs[:6]


def build_window_scene(weather):
    is_day = weather["is_day"]
    code = weather["code"]
    is_rain = code >= 51
    is_cloudy = code in (2, 3, 45, 48) or is_rain

    sky = "#2b4c7e" if (is_day and not is_rain) else ("#1f2c3d" if is_rain else "#0c1426")
    parts = [f'<rect x="52" y="56" width="144" height="104" fill="{sky}"/>']

    if is_day and not is_rain:
        # Pixel sun
        parts.append('<rect x="156" y="70" width="20" height="20" fill="#ffd166"/>')
    else:
        # Pixel crescent moon + twinkling stars
        parts.append('<rect x="156" y="68" width="16" height="16" fill="#f8fafc"/>')
        parts.append('<rect x="162" y="68" width="10" height="10" fill="' + sky + '"/>')
        for sx, sy, dur in [(68, 72, "2.5s"), (96, 86, "3.2s"), (130, 70, "2.8s"), (78, 114, "3.6s")]:
            parts.append(
                f'<rect x="{sx}" y="{sy}" width="4" height="4" fill="#e2e8f0">'
                f'<animate attributeName="opacity" values="0.2;1;0.2" dur="{dur}" repeatCount="indefinite"/>'
                f"</rect>"
            )

    if is_cloudy:
        parts.append('<rect x="66" y="88" width="44" height="12" fill="#64748b"/>')
        parts.append('<rect x="74" y="80" width="28" height="8" fill="#94a3b8"/>')
        parts.append('<rect x="122" y="102" width="48" height="12" fill="#475569"/>')

    if is_rain:
        for rx, delay in [(70, "0s"), (94, "0.4s"), (118, "0.2s"), (144, "0.6s"), (168, "0.3s")]:
            parts.append(
                f'<rect x="{rx}" y="104" width="3" height="10" fill="#60a5fa">'
                f'<animate attributeName="y" values="98;148" dur="0.9s" begin="{delay}" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="1;0" dur="0.9s" begin="{delay}" repeatCount="indefinite"/>'
                f"</rect>"
            )

    # Distant city silhouette
    for bx, bw, bh in [(56, 22, 26), (82, 18, 38), (104, 24, 22), (134, 20, 34), (160, 28, 28)]:
        parts.append(f'<rect x="{bx}" y="{160 - bh}" width="{bw}" height="{bh}" fill="#131c2e"/>')

    # Window panes & sill
    parts.append('<rect x="122" y="56" width="6" height="104" fill="#1e293b"/>')
    parts.append('<rect x="52" y="106" width="144" height="6" fill="#1e293b"/>')
    parts.append('<rect x="46" y="50" width="156" height="6" fill="#334155"/>')
    parts.append('<rect x="46" y="160" width="156" height="10" fill="#9a6b4c"/>')
    return "\n  ".join(parts)


def build_bookshelf(langs):
    parts = [
        '<rect x="580" y="128" width="152" height="10" fill="#7c4d32"/>',
        '<rect x="580" y="138" width="152" height="4" fill="#4e2e1d"/>',
    ]
    x = 590
    heights = [34, 28, 36, 30, 34, 26]
    for i, lang in enumerate(langs[:6]):
        color = LANG_COLORS.get(lang, "#60a5fa")
        h = heights[i % len(heights)]
        y = 128 - h
        parts.append(f'<rect x="{x}" y="{y}" width="18" height="{h}" fill="{color}"/>')
        parts.append(f'<rect x="{x + 3}" y="{y + 6}" width="12" height="4" fill="#ffffff" opacity="0.35"/>')
        x += 22
    return "\n  ".join(parts)


def build_clock(now):
    cx, cy = 656, 62
    hour_ang = math.radians(((now.hour % 12) + now.minute / 60.0) * 30 - 90)
    min_ang = math.radians(now.minute * 6 - 90)

    hx = round(cx + math.cos(hour_ang) * 11)
    hy = round(cy + math.sin(hour_ang) * 11)
    mx = round(cx + math.cos(min_ang) * 16)
    my = round(cy + math.sin(min_ang) * 16)

    return f"""
  <circle cx="{cx}" cy="{cy}" r="24" fill="#cbd5e1" stroke="#334155" stroke-width="4"/>
  <circle cx="{cx}" cy="{cy}" r="20" fill="#f8fafc"/>
  <line x1="{cx}" y1="{cy}" x2="{hx}" y2="{hy}" stroke="#0f172a" stroke-width="3" stroke-linecap="square"/>
  <line x1="{cx}" y1="{cy}" x2="{mx}" y2="{my}" stroke="#334155" stroke-width="2" stroke-linecap="square"/>
  <rect x="{cx - 2}" y="{cy - 2}" width="4" height="4" fill="#0f172a"/>
"""


def generate_svg():
    now = datetime.now(timezone(timedelta(hours=UTC_OFFSET_HOURS)))
    weather = get_weather()
    commits, langs = get_github_data()

    commit_lines = []
    y = 122
    for idx, line in enumerate(commits):
        color = "#4ade80" if idx == 0 else "#94a3b8"
        commit_lines.append(
            f'<text x="272" y="{y}" fill="{color}" font-family="monospace" font-size="11">'
            f"{html.escape(line)}</text>"
        )
        y += 16

    weather_label = f"{CITY_NAME} · {weather['temp']}°C · {now.strftime('%H:%M')} MYT"

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="310" viewBox="0 0 840 310" shape-rendering="crispEdges">
  <!-- Room Background & Floor -->
  <rect width="840" height="310" rx="14" fill="#0f172a"/>
  <rect x="0" y="254" width="840" height="56" fill="#1e293b"/>
  <rect x="0" y="254" width="840" height="4" fill="#334155"/>

  <!-- Wall Nameplate -->
  <rect x="278" y="34" width="234" height="38" fill="#f8fafc" stroke="#334155" stroke-width="4"/>
  <text x="395" y="59" text-anchor="middle" fill="#0f172a" font-family="monospace" font-size="20" font-weight="bold" letter-spacing="2">{html.escape(DISPLAY_NAME)}</text>

  <!-- Live Weather Window -->
  {build_window_scene(weather)}

  <!-- Live Local Wall Clock -->
  {build_clock(now)}

  <!-- Programming Language Bookshelf -->
  {build_bookshelf(langs)}

  <!-- Potted Pixel Plant -->
  <rect x="116" y="226" width="32" height="28" fill="#b45309"/>
  <rect x="112" y="220" width="40" height="8" fill="#d97706"/>
  <rect x="128" y="182" width="8" height="38" fill="#15803d"/>
  <rect x="112" y="192" width="16" height="8" fill="#22c55e"/>
  <rect x="136" y="186" width="18" height="8" fill="#22c55e"/>
  <rect x="116" y="206" width="12" height="8" fill="#16a34a"/>
  <rect x="136" y="202" width="14" height="8" fill="#16a34a"/>

  <!-- Desk -->
  <rect x="220" y="218" width="350" height="12" fill="#8c5a3c"/>
  <rect x="220" y="230" width="350" height="6" fill="#5c3a24"/>
  <rect x="240" y="236" width="14" height="44" fill="#5c3a24"/>
  <rect x="536" y="236" width="14" height="44" fill="#5c3a24"/>

  <!-- Monitor & Live Git Commits -->
  <rect x="254" y="88" width="282" height="126" fill="#334155"/>
  <rect x="262" y="96" width="266" height="110" fill="#0b101b"/>
  <text x="272" y="108" fill="#38bdf8" font-family="monospace" font-size="10">$ git log --oneline -n 6</text>
  {"".join(commit_lines)}
  <rect x="272" y="194" width="7" height="9" fill="#4ade80">
    <animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/>
  </rect>
  <!-- Monitor Stand -->
  <rect x="382" y="214" width="26" height="6" fill="#475569"/>

  <!-- Steaming Coffee Mug -->
  <rect x="526" y="200" width="16" height="18" fill="#f8fafc"/>
  <rect x="542" y="204" width="5" height="10" fill="none" stroke="#f8fafc" stroke-width="2"/>
  <rect x="532" y="190" width="3" height="6" fill="#cbd5e1">
    <animate attributeName="y" values="194;184" dur="2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.7;0" dur="2s" repeatCount="indefinite"/>
  </rect>

  <!-- Sleeping Orange Pixel Cat -->
  <rect x="646" y="242" width="54" height="16" fill="#f59e0b"/>
  <rect x="688" y="232" width="20" height="20" fill="#f59e0b"/>
  <rect x="690" y="226" width="6" height="6" fill="#f59e0b"/>
  <rect x="702" y="226" width="6" height="6" fill="#f59e0b"/>
  <rect x="636" y="250" width="14" height="6" fill="#d97706"/>
  <text x="712" y="224" fill="#94a3b8" font-family="monospace" font-size="14">z
    <animate attributeName="y" values="226;210" dur="2.6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.9;0" dur="2.6s" repeatCount="indefinite"/>
  </text>

  <!-- Status Footer -->
  <text x="24" y="294" fill="#64748b" font-family="monospace" font-size="11">{html.escape(weather_label)}</text>
  <text x="816" y="294" text-anchor="end" fill="#64748b" font-family="monospace" font-size="11">books: {", ".join(langs[:5])}</text>
</svg>
"""

    os.makedirs("assets", exist_ok=True)
    with open("assets/workspace.svg", "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    generate_svg()
