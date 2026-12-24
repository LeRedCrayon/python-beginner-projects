"""Contact Book that saves to a CSV file.

Usage:
  python contact_book.py                       uses contacts.csv
  python contact_book.py sample_contacts.csv   uses a different file
"""

import csv
import os
import re
import sys

DEFAULT_FILE = "contacts.csv"
FIELDS = ["name", "phone", "email", "notes"]


# ---------- Saving and loading ----------

def load_contacts(path):
    """Read the CSV into a list of dictionaries. A missing file means no contacts."""
    if not os.path.exists(path):
        return []
    # utf-8-sig also handles the invisible marker Excel adds to CSV files.
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:  # completely empty file
            return []
        missing = [field for field in FIELDS if field not in reader.fieldnames]
        if missing:
            raise ValueError(f"missing column(s): {', '.join(missing)}")
        return [{field: (row[field] or "").strip() for field in FIELDS} for row in reader]


def save_contacts(path, contacts):
    """Write to a temp file, then swap it in, so a crash can't ruin the old file."""
    temp_path = path + ".tmp"
    with open(temp_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(contacts)
    os.replace(temp_path, path)


# ---------- Logic (no printing, easy to test) ----------

def valid_phone(text):
    """Allow digits, spaces and + - ( ) . with 3 to 15 digits in total."""
    digits = re.sub(r"\D", "", text)
    return re.fullmatch(r"[\d\s+().-]+", text) is not None and 3 <= len(digits) <= 15


def valid_email(text):
    """A light check: something@something.something, with no spaces."""
    return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", text) is not None


def sort_contacts(contacts):
    contacts.sort(key=lambda contact: contact["name"].casefold())


def search_contacts(contacts, term):
    """Return contacts where any field contains the term, ignoring case."""
    term = term.casefold()
    return [c for c in contacts if any(term in c[field].casefold() for field in FIELDS)]


def name_exists(contacts, name, ignore=None):
    """Check for a duplicate name. `ignore` skips the contact being edited."""
    return any(c is not ignore and c["name"].casefold() == name.casefold() for c in contacts)


# ---------- Asking the user ----------

def ask_yes_no(prompt):
    return input(prompt).strip().lower().startswith("y")


def ask_field(field, current=""):
    """Ask for one field until it is valid.

    When editing, Enter keeps the current value and a single - clears it.
    """
    label = field.capitalize()
    checks = {"phone": valid_phone, "email": valid_email}
    while True:
        shown = f" [{current}]" if current else ""
        value = input(f"  {label}{shown}: ").strip()
        if not value:
            value = current
        elif value == "-" and field != "name":
            value = ""

        if field == "name" and not value:
            print("  A name is required.")
        elif value and field in checks and not checks[field](value):
            print(f"  That doesn't look like a valid {field}. Try again.")
        else:
            return value


def show_table(contacts):
    """Print contacts as a numbered table with columns sized to fit."""
    widths = {f: max(len(f), *(len(c[f]) for c in contacts)) for f in FIELDS}
    header = "  ".join(f.capitalize().ljust(widths[f]) for f in FIELDS)
    print(f"\n  #  {header}".rstrip())
    print("  " + "-" * (len(header) + 3))
    for number, contact in enumerate(contacts, start=1):
        row = "  ".join(contact[f].ljust(widths[f]) for f in FIELDS)
        print(f"{number:>3}  {row}".rstrip())


def pick_contact(contacts, action):
    """Search, then choose one result. Returns a contact, or None to cancel."""
    term = input(f"Who do you want to {action}? (part of a name, phone...): ").strip()
    if not term:
        return None
    matches = search_contacts(contacts, term)
    if not matches:
        print("  No matches.")
        return None
    show_table(matches)
    while True:
        raw = input("Number (or Enter to cancel): ").strip()
        if not raw:
            return None
        if raw.isdecimal() and 1 <= int(raw) <= len(matches):
            return matches[int(raw) - 1]
        print(f"  Please enter a number from 1 to {len(matches)}.")


# ---------- Menu actions (return True if something changed) ----------

def add_contact(contacts):
    print("\nNew contact (only the name is required):")
    contact = {"name": ask_field("name")}
    if name_exists(contacts, contact["name"]):
        if not ask_yes_no(f"  '{contact['name']}' already exists. Add anyway? (y/n): "):
            return False
    for field in FIELDS[1:]:
        contact[field] = ask_field(field)
    contacts.append(contact)
    sort_contacts(contacts)
    print(f"  Added {contact['name']}.")
    return True


def list_contacts(contacts):
    if contacts:
        show_table(contacts)
    else:
        print("  No contacts yet.")
    return False


def find_contacts(contacts):
    term = input("Search for: ").strip()
    matches = search_contacts(contacts, term) if term else []
    if matches:
        show_table(matches)
    else:
        print("  No matches.")
    return False


def edit_contact(contacts):
    contact = pick_contact(contacts, "edit")
    if contact is None:
        return False
    print("\nPress Enter to keep a value, or type - to clear it.")
    updated = {field: ask_field(field, contact[field]) for field in FIELDS}
    if name_exists(contacts, updated["name"], ignore=contact):
        if not ask_yes_no(f"  Another '{updated['name']}' exists. Save anyway? (y/n): "):
            return False
    if updated == contact:
        print("  Nothing changed.")
        return False
    contact.update(updated)
    sort_contacts(contacts)
    print(f"  Updated {contact['name']}.")
    return True


def delete_contact(contacts):
    contact = pick_contact(contacts, "delete")
    if contact is None or not ask_yes_no(f"  Delete {contact['name']}? (y/n): "):
        print("  Nothing deleted.")
        return False
    # Compare with `is`, so an identical duplicate isn't removed by mistake.
    index = next(i for i, c in enumerate(contacts) if c is contact)
    del contacts[index]
    print(f"  Deleted {contact['name']}.")
    return True


MENU = {
    "1": ("List all", list_contacts),
    "2": ("Search", find_contacts),
    "3": ("Add", add_contact),
    "4": ("Edit", edit_contact),
    "5": ("Delete", delete_contact),
}


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_FILE
    try:
        contacts = load_contacts(path)
    except (OSError, ValueError, csv.Error) as error:
        print(f"Error: can't read '{path}' ({error}).")
        return 1
    sort_contacts(contacts)

    print("=== Contact Book ===")
    print(f"{len(contacts)} contact(s) loaded from {path}")
    while True:
        print()
        for key, (label, _) in MENU.items():
            print(f"  {key}. {label}")
        print("  6. Quit")
        choice = input("Your choice (1-6): ").strip()
        if choice == "6":
            break
        if choice not in MENU:
            print("  Please enter a number from 1 to 6.")
            continue
        action = MENU[choice][1]
        if action(contacts):
            save_contacts(path, contacts)  # save right away, not on exit
    print("Goodbye!")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
