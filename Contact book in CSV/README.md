# Contact Book

A menu-driven contact book for the terminal. It stores names, phone numbers, emails and notes in a CSV file that you can also open in Excel or Google Sheets.

```
  #  Name             Phone        Email            Notes
  ----------------------------------------------------------------------------
  1  Ada Example      555-0101     ada@example.com  Likes math, coffee
  2  Ben Sample       (555) 0102   ben@example.com
  3  Zoë Placeholder  +1 555 0103                   Met at the "Python" meetup
```

## How to run

Requires Python 3.8 or newer. No third-party packages.

```bash
python contact_book.py                       # uses contacts.csv
python contact_book.py sample_contacts.csv   # try it with made-up contacts
```

`contacts.csv` is created the first time you add someone. **Don't upload your real one to a public repo.** Add it to `.gitignore`.

## Features

- List, search, add, edit and delete contacts
- Search looks in every field and ignores upper and lower case
- Phone and email are checked, and only the name is required
- Warns before saving a duplicate name
- When editing, Enter keeps a value and `-` clears it
- Saves after every change

## How the code works

| Piece | What it does |
| ----- | ------------ |
| `load_contacts()` / `save_contacts()` | Convert between the CSV file and a list of dictionaries. |
| `valid_phone()` / `valid_email()` | Light format checks. They can't tell whether a number or address really exists. |
| `search_contacts()` | Returns every contact where any field contains the search term. |
| `ask_field()` | Asks for one field until it is valid. Adding and editing both use it. |
| `pick_contact()` | Searches, then lets you choose a result by number. Editing and deleting both use it. |
| `MENU` | Maps each menu number to a label and a function. |

Design choices worth knowing:

- **The `csv` module, not `split(",")`.** A note like `Likes math, coffee` contains a comma. The module adds and removes the quotes that keep it in one column.
- **Phone numbers are text.** As a number, `0123456` would lose its leading zero.
- **The menu is a dictionary of functions.** Each action returns `True` if it changed something, so `main()` knows when to save.
- **Safe saving.** Data goes to a temporary file that then replaces the old one, so a crash mid-save can't ruin your contacts.

## Concepts practiced

CSV files, CRUD (create, read, update, delete), lists of dictionaries, functions stored in a dictionary, regular expressions, and input validation.

## Ideas for extending it

- Add birthdays and list the upcoming ones.
- Import and merge a second CSV file.
- Add groups such as family or work.
- Write `pytest` tests for the search and validation functions.
