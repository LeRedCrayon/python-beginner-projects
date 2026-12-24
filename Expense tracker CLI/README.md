# Expense Tracker CLI

Record what you spend from the terminal and see where the money goes, by category and by month. Expenses are saved to a JSON file.

```
$ python expenses.py summary --month 2026-12
=== Summary for 2026-12 ===
Total:   $116.55 across 5 expense(s)
Biggest: $63.75 (Weekly groceries, 2026-12-10)

By category:
  food             $76.55   66%  ████████████████████████
  transport        $40.00   34%  █████████████
```

## How to run

Requires Python 3.8 or newer. No third-party packages.

```bash
python expenses.py add 12.50 food "Lunch with Sam"
python expenses.py add 40 transport "Train pass" --date 2026-12-01
python expenses.py list                                  # everything
python expenses.py list --month 2026-12 --category food  # filtered
python expenses.py summary                               # all time, plus a monthly breakdown
python expenses.py summary --month 2026-12
python expenses.py delete 3
```

The date is today unless you add `--date`. Put the description before `--date`, because some Python versions reject it afterwards. If you type a dollar sign, use single quotes (`'$12.50'`), or your terminal may treat it as a variable.

Data goes to `expenses.json` in the current folder. Use `--file other.json` before the command to switch files. **Don't upload your real expenses to a public repo.** Add the file to `.gitignore`.

## How the code works

| Piece | What it does |
| ----- | ------------ |
| `Expense` | A class for one purchase. It can turn itself into JSON-ready data and back. |
| `ExpenseTracker` | A class for the whole collection: load, save, add, delete and filter. |
| `parse_amount()`, `parse_date()`, `parse_month()` | Turn typed text into real values. `argparse` calls them and shows their error messages. |
| `totals_by()` | Adds up amounts per category or per month. |
| `show_list()` / `show_summary()` | Print the results. |
| `main()` | Connects each command to the tracker. |

Design choices worth knowing:

- **Two classes, two jobs.** `Expense` knows about one purchase and `ExpenseTracker` manages the collection. Printing stays outside, so the storage could change without touching the display code.
- **`Decimal`, not `float`, for money.** With floats, `0.1 + 0.2` gives `0.30000000000000004`. `Decimal` keeps cents exact. The tip splitter used floats, so this is the upgrade its README suggested.
- **Amounts and dates are saved as text.** JSON has no type for either one, so `to_dict()` and `from_dict()` convert them.
- **`next_id` is saved in the file.** A deleted expense's id is never reused.

## Concepts practiced

Classes, `@property`, `@classmethod`, `Decimal`, dates with `datetime`, `defaultdict`, and `argparse` with custom types.

## Ideas for extending it

- Add monthly budgets with a warning when you go over.
- Export to CSV.
- Add recurring expenses such as rent.
- Next step: the Middle tier has a version of this with SQLite and charts.
