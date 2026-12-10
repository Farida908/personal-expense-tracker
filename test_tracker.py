import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from tracker import calculate_stats, parse_amount, parse_date, read_expenses, save_expenses


class TrackerTests(unittest.TestCase):
    def test_parse_amount(self):
        self.assertEqual(parse_amount("12,50"), Decimal("12.50"))
        for bad in ("0", "-1", "abc", "1.234", "NaN"):
            with self.assertRaises(ValueError):
                parse_amount(bad)

    def test_dates(self):
        self.assertEqual(parse_date("2026-10-22"), "2026-10-22")
        with self.assertRaises(ValueError):
            parse_date("2026-02-30")

    def test_calculation(self):
        data = [
            {"date": "2026-10-21", "category": "food", "amount": Decimal("12.50"), "description": ""},
            {"date": "2026-10-22", "category": "travel", "amount": Decimal("7.50"), "description": ""},
        ]
        stats = calculate_stats(data)
        self.assertEqual(stats["total"], Decimal("20.00"))
        self.assertEqual(stats["average"], Decimal("10.00"))
        self.assertEqual(stats["by_category"]["food"], Decimal("12.50"))
        self.assertEqual(stats["biggest"]["category"], "food")

    def test_file_roundtrip(self):
        data = [{"date": "2026-10-22", "category": "clothes", "amount": Decimal("48"), "description": "pull"}]
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "expenses.csv"
            save_expenses(data, path)
            self.assertEqual(read_expenses(path), data)


if __name__ == "__main__":
    unittest.main()
