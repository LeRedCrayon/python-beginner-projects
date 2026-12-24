"""Hangman

Features:
  - Easy / Normal / Hard levels (longer words and fewer lives as it gets harder)
  - Custom mode: pick the category, lives, minimum word length and hints
  - A free hint (one letter revealed) after enough wrong guesses
  - Guess a letter, or risk guessing the whole word
  - Reaction faces, play again, and a session record
  - Saves the last 20 finished rounds to hangman_history.json
"""

import json
import math
import os
import random
from datetime import datetime
from pathlib import Path

# Saved next to this script, whatever folder you run it from.
HISTORY_FILE = Path(__file__).resolve().parent / "hangman_history.json"
MAX_HISTORY = 20  # once full, each new round replaces the oldest one

WORDS = {
    "Animals": [
        "tiger", "zebra", "panda", "koala", "horse", "otter", "whale",
        "giraffe", "penguin", "dolphin", "leopard", "buffalo", "gorilla", "octopus", "kangaroo",
        "crocodile", "armadillo", "orangutan", "porcupine", "chimpanzee", "rhinoceros", "hippopotamus",
    ],
    "Food": [
        "pizza", "bread", "apple", "grape", "lemon", "mango", "pasta", "sushi",
        "burrito", "noodles", "pancake", "sandwich", "avocado", "broccoli", "pretzel",
        "spaghetti", "chocolate", "blueberry", "guacamole", "watermelon", "cheesecake", "strawberry",
    ],
    "Programming": [
        "loop", "array", "class", "print", "float", "stack", "queue", "input",
        "variable", "function", "boolean", "integer", "compile", "library", "package",
        "algorithm", "recursion", "developer", "framework", "interpreter", "inheritance", "polymorphism",
    ],
    "Nature": [
        "river", "cloud", "ocean", "storm", "stone", "beach",
        "mountain", "thunder", "glacier", "volcano", "meadow", "canyon", "forest",
        "waterfall", "avalanche", "hurricane", "earthquake", "rainforest", "wilderness", "thunderstorm",
    ],
}

# key: (name, min word length, max word length, lives, hint_after)
# hint_after = wrong guesses before a free hint (None = no hints)
LEVELS = {
    "1": ("Easy", 4, 5, 8, 3),
    "2": ("Normal", 6, 8, 7, 5),
    "3": ("Hard", 9, 99, 6, None),
}

GALLOWS = [
    """
  +---+
  |   |
      |
      |
      |
      |
=========""",
    """
  +---+
  |   |
  O   |
      |
      |
      |
=========""",
    """
  +---+
  |   |
  O   |
  |   |
      |
      |
=========""",
    """
  +---+
  |   |
  O   |
 /|   |
      |
      |
=========""",
    """
  +---+
  |   |
  O   |
 /|\\  |
      |
      |
=========""",
    """
  +---+
  |   |
  O   |
 /|\\  |
 /    |
      |
=========""",
    """
  +---+
  |   |
  O   |
 /|\\  |
 / \\  |
      |
=========""",
]

ART = {
    "win": r"   \(^▽^)/   You saved him! 🎉",
    "perfect": r"""
   \(^o^)/   PERFECT, no wrong guesses!
    ★ ★ ★
""",
    "close": "    (>_<)    So close! 😖",
    "lose": "    (T_T)    Better luck next time. 😢",
}


