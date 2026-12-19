"""Tests for the CSV-backed expense tracker."""

import csv
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from expense_tracker import add_expense, load_expenses


class ExpenseTrackerTests(unittest.TestCase):
    def test_add_and_load_expense_persists_csv_fields(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data" / "expenses.csv"
            add_expense(path, Decimal("12.5"), "Food", "Lunch", "2026-12-19")
            self.assertEqual(
                load_expenses(path),
                [{"date": "2026-12-19", "amount": "12.50", "category": "Food", "note": "Lunch"}],
            )

    def test_load_rejects_malformed_csv_header(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "expenses.csv"
            path.write_text("wrong,header\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_expenses(path)


if __name__ == "__main__":
    unittest.main()
