#!/usr/bin/env python3
"""
Fetch real GitHub contribution data for a user and save it as JSON.

This script scrapes GitHub's public contribution calendar
(no authentication or GitHub token required).

Output:
    data/contributions.json
"""

import datetime
import json
import os
import re
import sys

import requests
from bs4 import BeautifulSoup

# -------------------------------------------------------
# Configuration
# -------------------------------------------------------

USERNAME = os.environ.get("GH_PROFILE_USER", "dev-coder-mayank")

URL = f"https://github.com/users/dev-coder-mayank/contributions"

HERE = os.path.dirname(os.path.abspath(__file__))

OUT_PATH = os.path.join(
    HERE,
    "..",
    "data",
    "contributions.json"
)

HEADERS = {
    "User-Agent": "github-profile-readme-bot/1.0"
}


# -------------------------------------------------------
# Fetch Contribution Calendar
# -------------------------------------------------------

def fetch_days():
    response = requests.get(
        URL,
        headers=HEADERS,
        timeout=30
    )

    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    cells = soup.select("td.ContributionCalendar-day")

    if not cells:
        print("GitHub contribution calendar not found.")
        sys.exit(1)

    days = []

    for td in cells:

        date = td.get("data-date")

        if not date:
            continue

        tooltip = ""

        td_id = td.get("id")

        if td_id:
            tip = soup.find("tool-tip", attrs={"for": td_id})
            if tip:
                tooltip = tip.get_text(strip=True)

        if re.search(r"no contributions", tooltip, re.I):
            count = 0
        else:
            m = re.match(r"(\d+)", tooltip)
            count = int(m.group(1)) if m else 0

        days.append(
            {
                "date": date,
                "count": count,
            }
        )

    days.sort(key=lambda d: d["date"])

    return days


# -------------------------------------------------------
# Current Streak
# -------------------------------------------------------

def current_streak(days):

    idx = len(days) - 1

    if days[idx]["count"] == 0:
        idx -= 1

    streak = 0
    end = idx

    while idx >= 0 and days[idx]["count"] > 0:
        streak += 1
        idx -= 1

    if streak == 0:
        return {
            "length": 0,
            "start": None,
            "end": None,
        }

    return {
        "length": streak,
        "start": days[idx + 1]["date"],
        "end": days[end]["date"],
    }


# -------------------------------------------------------
# Longest Streak
# -------------------------------------------------------

def longest_streak(days):

    longest = 0
    run = 0

    start = None
    end = None

    run_start = 0

    for i, d in enumerate(days):

        if d["count"] > 0:

            if run == 0:
                run_start = i

            run += 1

            if run > longest:
                longest = run
                start = days[run_start]["date"]
                end = d["date"]

        else:
            run = 0

    return {
        "length": longest,
        "start": start,
        "end": end,
    }


# -------------------------------------------------------
# Monthly totals
# -------------------------------------------------------

def monthly_totals(days):

    totals = {}

    for d in days:

        month = d["date"][:7]

        totals.setdefault(month, 0)

        totals[month] += d["count"]

    return [
        {
            "month": month,
            "total": total,
        }
        for month, total in sorted(totals.items())
    ]


# -------------------------------------------------------
# Build Output JSON
# -------------------------------------------------------

def build(days):

    total = sum(d["count"] for d in days)

    active = sum(
        1
        for d in days
        if d["count"] > 0
    )

    best = max(days, key=lambda x: x["count"])

    return {

        "username": USERNAME,

        "generated_at":
            datetime.datetime.utcnow().strftime(
                "%Y-%m-%dT%H:%M:%SZ"
            ),

        "range": {
            "start": days[0]["date"],
            "end": days[-1]["date"],
        },

        "total_contributions": total,

        "active_days": active,

        "avg_per_active_day":
            round(total / active, 1)
            if active else 0,

        "current_streak":
            current_streak(days),

        "longest_streak":
            longest_streak(days),

        "best_day": {
            "date": best["date"],
            "count": best["count"],
        },

        "monthly":
            monthly_totals(days),

        "days":
            days,
    }


# -------------------------------------------------------
# Main
# -------------------------------------------------------

def main():

    print(f"Fetching contributions for {USERNAME}...")

    days = fetch_days()

    data = build(days)

    os.makedirs(
        os.path.dirname(OUT_PATH),
        exist_ok=True
    )

    with open(
        OUT_PATH,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            indent=2
        )

    print()

    print("Saved:", OUT_PATH)

    print("Total Contributions :", data["total_contributions"])
    print("Current Streak      :", data["current_streak"]["length"])
    print("Longest Streak      :", data["longest_streak"]["length"])
    print("Best Day            :", data["best_day"])


if __name__ == "__main__":
    main()
