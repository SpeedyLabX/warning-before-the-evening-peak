"""Score air-quality warnings by the exposure they cover.

A small implementation of the paper's Equations 1 and 2, written for this
repository. It is not the pipeline that produced the published results.
Standard library only.

Usage:
    python src/exposure_coverage.py hourly.csv [--warned warned.csv]

hourly.csv has the columns station, timestamp (local standard time, ISO 8601, one
reading per clock hour) and pm25 (ug/m3). warned.csv has the columns station and
date; each warned day needs at least 18 valid hours.
"""

import argparse
import csv
import math
from collections import defaultdict
from datetime import date, datetime
from typing import NamedTuple

GUIDELINE = 15.0  # WHO 24-hour PM2.5 guideline, ug/m3
TRIGGER = 25.0  # daily-mean trigger used in the paper, ug/m3
MIN_HOURS = 18  # days with fewer valid hours are dropped


class StationDay(NamedTuple):
    mean: float  # daily mean, ug/m3
    exposure: float  # sum of max(hourly - guideline, 0), ug/m3 x hours


def station_days(readings, guideline=GUIDELINE, min_hours=MIN_HOURS):
    """Turn (station, datetime, pm25) readings into {(station, date): StationDay}."""
    hours = defaultdict(dict)
    for station, when, value in readings:
        if value is None or not math.isfinite(value):
            continue
        day = hours[station, when.date()]
        if when.hour in day:
            raise ValueError(f"more than one reading for {station} at {when}")
        day[when.hour] = value
    return {
        key: StationDay(
            sum(day.values()) / len(day),
            sum(max(value - guideline, 0.0) for value in day.values()),
        )
        for key, day in sorted(hours.items())
        if len(day) >= min_hours
    }


def _share(part, whole):
    return part / whole if whole else math.nan


def exposure_below_trigger(days, trigger=TRIGGER):
    """Share of exposure on days that a daily-mean trigger never labels."""
    total = sum(day.exposure for day in days.values())
    below = sum(day.exposure for day in days.values() if day.mean <= trigger)
    return _share(below, total)


def score_warnings(days, warned, trigger=TRIGGER):
    """Score a set of warned (station, date) keys. Unknown keys raise ValueError."""
    warned = set(warned)
    unknown = warned - days.keys()
    if unknown:
        names = ", ".join(f"{station} {day}" for station, day in sorted(unknown))
        raise ValueError(f"warned days without enough valid hours: {names}")
    exceeded = {key for key, day in days.items() if day.mean > trigger}
    caught = warned & exceeded

    def exposure(keys):
        return sum(days[key].exposure for key in keys)

    return {
        "day_recall": _share(len(caught), len(exceeded)),
        "matched_exposure_coverage": _share(exposure(caught), exposure(exceeded)),
        "exposure_coverage": _share(exposure(warned), exposure(days)),
        "precision": _share(len(caught), len(warned)),
        "critical_success_index": _share(len(caught), len(warned | exceeded)),
        "alert_rate": _share(len(warned), len(days)),
    }


def read_hourly(path):
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            text = row["pm25"].strip()
            value = float(text) if text else None
            yield row["station"], datetime.fromisoformat(row["timestamp"]), value


def read_warned(path):
    with open(path, newline="", encoding="utf-8") as handle:
        return {
            (row["station"], date.fromisoformat(row["date"]))
            for row in csv.DictReader(handle)
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("hourly", help="CSV with station, timestamp, pm25")
    parser.add_argument("--warned", help="CSV with station, date")
    parser.add_argument("--trigger", type=float, default=TRIGGER)
    parser.add_argument("--guideline", type=float, default=GUIDELINE)
    args = parser.parse_args()

    days = station_days(read_hourly(args.hourly), args.guideline)
    exceeded = sum(day.mean > args.trigger for day in days.values())
    print(f"station-days               {len(days)}")
    print(f"exceedance days            {exceeded}")
    print(f"exposure_below_trigger     {exposure_below_trigger(days, args.trigger):.1%}")
    if args.warned:
        scores = score_warnings(days, read_warned(args.warned), args.trigger)
        for name, value in scores.items():
            print(f"{name:<26} {value:.1%}")


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        raise SystemExit(f"error: {error}")
