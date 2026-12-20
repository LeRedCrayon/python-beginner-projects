# To-Do List CLI

A command-line to-do list that saves your tasks to a JSON file, so they are still there next time.

```
$ python todo.py add "Write README"
Added #1: Write README

$ python todo.py list
[ ]   1. Write README

0/1 done
```

## How to run

Requires Python 3.8 or newer. No third-party packages.

```bash
python todo.py add "Buy milk"       # add a task
python todo.py list                 # pending tasks (--all or --done for others)
python todo.py done 1               # mark task 1 finished
python todo.py undo 1               # mark it unfinished again
python todo.py edit 1 "Buy oat milk"
python todo.py delete 1
python todo.py clear                # remove all finished tasks
python todo.py --help               # full list of commands
```

Tasks are saved in `todos.json` in the folder you run the command from. Use `--file path/to/list.json` to keep a different list, for example `python todo.py --file work.json add "Email Sam"`.

## What the JSON file looks like

```json
{
  "next_id": 2,
  "tasks": [
    { "id": 1, "text": "Write README", "done": false, "created": "2026-12-20 02:36" }
  ]
}
```

## How the code works

| Piece | What it does |
| ----- | ------------ |
| `load_data()` | Reads the file. A missing file means an empty list. A broken file prints a clear error instead of crashing. |
| `save_data()` | Writes the file safely (see below). |
| `add_task()`, `show_tasks()`, `find_task()` | The small functions the commands are built from. |
| `build_parser()` | Defines the commands with `argparse` subcommands, which also generates `--help` for free. |
| `main()` | Loads the data, runs the chosen command, and saves only if something changed. |

Design choices worth knowing:

- **IDs never get reused.** The file stores `next_id`, so deleting task 3 and adding a new task doesn't give it the number 3. Old references stay unambiguous.
- **Safe saving.** `save_data()` writes to `todos.json.tmp` and then swaps it in with `os.replace()`. If the program dies mid-write, your old list is still intact.
- **`list` doesn't rewrite the file.** Only commands that change something save.
- **Errors exit with code 1.** That makes the tool usable in scripts, where a failed command should be detectable.

## Concepts practiced

Reading and writing JSON, `argparse` subcommands, list comprehensions, file existence checks, `try` / `except` for bad data, and atomic file writes.

## Ideas for extending it

- Add due dates and sort by them.
- Add priorities (`--high`) or tags.
- Show colors in the terminal.
- Add a `search` command.
- Write `pytest` tests that use a temporary file.
- Next step: this is the data model for the REST API version in the Middle tier.
