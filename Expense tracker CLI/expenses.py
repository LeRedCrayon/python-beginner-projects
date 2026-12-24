"""Expense Tracker CLI that saves to a JSON file.

Usage:
  python expenses.py add 12.50 food "Lunch with Sam"
  python expenses.py add 40 transport --date 2026-12-01
  python expenses.py list --month 2026-12 --category food
  python expenses.py summary --month 2026-12
  python expenses.py delete 3

Expenses are stored in expenses.json in the current folder (change with --file).
"""

import argparse
import json
import os
import sys
from collections import defaultdict
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

DEFAULT_FILE = "expenses.json"
BAR_WIDTH = 24


# ---------- Turning typed text into real values ----------
# argparse calls these and shows the error message if they fail.

def parse_amount(text):
    """'$1,250.50' -> Decimal('1250.50'). Must be positive with at most 2 decimals."""
    try:
        amount = Decimal(text.replace("$", "").replace(",", ""))
    except InvalidOperation:
        raise argparse.ArgumentTypeError(f"'{text}' is not an amount") from None
    if not amount.is_finite() or not 0 < amount < 10**9:
        raise argparse.ArgumentTypeError("amount must be more than 0 and less than 1 billion")
    if amount != round(amount, 2):
        raise argparse.ArgumentTypeError("amount can have at most 2 decimal places")
    return round(amount, 2)


def parse_date(text):
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a date like 2026-12-24") from None


def parse_month(text):
    """Return a 'YYYY-MM' string, after checking it is a real month."""
    try:
        return datetime.strptime(text, "%Y-%m").strftime("%Y-%m")
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a month like 2026-12") from None


def parse_category(text):
    category = text.strip().lower()
    if not category:
        raise argparse.ArgumentTypeError("category can't be empty")
    return category


# ---------- Classes ----------

class Expense:
    """One purchase."""

    def __init__(self, expense_id, amount, category, description, day):
        self.id = expense_id
        self.amount = amount            # Decimal
        self.category = category
        self.description = description
        self.day = day                  # datetime.date

    @property
    def month(self):
        return self.day.strftime("%Y-%m")

    def to_dict(self):
        """JSON has no Decimal or date type, so both are stored as text."""
        return {
            "id": self.id,
            "amount": str(self.amount),
            "category": self.category,
            "description": self.description,
            "date": self.day.isoformat(),
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["id"], Decimal(data["amount"]), data["category"],
                   data["description"], date.fromisoformat(data["date"]))

    def __str__(self):
        return (f"{self.id:>4}  {self.day}  {self.category:<14}"
                f"{format_money(self.amount):>12}  {self.description}").rstrip()


class ExpenseTracker:
    """A collection of expenses that knows how to load, save and total itself."""

    def __init__(self, path):
        self.path = path
        self.expenses = []
        self.next_id = 1
        self.load()

    def load(self):
        if not os.path.exists(self.path):
            return
        with open(self.path, encoding="utf-8") as f:
            data = json.load(f)
        self.next_id = data["next_id"]
        self.expenses = [Expense.from_dict(item) for item in data["expenses"]]

    def save(self):
        """Write to a temp file, then swap it in, so a crash can't ruin the old file."""
        temp_path = self.path + ".tmp"
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump({"next_id": self.next_id,
                       "expenses": [e.to_dict() for e in self.expenses]},
                      f, indent=2, ensure_ascii=False)
        os.replace(temp_path, self.path)

    def add(self, amount, category, description, day):
        expense = Expense(self.next_id, amount, category, description, day)
        self.expenses.append(expense)
        self.next_id += 1
        return expense

    def delete(self, expense_id):
        """Remove and return an expense, or return None if the id doesn't exist."""
        for expense in self.expenses:
            if expense.id == expense_id:
                self.expenses.remove(expense)
                return expense
        return None

    def filter(self, month=None, category=None):
        """Return matching expenses, oldest first. None means "any"."""
        found = [e for e in self.expenses
                 if month in (None, e.month) and category in (None, e.category)]
        return sorted(found, key=lambda e: (e.day, e.id))


