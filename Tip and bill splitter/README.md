# Tip and Bill Splitter

A command-line calculator that adds a tip to a restaurant bill and splits the total between any number of people. You can pick a preset tip or type your own, and optionally round each share up to a whole dollar.

```
--- Receipt ---
Bill:          $    86.40
Tip (18%):     $    15.55
Total:         $   101.95
People:                 3
-------------------------
Each pays:     $    33.98
```

## How to run

Requires Python 3.8 or newer. No third-party packages.

```bash
python tip_splitter.py
```

## Features

- Preset tips of 10%, 15%, 18% and 20%, or a custom percentage
- Split between any number of people
- Optional round-up: each share goes up to the next whole dollar, and the receipt shows how much extra the group is paying
- Accepts input like `$1,250.50`, since the `$` and commas are stripped
- Rejects bad input (letters, negative numbers, zero people) and asks again instead of crashing
- Split as many bills as you like in one session

## How the code works

| Piece | What it does |
| ----- | ------------ |
| `TIP_PRESETS` | A dictionary mapping menu choices to tip percentages. Add or change a preset by editing one line. |
| `ask_float()` / `ask_int()` | Ask until the user types a valid number in range. They are the same pattern as in the number guessing game. |
| `ask_yes_no()` | Returns `True` if the answer starts with "y". |
| `choose_tip_percent()` | Prints the tip menu and returns the chosen percentage. |
| `calculate_split()` | The core logic. It takes the bill, tip percent, number of people and the round-up choice, and returns a dictionary of tip, total, share per person and amount actually paid. |
| `show_result()` | Prints the receipt. Kept separate from the math so the math can be tested on its own. |
| `main()` | The loop: ask for inputs, calculate, show, ask to continue. |

Design choices worth knowing:

- **Math and printing are separate.** `calculate_split()` never prints and never asks for input, so you can test it by calling it directly, for example `calculate_split(100, 20, 4)`.
- **Round-up without `import math`.** `-(-share // 1)` is a ceiling: floor division rounds toward negative infinity, so negating before and after rounds up instead.
- **The penny problem.** Splitting $115.00 seven ways gives $16.43 each, which adds up to $115.01 or $114.99 depending on rounding. The receipt tells you when shares don't add up exactly instead of hiding it.
- **Floats are fine here, but not for real money.** This project uses `float` and `round(..., 2)` because it is a beginner exercise. Real payment code uses `decimal.Decimal` to avoid floating-point error. Rewriting this project with `Decimal` is a good next step.

## Concepts practiced

Functions with parameters and return values, dictionaries, `float` math and rounding, f-string formatting with width and alignment, input validation with `try` / `except`, and keeping logic separate from input and output.

## Ideas for extending it

- Rewrite the money math with `decimal.Decimal`.
- Add sales tax as a separate line.
- Let people split unevenly, for example one person ordered more.
- Write `pytest` tests for `calculate_split()`, including the penny cases.
- Add a faces/emoji reaction based on tip size, like in the guessing game.
