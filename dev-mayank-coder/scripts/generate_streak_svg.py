#!/usr/bin/env python3
"""
Generate an animated GitHub streak SVG.

Customized for:
    GitHub: dev-coder-mayank

Usage:
    python generate_streak_svg.py
    python generate_streak_svg.py dev-coder-mayank
    python generate_streak_svg.py dev-coder-mayank streak.svg
"""

import datetime
import json
import os
import sys
import urllib.request

# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

USER = sys.argv[1] if len(sys.argv) > 1 else "dev-coder-mayank"
OUT = sys.argv[2] if len(sys.argv) > 2 else "streak.svg"

API = f"https://github-contributions-api.jogruber.de/v4/{USER}?y=last"

# ---------------------------------------------------------
# Fetch Data
# ---------------------------------------------------------

def get_data(user):

    url = f"https://github-contributions-api.jogruber.de/v4/{user}?y=last"

    try:

        with urllib.request.urlopen(url, timeout=25) as r:
            return json.loads(r.read().decode())

    except Exception as e:

        here = os.path.dirname(os.path.abspath(__file__))
        local = os.path.join(here, "contrib.json")

        if os.path.exists(local):
            print("API unavailable. Using contrib.json.")
            with open(local, "r") as f:
                return json.load(f)

        raise e


data = get_data(USER)

contribs = data["contributions"]
total = data["total"]["lastYear"]

# ---------------------------------------------------------
# Layout
# ---------------------------------------------------------

CELL = 13
GAP = 3
RAD = 2.5

LEFT = 34
TOP = 24

EMPTY = "#161b22"
LOW = "#0e4429"
MID = "#006d32"
HIGH = "#26a641"
MAX = "#39d353"

FLASH = "#b4ffaa"

LABEL = "#7d8590"
TEXT = "#e6edf3"

COLORS = [
    EMPTY,
    LOW,
    MID,
    HIGH,
    MAX,
]

MONTHS = [
    "Jan","Feb","Mar","Apr","May","Jun",
    "Jul","Aug","Sep","Oct","Nov","Dec"
]

days = len(contribs)

weeks = (days + 6) // 7

WIDTH = LEFT + weeks * (CELL + GAP) + 8
HEIGHT = TOP + 7 * (CELL + GAP) + 28

# ---------------------------------------------------------
# Animation
# ---------------------------------------------------------

REVEAL = 3.6
DURATION = 0.55

max_order = (weeks - 1) + 6 * 0.55

labels = []
rects = []

start = datetime.date.fromisoformat(contribs[0]["date"])

last_month = None

for week in range(weeks):

    d = start + datetime.timedelta(days=week * 7)

    if d.month != last_month:
        last_month = d.month

        labels.append(
            f'<text class="label" '
            f'x="{LEFT + week*(CELL+GAP)}" '
            f'y="{TOP-8}">'
            f'{MONTHS[d.month-1]}'
            f'</text>'
        )

for name, row in [
    ("Mon",1),
    ("Wed",3),
    ("Fri",5)
]:
    labels.append(
        f'<text class="label" '
        f'x="2" '
        f'y="{TOP + row*(CELL+GAP)+CELL-2}">'
        f'{name}'
        f'</text>'
    )

# ---------------------------------------------------------
# Draw Squares
# ---------------------------------------------------------

for i, c in enumerate(contribs):

    week = i // 7
    row = i % 7

    level = c["level"]

    x = LEFT + week * (CELL + GAP)
    y = TOP + row * (CELL + GAP)

    delay = round(
        (week + row * 0.55) / max_order * REVEAL,
        3,
    )

    cls = "cell glow" if level else "cell"

    rects.append(
        f'<rect '
        f'class="{cls}" '
        f'x="{x}" '
        f'y="{y}" '
        f'width="{CELL}" '
        f'height="{CELL}" '
        f'rx="{RAD}" '
        f'fill="{COLORS[level]}" '
        f'style="animation-delay:{delay}s">'
        f'<title>{c["date"]} - {c["count"]} contributions</title>'
        f'</rect>'
    )

# ---------------------------------------------------------
# SVG
# ---------------------------------------------------------

svg = f'''<svg xmlns="http://www.w3.org/2000/svg"
width="{WIDTH}"
height="{HEIGHT}"
viewBox="0 0 {WIDTH} {HEIGHT}"
font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">

<style>

.label {{
fill:{LABEL};
font-size:13px;
font-weight:600;
}}

.total {{
fill:{TEXT};
font-size:15px;
font-weight:700;
}}

.cell {{
opacity:0;
transform-origin:center;
transform-box:fill-box;
animation:pop {DURATION}s ease-out both;
}}

.glow {{
animation:
pop {DURATION}s ease-out both,
flash {DURATION+0.15}s ease-out both;
}}

@keyframes pop {{
0% {{
opacity:0;
transform:scale(.2);
}}

60% {{
opacity:1;
transform:scale(1.15);
}}

100% {{
opacity:1;
transform:scale(1);
}}
}}

@keyframes flash {{
0% {{
filter:brightness(2.5);
}}

45% {{
filter:brightness(2.5);
}}

100% {{
filter:brightness(1);
}}
}}

@media (prefers-reduced-motion:reduce){{
.cell{{
opacity:1!important;
animation:none!important;
}}
}}

</style>

<rect width="{WIDTH}" height="{HEIGHT}" fill="none"/>

{''.join(labels)}

{''.join(rects)}

<text
class="total"
x="{LEFT}"
y="{HEIGHT-6}">
{USER} • {total:,} contributions in the last year
</text>

</svg>
'''

with open(OUT, "w", encoding="utf-8") as f:
    f.write(svg)

print(f"✓ Generated {OUT}")
print(f"✓ User : {USER}")
print(f"✓ Total Contributions : {total:,}")