# ---------- Totals and printing ----------

def format_money(amount):
    return f"${amount:,.2f}"


def total(expenses):
    return sum((e.amount for e in expenses), Decimal("0"))


def totals_by(expenses, attribute):
    """Add up amounts per 'category' or 'month'. Returns a plain dictionary."""
    totals = defaultdict(Decimal)
    for expense in expenses:
        totals[getattr(expense, attribute)] += expense.amount
    return dict(totals)


def show_bars(title, rows, grand_total):
    """rows is a list of (label, amount). Bars are scaled to the biggest amount."""
    biggest = max(amount for _, amount in rows)
    width = max(len(label) for label, _ in rows)
    print(f"\n{title}:")
    for label, amount in rows:
        bar = "█" * max(1, round(amount / biggest * BAR_WIDTH))
        percent = amount / grand_total * 100
        print(f"  {label:<{width}}  {format_money(amount):>12}  {percent:>3.0f}%  {bar}")


def show_list(expenses):
    if not expenses:
        print("No expenses found.")
        return
    print(f"{'ID':>4}  {'Date':<10}  {'Category':<14}{'Amount':>12}  Description")
    for expense in expenses:
        print(expense)
    print(f"\n{len(expenses)} expense(s), total {format_money(total(expenses))}")


def show_summary(expenses, month):
    if not expenses:
        print("No expenses found.")
        return
    grand_total = total(expenses)
    print(f"=== Summary for {month or 'all time'} ===")
    print(f"Total:   {format_money(grand_total)} across {len(expenses)} expense(s)")
    biggest = max(expenses, key=lambda e: e.amount)
    print(f"Biggest: {format_money(biggest.amount)} "
          f"({biggest.description or biggest.category}, {biggest.day})")

    by_category = sorted(totals_by(expenses, "category").items(),
                         key=lambda item: (-item[1], item[0]))
    show_bars("By category", by_category, grand_total)
    if month is None:
        show_bars("By month", sorted(totals_by(expenses, "month").items()), grand_total)


# ---------- Command line ----------

def build_parser():
    parser = argparse.ArgumentParser(description="Track your expenses from the terminal.")
    parser.add_argument("--file", default=DEFAULT_FILE, help="path to the JSON file")
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="record an expense")
    add.add_argument("amount", type=parse_amount, help="like 12.50")
    add.add_argument("category", type=parse_category, help="like food or transport")
    add.add_argument("description", nargs="*", help="what it was for (optional)")
    add.add_argument("--date", type=parse_date, default=None, help="YYYY-MM-DD (default today)")

    show = commands.add_parser("list", help="show expenses")
    show.add_argument("--month", type=parse_month, help="only this month, YYYY-MM")
    show.add_argument("--category", type=parse_category, help="only this category")

    summary = commands.add_parser("summary", help="show totals by category and month")
    summary.add_argument("--month", type=parse_month, help="only this month, YYYY-MM")

    delete = commands.add_parser("delete", help="delete an expense")
    delete.add_argument("id", type=int)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        tracker = ExpenseTracker(args.file)
    except (OSError, ValueError, KeyError, TypeError, InvalidOperation):
        print(f"Error: '{args.file}' is not a valid expense file. Fix or move it and try again.")
        return 1

    if args.command == "add":
        expense = tracker.add(args.amount, args.category,
                              " ".join(args.description).strip(), args.date or date.today())
        tracker.save()
        print(f"Added #{expense.id}: {format_money(expense.amount)} "
              f"for {expense.category} on {expense.day}")
    elif args.command == "list":
        show_list(tracker.filter(args.month, args.category))
    elif args.command == "summary":
        show_summary(tracker.filter(args.month), args.month)
    elif args.command == "delete":
        expense = tracker.delete(args.id)
        if expense is None:
            print(f"No expense with id {args.id}.")
            return 1
        tracker.save()
        print(f"Deleted #{expense.id}: {format_money(expense.amount)} for {expense.category}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
