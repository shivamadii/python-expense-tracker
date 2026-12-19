# Python Expense Tracker

A small command-line app for recording expenses in a local CSV file. It uses only Python's standard library—no packages or account required.

## Requirements

- Python 3.9 or newer

## Usage

```bash
# Record an expense (the date defaults to today)
python expense_tracker.py add --amount 12.50 --category Food --note "Lunch"

# List expenses
python expense_tracker.py list

# See totals by category
python expense_tracker.py summary
```

By default, records are stored in `expenses.csv` in the current directory. Choose another CSV file with the global `--file` option, which goes before the command:

```bash
python expense_tracker.py --file data/expenses.csv add --amount 42 --category Travel --date 2026-12-19
```

Amounts must be positive. Dates use `YYYY-MM-DD`. Keep your generated CSV file private if it contains personal spending details.

## Run the tests

```bash
python -m unittest -v
```

## Tech

Python · `argparse` · `csv` · `decimal`
