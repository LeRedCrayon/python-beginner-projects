"""To-Do List CLI that saves to a JSON file.

Usage:
  python todo.py add "Buy milk"
  python todo.py list              (pending tasks; use --all or --done)
  python todo.py done 1
  python todo.py undo 1
  python todo.py edit 1 "Buy oat milk"
  python todo.py delete 1
  python todo.py clear             (removes all finished tasks)

Tasks are stored in todos.json in the current folder (change with --file).
"""

import argparse
import json
import os
import sys
from datetime import datetime

DEFAULT_FILE = "todos.json"


def load_data(path):
    """Read the task file. A missing file means an empty list."""
    if not os.path.exists(path):
        return {"next_id": 1, "tasks": []}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data.get("tasks"), list):
            raise ValueError("missing tasks list")
        data.setdefault("next_id", max((t["id"] for t in data["tasks"]), default=0) + 1)
        return data
    except (json.JSONDecodeError, ValueError, KeyError, TypeError, AttributeError):
        print(f"Error: '{path}' is not a valid to-do file. Fix or delete it and try again.")
        sys.exit(1)


def save_data(path, data):
    """Write to a temp file first, then swap it in.

    If the program crashes mid-write, the old file is still intact.
    """
    temp_path = path + ".tmp"
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(temp_path, path)


def find_task(data, task_id):
    for task in data["tasks"]:
        if task["id"] == task_id:
            return task
    print(f"No task with id {task_id}.")
    sys.exit(1)


def add_task(data, text):
    text = text.strip()
    if not text:
        print("Task text can't be empty.")
        sys.exit(1)
    task = {
        "id": data["next_id"],
        "text": text,
        "done": False,
        "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    data["tasks"].append(task)
    data["next_id"] += 1
    print(f"Added #{task['id']}: {task['text']}")


def show_tasks(data, view):
    tasks = data["tasks"]
    if view == "pending":
        tasks = [t for t in tasks if not t["done"]]
    elif view == "done":
        tasks = [t for t in tasks if t["done"]]

    if not tasks:
        print("Nothing here." if view != "pending" else "No pending tasks. 🎉")
        return
    for task in tasks:
        box = "[x]" if task["done"] else "[ ]"
        print(f"{box} {task['id']:>3}. {task['text']}")
    done_count = sum(t["done"] for t in data["tasks"])
    print(f"\n{done_count}/{len(data['tasks'])} done")


def build_parser():
    parser = argparse.ArgumentParser(description="A to-do list that saves to JSON.")
    parser.add_argument("--file", default=DEFAULT_FILE, help="path to the JSON file")
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="add a task")
    add.add_argument("text", nargs="+", help="what you need to do")

    show = commands.add_parser("list", help="show tasks")
    group = show.add_mutually_exclusive_group()
    group.add_argument("--all", action="store_true", help="show every task")
    group.add_argument("--done", action="store_true", help="show finished tasks")

    for name, help_text in (("done", "mark a task finished"),
                            ("undo", "mark a task unfinished"),
                            ("delete", "delete a task")):
        sub = commands.add_parser(name, help=help_text)
        sub.add_argument("id", type=int)

    edit = commands.add_parser("edit", help="change a task's text")
    edit.add_argument("id", type=int)
    edit.add_argument("text", nargs="+")

    commands.add_parser("clear", help="delete all finished tasks")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    data = load_data(args.file)
    changed = True  # most commands change the file

    if args.command == "add":
        add_task(data, " ".join(args.text))
    elif args.command == "list":
        view = "all" if args.all else "done" if args.done else "pending"
        show_tasks(data, view)
        changed = False
    elif args.command in ("done", "undo"):
        task = find_task(data, args.id)
        task["done"] = args.command == "done"
        print(f"{'Completed' if task['done'] else 'Reopened'} #{task['id']}: {task['text']}")
    elif args.command == "edit":
        task = find_task(data, args.id)
        task["text"] = " ".join(args.text).strip()
        print(f"Updated #{task['id']}: {task['text']}")
    elif args.command == "delete":
        task = find_task(data, args.id)
        data["tasks"].remove(task)
        print(f"Deleted #{task['id']}: {task['text']}")
    elif args.command == "clear":
        before = len(data["tasks"])
        data["tasks"] = [t for t in data["tasks"] if not t["done"]]
        print(f"Removed {before - len(data['tasks'])} finished task(s).")

    if changed:
        save_data(args.file, data)


if __name__ == "__main__":
    main()
