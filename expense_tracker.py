"""A small command-line expense tracker backed by a CSV file."""

import argparse
import csv
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

FIELDNAMES = ("date", "amount", "category", "note")
CENT = Decimal("0.01")


def positive_amount(value: str) -> Decimal:
    try:
        amount = Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)
    except InvalidOperation as error:
        raise argparse.ArgumentTypeError("amount must be a valid number") from error
    if not amount.is_finite() or amount <= 0:
        raise argparse.ArgumentTypeError("amount must be greater than zero")
    return amount


def iso_date(value: str) -> str:
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError as error:
        raise argparse.ArgumentTypeError("date must use YYYY-MM-DD format") from error


def load_expenses(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != list(FIELDNAMES):
            raise ValueError(f"{path} is not a valid expense file")
        rows = list(reader)
    if any(None in row or any(row.get(field) is None for field in FIELDNAMES) for row in rows):
        raise ValueError(f"{path} contains an invalid row")
    return rows


def add_expense(path: Path, amount: Decimal, category: str, note: str, expense_date: str) -> None:
    rows = load_expenses(path)
    rows.append({"date": expense_date, "amount": f"{amount:.2f}", "category": category.strip(), "note": note.strip()})
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


def print_expenses(rows: list[dict[str, str]]) -> None:
    if not rows:
        print("No expenses recorded yet.")
        return
    print(f"{'DATE':<12} {'AMOUNT':>10}  {'CATEGORY':<18} NOTE")
    print("-" * 64)
    for row in sorted(rows, key=lambda item: (item["date"], item["category"].casefold())):
        print(f"{row['date']:<12} {Decimal(row['amount']):>10.2f}  {row['category']:<18} {row['note']}")


def print_summary(rows: list[dict[str, str]]) -> None:
    if not rows:
        print("No expenses recorded yet.")
        return
    totals: dict[str, Decimal] = {}
    for row in rows:
        category = row["category"]
        totals[category] = totals.get(category, Decimal("0")) + Decimal(row["amount"])
    print("Spending by category:")
    for category, total in sorted(totals.items(), key=lambda item: (-item[1], item[0].casefold())):
        print(f"  {category}: {total:.2f}")
    print(f"Total: {sum(totals.values(), Decimal('0')):.2f}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Track expenses in a local CSV file.")
    parser.add_argument("--file", type=Path, default=Path("expenses.csv"), help="CSV data file (default: expenses.csv)")
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="record a new expense")
    add.add_argument("--amount", type=positive_amount, required=True, help="amount greater than zero")
    add.add_argument("--category", required=True, help="expense category")
    add.add_argument("--note", default="", help="optional short note")
    add.add_argument("--date", type=iso_date, default=date.today().isoformat(), help="date in YYYY-MM-DD format (default: today)")

    commands.add_parser("list", help="list recorded expenses")
    commands.add_parser("summary", help="show totals grouped by category")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        if args.command == "add":
            if not args.category.strip():
                parser.error("category cannot be empty")
            add_expense(args.file, args.amount, args.category, args.note, args.date)
            print(f"Added {args.amount:.2f} to {args.category.strip()}.")
        elif args.command == "list":
            print_expenses(load_expenses(args.file))
        else:
            print_summary(load_expenses(args.file))
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
