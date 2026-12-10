# Personal Expense Tracker

Python CLI tool to track personal expenses in CHF, save them in CSV, and compute category breakdown, total, average, and biggest expense.

## Run on Windows

`py tracker.py` (or double-click `start_expense_tracker.bat`).

The app stores user data in `expenses.csv` (ignored by git). `sample_expenses.csv` contains fake example expenses only.

## Tests

`py -m unittest test_tracker.py -v`

Tech: Python standard library, Decimal, CSV, datetime, unittest. No dependencies.