def ask_int(prompt, minimum=None, maximum=None):
    """Keep asking until the player types a whole number in range."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("  Please enter a whole number.")
            continue
        if minimum is not None and value < minimum:
            print(f"  Must be at least {minimum}.")
            continue
        if maximum is not None and value > maximum:
            print(f"  Must be at most {maximum}.")
            continue
        return value


def words_matching(category, min_len, max_len):
    """Return every word in the category (or all categories) within the length range."""
    categories = WORDS if category is None else {category: WORDS[category]}
    return [
        (cat, word)
        for cat, words in categories.items()
        for word in words
        if min_len <= len(word) <= max_len
    ]


def mask_word(word, guessed):
    """Show guessed letters and underscores: 'p _ n _ a'."""
    return " ".join(letter if letter in guessed else "_" for letter in word)


def gallows_stage(wrong, lives):
    """Map wrong guesses onto the 7 gallows pictures, so any number of lives works.

    The last picture only appears when the player has run out of lives.
    With more than 6 lives, some wrong guesses keep the same picture.
    """
    last = len(GALLOWS) - 1
    if wrong >= lives:
        return last
    return math.ceil(wrong * (last - 1) / lives)


def load_history(path=HISTORY_FILE):
    """Return the saved rounds, oldest first. A missing file means none yet.

    A damaged file is renamed instead of overwritten, so nothing is lost.
    """
    try:
        with open(path, encoding="utf-8") as f:
            history = json.load(f)
        if not isinstance(history, list) or not all(
            isinstance(r, dict) and "round" in r for r in history
        ):
            raise ValueError("not a list of rounds")
        return history
    except FileNotFoundError:
        return []
    except ValueError:  # includes broken JSON
        backup = Path(path).with_suffix(".broken.json")
        os.replace(path, backup)
        print(f"  The history file was damaged. Moved it to {backup.name}.")
        return []


def save_round(info, path=HISTORY_FILE):
    """Add one finished round to the file, keeping only the newest MAX_HISTORY."""
    history = load_history(path)
    # Numbers keep counting up, even after old rounds are dropped.
    number = history[-1]["round"] + 1 if history else 1
    history.append({"round": number, **info})
    history = history[-MAX_HISTORY:]

    # Write a temp file, then swap it in, so a crash can't ruin the old file.
    temp_path = Path(path).with_suffix(".tmp")
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)
    os.replace(temp_path, path)
    return number


def show_history(path=HISTORY_FILE):
    """Print the saved rounds, newest first."""
    history = load_history(path)
    if not history:
        print("\n  No saved rounds yet.")
        return
    print(f"\nLast {len(history)} round(s), newest first:")
    print(f"{'#':>4}  {'Date':<16}  {'Level':<7} {'Word':<13} {'Result':<6} Wrong")
    for r in reversed(history):
        result = "won" if r.get("won") else "lost"
        wrong = f"{r.get('wrong_count', '?')}/{r.get('lives', '?')}"
        print(f"{r['round']:>4}  {r.get('date', '?'):<16}  {r.get('level', '?'):<7} "
              f"{r.get('word', '?'):<13} {result:<6} {wrong}")


def choose_settings():
    """Return (name, category, min_len, max_len, lives, hint_after)."""
    print("\nChoose a difficulty:")
    for key, (name, low, high, lives, hint_after) in LEVELS.items():
        length = f"{low}-{high} letters" if high < 99 else f"{low}+ letters"
        hint_text = f"hint after {hint_after} wrong" if hint_after else "no hints"
        print(f"  {key}. {name:<7} {length:<13} {lives} lives, {hint_text}")
    print("  4. Custom")
    print("  5. View saved rounds")

    while True:
        choice = ask_int("Your choice (1-5): ", 1, 5)
        if choice != 5:
            break
        show_history()
        print()
    if choice != 4:
        name, low, high, lives, hint_after = LEVELS[str(choice)]
        return name, None, low, high, lives, hint_after

    names = list(WORDS)
    print("\nCategories:")
    for number, name in enumerate(names, start=1):
        print(f"  {number}. {name}")
    print(f"  {len(names) + 1}. Any")
    pick = ask_int(f"Category (1-{len(names) + 1}): ", 1, len(names) + 1)
    category = None if pick == len(names) + 1 else names[pick - 1]

    while True:
        min_len = ask_int("Minimum word length (4-12): ", 4, 12)
        if words_matching(category, min_len, 99):
            break
        print("  No words that long in that category. Try a smaller number.")
    lives = ask_int("Number of lives (1-26): ", 1, 26)
    hint_after = ask_int("Free hint after how many wrong guesses? (0 = no hints): ", 0, lives)
    return "Custom", category, min_len, 99, lives, hint_after or None


def play_round(word, category, lives, hint_after):
    """Play one game with a chosen word. Returns a dictionary describing the round."""
    guesses = []  # every counted guess, in order
    guessed = set()
    wrong_letters = set()
    wrong_words = 0  # wrong whole-word guesses also cost a life
    hint_letter = None

    def summary(won):
        return {
            "won": won,
            "word": word,
            "category": category,
            "lives": lives,
            "wrong_count": len(wrong_letters) + wrong_words,
            "guesses": guesses,
            "hint": hint_letter,
        }

    print(f"\nCategory: {category}   ({len(word)} letters)")
    if hint_after:
        print(f"You get a free hint after {hint_after} wrong guesses.")

    while True:
        wrong_count = len(wrong_letters) + wrong_words
        print(GALLOWS[gallows_stage(wrong_count, lives)])
        print(f"\n  {mask_word(word, guessed)}")
        wrong_text = " ".join(sorted(wrong_letters)) or "none"
        print(f"\n  Wrong letters: {wrong_text}   Lives left: {lives - wrong_count}")

        if all(letter in guessed for letter in word):
            print(f"\nYou got it: {word.upper()}!")
            print(ART["perfect" if wrong_count == 0 else "win"])
            return summary(True)
        if wrong_count >= lives:
            print(f"\nOut of lives. The word was {word.upper()}.")
            hidden = sum(1 for letter in set(word) if letter not in guessed)
            print(ART["close" if hidden <= 1 else "lose"])
            return summary(False)

        raw = input("\nGuess a letter (or the whole word): ").strip().lower()
        if not raw.isalpha():
            print("  Letters only, please.")
            continue

        if len(raw) > 1:  # whole-word guess
            guesses.append(raw)
            if raw == word:
                guessed.update(word)
            else:
                wrong_words += 1
                print(f"  '{raw}' is not the word. That costs a life.")
            continue

        if raw in guessed or raw in wrong_letters:
            print(f"  You already tried '{raw}'.")
        elif raw in word:
            guesses.append(raw)
            guessed.add(raw)
            print(f"  Yes! '{raw}' is in the word.")
        else:
            guesses.append(raw)
            wrong_letters.add(raw)
            print(f"  No '{raw}'.")

        # One free hint once enough wrong guesses have piled up.
        wrong_count = len(wrong_letters) + wrong_words
        if hint_after and hint_letter is None and wrong_count >= hint_after:
            hidden = sorted(set(word) - guessed)
            if len(hidden) > 1:  # don't hand over the final letter
                hint_letter = random.choice(hidden)
                guessed.add(hint_letter)
                print(f"  💡 Hint: the word contains '{hint_letter}'. (revealed for free)")


def main():
    print("=== Hangman ===")
    wins = games = 0
    while True:
        name, category, min_len, max_len, lives, hint_after = choose_settings()
        category_name, word = random.choice(words_matching(category, min_len, max_len))
        print(f"\n[{name}] {lives} lives.")
        games += 1
        info = play_round(word, category_name, lives, hint_after)
        wins += info["won"]
        print(f"Record: {wins} won out of {games}.")

        date = datetime.now().strftime("%Y-%m-%d %H:%M")
        try:
            number = save_round({"date": date, "level": name, **info})
            print(f"Saved as round #{number} in {HISTORY_FILE.name}.")
        except OSError as error:  # a save problem shouldn't end the game
            print(f"Couldn't save this round ({error}).")

        again = input("\nPlay again? (y/n): ").strip().lower()
        if not again.startswith("y"):
            print("Thanks for playing!")
            break


if __name__ == "__main__":
    main()
