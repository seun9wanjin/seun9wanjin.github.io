"""Refresh the banner from a public pose and anonymous contribution counts."""
import argparse
import json
import re
from datetime import date, datetime, timezone
from html import unescape
from pathlib import Path
from urllib.request import Request, urlopen

from work_life_banner import render

USER = "seun9wanjin"
START = date(2026, 1, 1)
OUTPUT = Path(__file__).resolve().parents[1] / "work-life" / "activity.json"


def annual_counts(page: str, year: int) -> list[int]:
    """Reject incomplete calendars, incorrect years and ambiguous cell/tooltip pairs."""
    label = re.search(r'<h2\b[^>]*id="js-contribution-activity-description"[^>]*>(.*?)</h2>', page, re.S)
    match = label and re.fullmatch(
        rf"\s*([0-9,]+)\s+contributions?\s+in\s+{year}\s*", unescape(label[1])
    )
    if not match or f'data-url="/{USER}"' not in page:
        raise ValueError(f"Missing public calendar for {USER} in {year}")
    total = int(match[1].replace(",", ""))

    # Rows are grouped by weekday. Join exact tooltip counts to dates via element IDs.
    cells = re.findall(r'<td\b(?=[^>]*\sdata-date="([^"]+)")(?=[^>]*\sid="([^"]+)")[^>]*>', page)
    tips = re.findall(
        r'<tool-tip\b[^>]*\sfor="([^"]+)"[^>]*>\s*(No|[0-9,]+) contributions? on [^<]+</tool-tip>',
        page,
    )
    n = date(year, 12, 31).timetuple().tm_yday
    counts = {key: 0 if raw == "No" else int(raw.replace(",", "")) for key, raw in tips}
    calendar = {date.fromisoformat(day): key for day, key in cells}
    if (
        len(cells) != n or len(calendar) != n or len(tips) != n or len(counts) != n
        or any(day.year != year for day in calendar)
        or set(calendar.values()) != counts.keys() or sum(counts.values()) != total
    ):
        raise ValueError(f"Inconsistent GitHub calendar for {year}")
    return [counts[calendar[day]] for day in sorted(calendar)]


def fetch_year(year: int) -> list[int]:
    url = f"https://github.com/users/{USER}/contributions?from={year}-01-01&to={year}-12-31"
    request = Request(url, headers={"Accept-Language": "en", "User-Agent": "work-life-calendar/1.0"})
    with urlopen(request, timeout=25) as response:
        return annual_counts(response.read().decode("utf-8"), year)


def activity(through: date) -> dict:
    if through < START:
        raise ValueError("Check the runner clock")
    days = []
    for year in range(START.year, through.year + 1):
        days.extend(fetch_year(year))
    # A commit dated in another time zone may already count toward tomorrow.
    # Validate the full year first, then publish only through the UTC cutoff.
    days = days[:(through - START).days + 1]
    return {"start": START.isoformat(), "through": through.isoformat(), "days": days, "total": sum(days)}


def saved_activity():
    """A pose push can update the banner without waiting for the contribution service."""
    if OUTPUT.is_symlink() or OUTPUT.stat().st_size > 512000:
        raise ValueError("Unexpected calendar file")
    data = json.loads(OUTPUT.read_text(encoding="utf-8"))
    days = data["days"]
    if (data["start"] != START.isoformat() or not isinstance(days, list) or not days
            or len(days) != (date.fromisoformat(data["through"]) - START).days + 1
            or not all(type(n) is int and 0 <= n <= 1000000 for n in days)
            or type(data["total"]) is not int or data["total"] != sum(days)):
        raise ValueError("Invalid saved calendar")
    return data


def preset_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate preset field")
    return fields


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pose-only", action="store_true", help="Reuse the last public calendar")
    pose_only = parser.parse_args().pose_only
    data = saved_activity() if pose_only else activity(datetime.now(timezone.utc).date())
    pose = OUTPUT.with_name("life.json")
    if pose.is_symlink() or pose.stat().st_size > 64:
        raise ValueError("Expected a small pose preset")
    style = json.loads(pose.read_text(encoding="utf-8"), object_pairs_hook=preset_fields)
    if not isinstance(style, dict):
        raise ValueError("Expected an object with one pose")
    topics = OUTPUT.with_name("topics.json")
    if topics.is_symlink() or topics.stat().st_size > 32:
        raise ValueError("Expected a small topic mix")
    banner = render(data["total"], style, json.loads(topics.read_text(encoding="ascii")))
    files = {OUTPUT.with_name("header.svg"): banner}
    if not pose_only:
        files[OUTPUT] = json.dumps(data, separators=(",", ":")) + "\n"
    for path, text in files.items():
        if path.is_symlink():
            raise ValueError("Unexpected output location")
        if not path.is_file() or path.read_text(encoding="utf-8") != text:
            path.write_text(text, encoding="utf-8")
            print(f"Updated {path.name} through {data['through']} with {data['total']} contributions.")


if __name__ == "__main__":
    main()
