# Number Guessing Game

A command-line number guessing game in Python with difficulty levels, a fully customizable mode, hints that unlock after a set number of wrong guesses, and ASCII faces that react to how the round ended.

```
[Normal] I'm thinking of a number from 1 to 50.
You have 5 tries; hints start after 3 wrong guesses.
Guess 1/5: 25
  Not it.
...
Guess 4/5: 31
  Hint: go higher.
```

## How to run

Requires Python 3.8 or newer. No third-party packages.

```bash
python number_guessing_game.py
```

## Game modes

| Mode   | Range  | Tries | Hints start after |
| ------ | ------ | ----- | ----------------- |
| Easy   | 1-20   | 10    | 5 wrong guesses   |
| Normal | 1-50   | 5     | 3 wrong guesses   |
| Hard   | 1-100  | 1     | no hints          |
| Custom | you choose | you choose | you choose (0 = no hints) |

Before the hint threshold the game only says "Not it." After it, each wrong guess gets a "go higher" or "go lower" hint. After every round you can play again, and the game keeps a win record for the session.

## Result faces

| Result | When it shows |
| ------ | ------------- |
| First try | You guessed right on the first guess in a game with more than one try |
| Win | You guessed right on any later guess |
| Close | You ran out of tries, but your last guess was within 10% of the range |
| Loss | You ran out of tries and your last guess was further away |

## How the code works

| Piece | What it does |
| ----- | ------------ |
| `DIFFICULTIES` | A dictionary holding each preset as `(name, low, high, tries, hint_after)`. To change a difficulty, edit its line. |
| `ART` and `show_art()` | The ASCII faces, kept in one place so they are easy to swap. |
| `ask_int()` | Asks until the player types a whole number inside the allowed range. This keeps typos and out-of-range input from crashing the game. |
| `choose_settings()` | Shows the menu and returns the settings for the next round. In Custom mode it collects the range, tries and hint threshold. |
| `play_round()` | Runs one game: picks the secret number, loops over the guesses, gives hints, and shows the result art. Returns `True` for a win. |
| `main()` | The outer loop: pick settings, play, update the record, ask to play again. |

Design choices worth knowing:

- **`hint_after = None` means no hints.** Using `None` instead of a magic number like `-1` keeps the check readable: `if hint_after is not None and wrong >= hint_after`.
- **Settings are passed as a tuple.** `play_round(*settings)` unpacks the tuple, so presets and Custom mode share the same code path.
- **Guesses are validated against the range.** A guess outside the range is rejected and does not use up a try.
- **`if __name__ == "__main__":`** lets you import the functions into another file (or a test) without starting the game.

## Concepts practiced

Loops and the `for` / `range` pattern, functions with return values, dictionaries and tuples, input validation with `try` / `except`, `random.randint`, f-strings, and `None` as a "not set" value.

## Ideas for extending it

- Add "warmer / colder" hints based on distance to the secret number.
- Save a high-score table to a JSON file.
- Add a timer and score by speed.
- Write `pytest` tests for `ask_int` and the hint logic.
