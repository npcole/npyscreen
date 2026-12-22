import datetime
import unittest
from types import SimpleNamespace

from npyscreen import MonthBox


class MonthNavigationTests(unittest.TestCase):
    def setUp(self):
        self.screen = SimpleNamespace(
            curses_pad=SimpleNamespace(getmaxyx=lambda: (24, 80)),
            widget_useable_space=lambda row, column: (24 - row, 80 - column),
        )

    def test_month_keys_move_to_adjacent_calendar_month(self):
        cases = [
            ("m", datetime.date(2026, 1, 5), datetime.date(2026, 2, 5)),
            ("m", datetime.date(2026, 3, 31), datetime.date(2026, 4, 30)),
            ("M", datetime.date(2026, 5, 15), datetime.date(2026, 4, 15)),
            ("M", datetime.date(2024, 3, 31), datetime.date(2024, 2, 29)),
            ("M", datetime.date(2026, 1, 10), datetime.date(2025, 12, 10)),
            ("m", datetime.date(2026, 12, 10), datetime.date(2027, 1, 10)),
        ]
        for key, initial, expected in cases:
            with self.subTest(key=key, initial=initial):
                widget = MonthBox(self.screen, value=initial)
                self.assertTrue(widget.handle_input(ord(key)))
                self.assertEqual(widget.value, expected)

    def test_month_keys_preserve_datetime_time_and_timezone(self):
        zone = datetime.timezone(datetime.timedelta(hours=8))
        initial = datetime.datetime(2026, 1, 31, 14, 25, 30, tzinfo=zone)
        widget = MonthBox(self.screen, value=initial, use_datetime=True)
        self.assertTrue(widget.handle_input(ord("m")))
        self.assertEqual(widget.value, initial.replace(month=2, day=28))
        self.assertIs(widget.value.tzinfo, zone)

    def test_month_keys_keep_empty_and_boundary_dates(self):
        for key, initial in (
            ("M", datetime.date.min),
            ("m", datetime.date.max),
            ("m", None),
            ("M", None),
        ):
            with self.subTest(key=key, initial=initial):
                widget = MonthBox(self.screen, value=initial)
                self.assertTrue(widget.handle_input(ord(key)))
                self.assertEqual(widget.value, initial)

    def test_day_week_and_year_keys_are_unchanged(self):
        widget = MonthBox(self.screen, value=datetime.date(2024, 2, 29))
        for key, expected in (
            ("d", datetime.date(2024, 3, 1)),
            ("D", datetime.date(2024, 2, 29)),
            ("w", datetime.date(2024, 3, 7)),
            ("W", datetime.date(2024, 2, 29)),
            ("y", datetime.date(2025, 2, 28)),
        ):
            with self.subTest(key=key):
                self.assertTrue(widget.handle_input(ord(key)))
                self.assertEqual(widget.value, expected)
