"""Lab Access Window Cache."""
import argparse
import json
import sys
from pathlib import Path
from datetime import datetime, time, timedelta, timezone


def utc_clock(value):
    """Parse a timezone-qualified query and normalize it to UTC."""
    date = datetime.fromisoformat(value)
    if date.utcoffset() is None:
        raise ValueError("query time must carry a UTC offset")
    return date.astimezone(timezone.utc)


def decide(instant, windows):
    """Find the effective decision and its next boundary."""
    tomorrow = instant.date() + timedelta(days=1)
    for begin, end in windows:
        start = datetime.combine(instant.date(), begin, timezone.utc)
        stop = datetime.combine(instant.date(), end, timezone.utc)
        if instant < start:
            return False, start
        if instant < stop:
            return True, stop
    return False, datetime.combine(tomorrow, windows[0][0], timezone.utc)


def run(scenario):
    """Process ascending clock samples with one expiring policy cache."""
    windows = sorted((time.fromisoformat(a), time.fromisoformat(b)) for a, b in scenario["windows"])
    if not windows or any(a >= b or a.tzinfo or b.tzinfo for a, b in windows):
        raise ValueError("expected nonempty daily UTC windows")
    if any(left[1] >= right[0] for left, right in zip(windows, windows[1:])):
        raise ValueError("windows must be disjoint")
    previous, expiry = None, None
    records = []
    for value in scenario["queries"]:
        now = utc_clock(value)
        if previous is not None and now < previous:
            raise ValueError("queries must be in clock order")
        refresh = expiry is None or now >= expiry
        if refresh:
            allowed, expiry = decide(now, windows)
        records.append({"allowed": allowed, "expires": expiry.isoformat().replace("+00:00", "Z"),
                        "cache": "refresh" if refresh else "hit"})
        previous = now
    return records


def main():
    """Read one JSON scenario and print its result."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = run(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
