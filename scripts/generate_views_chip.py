#!/usr/bin/env python3
"""Generate the profile-views chip SVG from GitHub repo traffic, cumulatively."""

import json
import os
import urllib.error
import urllib.request

OUT_DIR = "dist"
STATE_URL = "https://raw.githubusercontent.com/{repo}/output/views-state.json"
API_VIEWS = "https://api.github.com/repos/{repo}/traffic/views"

CHIP_TEMPLATE = '''<svg width="{width}" height="42" viewBox="0 0 {width} 42" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Profile views: {label}">
<defs>
  <linearGradient id="lv" x1="0" y1="0" x2="{width}" y2="42" gradientUnits="userSpaceOnUse">
    <stop stop-color="#08191D"/><stop offset="1" stop-color="#051114"/>
  </linearGradient>
</defs>
<rect x=".5" y=".5" width="{inner}" height="41" rx="9" fill="url(#lv)" stroke="#103B40"/>
<g transform="translate(16 13)" stroke="#22D3EE" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round">
  <path d="M1 8.5Q8.5 1.5 16 8.5Q8.5 15.5 1 8.5Z"/>
  <circle cx="8.5" cy="8.5" r="2.6"/>
</g>
<text x="44" y="26.5" font-family="Consolas, 'Courier New', monospace" font-size="11.5" letter-spacing="1.3" fill="#CBD5E1">PROFILE VIEWS</text>
<text x="{value_x}" y="27" text-anchor="end" font-family="Consolas, 'Courier New', monospace" font-size="14.5" font-weight="700" fill="#22D3EE">{label}</text>
</svg>
'''


def get_json(url, token):
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "profile-views-chip",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def get_previous_state(repo):
    try:
        with urllib.request.urlopen(STATE_URL.format(repo=repo), timeout=20) as resp:
            state = json.load(resp)
        return int(state.get("cumulative", 0)), state.get("last_date"), int(state.get("last_count", 0))
    except (urllib.error.URLError, urllib.error.HTTPError, ValueError):
        return None, None, 0


def main():
    token = os.environ["GITHUB_TOKEN"]
    repo = os.environ["GITHUB_REPOSITORY"]

    data = get_json(API_VIEWS.format(repo=repo), token)
    days = {d["timestamp"][:10]: int(d["count"]) for d in data.get("views", [])}

    cumulative, last_date, last_count = get_previous_state(repo)
    if cumulative is None:
        cumulative = sum(days.values())
        if days:
            last_date = max(days)
            last_count = days[last_date]
    else:
        if last_date in days:
            cumulative += days[last_date] - last_count
        for day in sorted(days):
            if last_date is None or day > last_date:
                cumulative += days[day]
                last_date = day
        if last_date in days:
            last_count = days[last_date]

    label = f"{cumulative:,}"
    width = 192
    svg = CHIP_TEMPLATE.format(width=width, inner=width - 1, value_x=width - 16, label=label)

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "views-chip.svg"), "w", encoding="utf-8") as fh:
        fh.write(svg)
    with open(os.path.join(OUT_DIR, "views-state.json"), "w", encoding="utf-8") as fh:
        json.dump({"cumulative": cumulative, "last_date": last_date, "last_count": last_count}, fh, indent=2)

    print(f"views chip generated: {label}")


if __name__ == "__main__":
    main()
