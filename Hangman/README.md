# Hangman

A command-line Hangman with difficulty levels, a custom mode, free hints, and reaction faces. It follows the same style as the number guessing game.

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
| `play_round()` | Runs one game with a chosen word and returns `True` for a win. |
| `main()` | The outer loop: choose settings, pick a word, play, update the record, ask to play again. |

Design choices worth knowing:

- **Picking a word and playing a round are separate.** `play_round()` receives the word as a parameter, which makes it easy to test with a known word.
- **The gallows scales with your lives.** With 8 lives and only 7 pictures, each wrong guess can't map to one picture. `gallows_stage()` spreads the pictures across the lives, always changes the picture on a wrong guess, and only shows the "hanged" picture when you are out of lives.
- **`hint_after = None` means no hints**, the same pattern as the guessing game.
- **Sets track guesses.** `guessed` and `wrong_letters` are sets, so checking "have I tried this letter?" is a simple `in` test.
- **Words are real data checks.** The word list was tested so every category has several words at every difficulty, and so all words are lowercase letters only.

## Concepts practiced

Sets, dictionaries of lists, list comprehensions, string methods (`isalpha`, `lower`, `join`), `random.choice`, `math.ceil`, multi-line strings for ASCII art, and a game loop with several exit conditions.

## Ideas for extending it

- Load words from a text file so players can add their own lists.
- Add a score that rewards fewer wrong guesses and harder levels.
- Track which words you have already seen so none repeat in a session.
- Add a two-player mode where one player types the secret word.
- Write `pytest` tests for `mask_word()` and `gallows_stage()`.
