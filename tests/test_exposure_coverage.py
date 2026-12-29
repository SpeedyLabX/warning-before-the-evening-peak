import math
import sys
import unittest
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from exposure_coverage import (  # noqa: E402
    exposure_below_trigger,
    read_hourly,
    read_warned,
    score_warnings,
    station_days,
)


def day_of(day, values, station="A"):
    return [(station, datetime(2024, 6, day, hour), v) for hour, v in enumerate(values)]


# Worked by hand: day 1 is an exceedance (mean 30, exposure 24 x 15 = 360).
# Day 2 is an evening peak below the trigger (mean 15, exposure 6 x 30 = 180).
# Day 3 is clean.
READINGS = (
    day_of(1, [30.0] * 24) + day_of(2, [5.0] * 18 + [45.0] * 6) + day_of(3, [4.0] * 24)
)
KEY = {n: ("A", date(2024, 6, n)) for n in (1, 2, 3)}


class ExposureCoverageTest(unittest.TestCase):
    def test_daily_mean_and_exposure(self):
        days = station_days(READINGS)
        self.assertEqual(days[KEY[1]], (30.0, 360.0))
        self.assertEqual(days[KEY[2]], (15.0, 180.0))
        self.assertEqual(days[KEY[3]], (4.0, 0.0))

    def test_share_below_trigger(self):
        self.assertAlmostEqual(exposure_below_trigger(station_days(READINGS)), 1 / 3)

    def test_a_perfect_daily_label_still_misses_the_evening_peak(self):
        scores = score_warnings(station_days(READINGS), {KEY[1]})
        self.assertEqual(scores["day_recall"], 1)
        self.assertEqual(scores["matched_exposure_coverage"], 1)
        self.assertAlmostEqual(scores["exposure_coverage"], 2 / 3)

    def test_false_alarm(self):
        scores = score_warnings(station_days(READINGS), {KEY[1], KEY[3]})
        self.assertEqual(scores["precision"], 0.5)
        self.assertEqual(scores["critical_success_index"], 0.5)
        self.assertAlmostEqual(scores["alert_rate"], 2 / 3)

    def test_mean_equal_to_trigger_is_not_an_exceedance(self):
        days = station_days(day_of(1, [25.0] * 24))
        self.assertEqual(exposure_below_trigger(days), 1)

    def test_days_with_too_few_hours_are_dropped(self):
        self.assertEqual(len(station_days(day_of(1, [30.0] * 17))), 0)
        self.assertEqual(len(station_days(day_of(1, [30.0] * 18 + [math.nan] * 6))), 1)

    def test_bad_input_is_rejected(self):
        with self.assertRaises(ValueError):
            station_days(READINGS[:1] * 2)
        with self.assertRaises(ValueError):
            score_warnings(station_days(READINGS), {("B", date(2024, 6, 1))})

    def test_no_exposure_gives_nan(self):
        days = station_days(day_of(3, [4.0] * 24))
        self.assertTrue(math.isnan(exposure_below_trigger(days)))

    def test_synthetic_example(self):
        days = station_days(read_hourly(ROOT / "examples/synthetic_hourly.csv"))
        scores = score_warnings(days, read_warned(ROOT / "examples/synthetic_warned.csv"))
        self.assertEqual(len(days), 7)
        self.assertEqual(scores["day_recall"], 0.5)


if __name__ == "__main__":
    unittest.main()
