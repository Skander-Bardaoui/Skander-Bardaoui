#!/usr/bin/env python3
"""Generate the profile-views chip SVG from the abacus view counter.

The visible chip is rebuilt on a schedule; views are counted by a 1x1
shields badge in the README that hits the abacus /hit endpoint on each
profile load. Reading /get here has no side effect, so refreshes never
inflate the number.
"""

import json
import os
import urllib.request

OUT_DIR = "dist"
READ_URL = "https://abacus.jasoncameron.dev/get/skander-bardaoui/profile-views"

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


def fetch_count():
    req = urllib.request.Request(READ_URL, headers={"User-Agent": "profile-views-chip"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    return int(data["value"])


def main():
    try:
        count = fetch_count()
    except Exception as exc:  # keep the previous chip if the counter is unreachable
        print(f"skip: could not read counter ({exc})")
        return

    label = f"{count:,}"
    width = 192
    svg = CHIP_TEMPLATE.format(width=width, inner=width - 1, value_x=width - 16, label=label)

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "views-chip.svg"), "w", encoding="utf-8") as fh:
        fh.write(svg)
    print(f"views chip generated: {label}")


if __name__ == "__main__":
    main()
