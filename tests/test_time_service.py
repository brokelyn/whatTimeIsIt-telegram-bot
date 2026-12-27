from datetime import datetime, timedelta
from unittest import TestCase
from unittest.mock import patch

from src.service.time_service import TimeService


class TestTimeService(TestCase):
    def test_valid_times(self):
        for text, expected in [("0", 0), ("0005", 5), ("1337", 1337), ("2359", 2359)]:
            with self.subTest(text=text):
                self.assertEqual(TimeService.is_valid_time(text), expected)
                self.assertEqual(TimeService.is_valid_time(text, modulo=False), expected)

    def test_overflow_is_normalized_only_in_modulo_mode(self):
        for text, expected in [("1260", 1300), ("2361", 1), ("2400", 0), ("2515", 115)]:
            with self.subTest(text=text):
                self.assertEqual(TimeService.is_valid_time(text), expected)
                self.assertEqual(TimeService.is_valid_time(text, modulo=False), -1)

    def test_invalid_messages(self):
        for text in ("", "hello", "13:37", "-1", "12345"):
            with self.subTest(text=text):
                self.assertEqual(TimeService.is_valid_time(text), -1)

    def test_group_timezone_uses_the_offset_for_the_event_date(self):
        for month, hours in [(1, 1), (7, 2)]:
            with self.subTest(month=month):
                local = datetime(2024, month, 15, 13, 37)
                event = TimeService.datetime_apply_tz(local, "Europe/Berlin")
                self.assertEqual(event.replace(tzinfo=None), local)
                self.assertEqual(event.utcoffset(), timedelta(hours=hours))

    def test_group_time_can_cross_into_the_previous_day(self):
        utc = datetime(2024, 1, 1, 2, 30)
        local = TimeService.datetime_correct_tz(utc, "America/New_York")
        self.assertEqual(local, datetime(2023, 12, 31, 21, 30))

    @patch("src.service.time_service.datetime")
    def test_time_until_next_day(self, clock):
        for now, expected in [
            (datetime(2024, 2, 29), timedelta(days=1)),
            (datetime(2024, 12, 31, 23, 59, 59), timedelta(seconds=1)),
        ]:
            with self.subTest(now=now):
                clock.now.return_value = now
                self.assertEqual(TimeService.timedelta_until_next_day(), expected)
