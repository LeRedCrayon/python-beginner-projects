# Hangman

A command-line Hangman with difficulty levels, a custom mode, free hints, reaction faces, and a saved history of your last 20 rounds. It follows the same style as the number guessing game.

```
Category: Animals   (5 letters)
You get a free hint after 3 wrong guesses.

  +---+
  |   |
  O   |
 /|   |
      |
      |
=========

  p a _ _ a

  Wrong letters: e q z   Lives left: 4

Guess a letter (or the whole word):
```

## How to run

Requires Python 3.8 or newer. No third-party packages. Your terminal needs to show emoji for the hint lightbulb (most do).

```bash
python hangman.py
```

## Game modes

| Mode | Word length | Lives | Free hint |
| ---- | ----------- | ----- | --------- |
| Easy | 4-5 letters | 8 | after 3 wrong guesses |
| Normal | 6-8 letters | 7 | after 5 wrong guesses |
| Hard | 9+ letters | 6 | none |
| Custom | you choose a minimum length | you choose (1-26) | you choose (0 = none) |

Custom mode also lets you pick a category: Animals, Food, Programming, Nature, or Any. The category is always shown during the game as a clue.

## Rules

- Type a **letter** to guess it. Repeating a letter doesn't cost a life.
- Type the **whole word** to risk a full guess. A wrong word costs a life.
- The **free hint** reveals one letter, once per game. It never reveals the last missing letter.
- A game ends when you fill in the word or run out of lives.

## Saved rounds

Every finished round is saved automatically to `hangman_history.json`, next to the script. Choose **5. View saved rounds** in the menu to see them as a table. The file keeps the newest 20 rounds, and after that each new round replaces the oldest. Each entry looks like this:

```json
{
  "round": 1,
  "date": "2026-12-24 18:30",
  "level": "Easy",
  "won": true,
  "word": "panda",
  "category": "Animals",
  "lives": 8,
  "wrong_count": 3,
  "guesses": ["a", "e", "z", "q", "panda"],
  "hint": "p"
}
```

`guesses` lists your guesses in order, and `hint` is the letter revealed for free (`null` if there was none). A round you quit halfway isn't saved.

## Reaction faces

| Result | Face |
| ------ | ---- |
| Won with no wrong guesses | `\(^o^)/` with stars |
| Won | `\(^▽^)/` |
| Lost with one letter missing | `(>_<)` |
| Lost | `(T_T)` |

## How the code works

| Piece | What it does |
| ----- | ------------ |
| `WORDS` | A dictionary of categories, each holding a list of words. To add words, add them to a list. |
| `LEVELS` | The difficulty presets as tuples: `(name, min length, max length, lives, hint_after)`. |
| `words_matching()` | Returns every word in a category (or all) whose length fits the range. |
| `mask_word()` | Builds the display string, like `p a _ _ a`, from the word and the letters guessed so far. |
| `gallows_stage()` | Chooses which of the 7 gallows pictures to show for any number of lives. |
| `choose_settings()` | Shows the menu and returns the settings for the next round. |
| `play_round()` | Runs one game with a chosen word and returns a dictionary describing how it went. |
| `load_history()` / `save_round()` | Read the history file, and add a finished round while keeping only the newest 20. |
| `show_history()` | Prints the saved rounds as a table, newest first. |
| `main()` | The outer loop: choose settings, pick a word, play, update the record, save the round, ask to play again. |

Design choices worth knowing:

- **Picking a word and playing a round are separate.** `play_round()` receives the word as a parameter, which makes it easy to test with a known word.
- **The gallows scales with your lives.** With 8 lives and only 7 pictures, each wrong guess can't map to one picture. `gallows_stage()` spreads the pictures across the lives, so some wrong guesses keep the same picture, and it only shows the "hanged" picture when you are out of lives.
- **`hint_after = None` means no hints**, the same pattern as the guessing game.
- **The 20-round limit is one slice.** `history[-MAX_HISTORY:]` keeps the last 20 items. Change `MAX_HISTORY` to keep more or fewer.
- **Round numbers keep counting.** Round 21 stays 21 after round 1 is dropped, so a number always means the same game.
- **A damaged history file is kept.** It is renamed to `hangman_history.broken.json` and a new file is started.
- **Sets track guesses.** `guessed` and `wrong_letters` are sets, so checking "have I tried this letter?" is a simple `in` test.
- **Words are real data checks.** The word list was tested so every category has several words at every difficulty, and so all words are lowercase letters only.

## Concepts practiced

Reading and writing JSON, list slicing, sets, dictionaries of lists, list comprehensions, string methods (`isalpha`, `lower`, `join`), `random.choice`, `math.ceil`, multi-line strings for ASCII art, and a game loop with several exit conditions.

## Ideas for extending it

- Load words from a text file so players can add their own lists.
- Use the saved rounds to show stats, like your win rate per level.
- Add a score that rewards fewer wrong guesses and harder levels.
- Track which words you have already seen so none repeat in a session.
- Add a two-player mode where one player types the secret word.
- Write `pytest` tests for `mask_word()` and `gallows_stage()`.
