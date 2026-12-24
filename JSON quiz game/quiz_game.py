"""JSON Quiz Game

Features:
  - Questions live in questions.json, so you can add more without touching code
  - Easy / Normal / Hard levels plus a customizable mode
  - 50/50 hints that remove two wrong answers
  - High scores saved to highscores.json
  - Reaction faces and play again
"""

import json
import random
import sys
from datetime import date
from pathlib import Path

# Look next to this script, so the game works from any folder.
FOLDER = Path(__file__).resolve().parent
QUESTIONS_FILE = FOLDER / "questions.json"
SCORES_FILE = FOLDER / "highscores.json"

POINTS = {"easy": 1, "normal": 2, "hard": 3}
LETTERS = "ABCD"
MAX_SCORES = 5

# key: (name, difficulty, number of questions, hints)
LEVELS = {
    "1": ("Easy", "easy", 5, 2),
    "2": ("Normal", "normal", 7, 1),
    "3": ("Hard", "hard", 10, 0),
}

ART = {
    "perfect": r"""
   \(^o^)/   PERFECT SCORE!
    ★ ★ ★    Quiz master! 🏆
""",
    "good": r"""
   \(^▽^)/   Great job! 🎉
""",
    "okay": r"""
    (-_-)    Not bad, keep practicing. 📚
""",
    "bad": r"""
    (T_T)    Better luck next time. 😢
""",
}


def ask_int(prompt, minimum, maximum):
    """Keep asking until the player types a whole number in range."""
    while True:
        try:
            value = int(input(prompt).strip())
        except ValueError:
            print("  Please enter a whole number.")
            continue
        if minimum <= value <= maximum:
            return value
        print(f"  Must be from {minimum} to {maximum}.")


# ---------- Data files ----------

def check_question(question):
    """Raise ValueError if a question is missing something or is contradictory."""
    if not isinstance(question, dict):
        raise ValueError("it should be an object in { }")
    for key in ("category", "difficulty", "question", "choices", "answer"):
        if key not in question:
            raise ValueError(f"missing '{key}'")
    if question["difficulty"] not in POINTS:
        raise ValueError(f"difficulty must be one of: {', '.join(POINTS)}")
    choices = question["choices"]
    if not isinstance(choices, list) or len(choices) != 4 or len(set(map(str, choices))) != 4:
        raise ValueError("needs 4 different choices")
    if question["answer"] not in choices:
        raise ValueError("the answer is not one of the choices")


def load_questions(path=QUESTIONS_FILE):
    """Load and check every question, so a typo is caught before the game starts."""
    with open(path, encoding="utf-8") as f:
        questions = json.load(f)
    if not isinstance(questions, list) or not questions:
        raise ValueError("the file should be a non-empty list of questions")
    for number, question in enumerate(questions, start=1):
        try:
            check_question(question)
        except ValueError as error:
            raise ValueError(f"question {number}: {error}") from None
    return questions


def load_scores(path=SCORES_FILE):
    """Return saved high scores. A missing or broken file just means none yet."""
    try:
        with open(path, encoding="utf-8") as f:
            scores = json.load(f)
        return [s for s in scores if {"name", "level", "points", "max", "date"} <= set(s)]
    except (OSError, ValueError, TypeError):
        return []


def add_score(scores, entry):
    """Return the scores with the new one added: sorted, best MAX_SCORES per level."""
    same = [s for s in scores if s["level"] == entry["level"]] + [entry]
    others = [s for s in scores if s["level"] != entry["level"]]
    same.sort(key=lambda s: -s["points"])  # stable sort: older scores win ties
    return others + same[:MAX_SCORES]


def save_scores(scores, path=SCORES_FILE):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(scores, f, indent=2, ensure_ascii=False)


# ---------- Game ----------

def filter_questions(questions, category=None, difficulty=None):
    """None means "any"."""
    return [
        q for q in questions
        if category in (None, q["category"]) and difficulty in (None, q["difficulty"])
    ]


def fifty_fifty(choices, answer):
    """Return the two choices to remove: both wrong, picked at random."""
    return random.sample([c for c in choices if c != answer], 2)


def pick_from(title, options):
    """Show a numbered list with "Any" at the end. Returns an option or None for any."""
    print(f"\n{title}:")
    for number, option in enumerate(options, start=1):
        print(f"  {number}. {option.capitalize()}")
    print(f"  {len(options) + 1}. Any")
    pick = ask_int(f"Your choice (1-{len(options) + 1}): ", 1, len(options) + 1)
    return None if pick > len(options) else options[pick - 1]


def choose_settings(questions):
    """Return (level name, list of questions for this round, hints)."""
    print("\nChoose a difficulty:")
    for key, (name, _, count, hints) in LEVELS.items():
        hint_text = f"{hints} hint{'s' if hints != 1 else ''}" if hints else "no hints"
        print(f"  {key}. {name:<7} {count} questions, {hint_text}")
    print("  4. Custom  you choose everything")

    choice = ask_int("Your choice (1-4): ", 1, 4)
    if choice != 4:
        name, difficulty, count, hints = LEVELS[str(choice)]
        pool = filter_questions(questions, difficulty=difficulty)
        return name, random.sample(pool, min(count, len(pool))), hints

    categories = sorted({q["category"] for q in questions})
    while True:
        category = pick_from("Category", categories)
        difficulty = pick_from("Difficulty", list(POINTS))
        pool = filter_questions(questions, category, difficulty)
        if pool:
            break
        print("  No questions match that. Try another mix.")
    count = ask_int(f"How many questions? (1-{len(pool)}): ", 1, len(pool))
    hints = ask_int(f"How many hints? (0-{count}): ", 0, count)
    return "Custom", random.sample(pool, count), hints


def ask_question(question, number, total, hints):
    """Ask one question. Returns (was it correct, hints left)."""
    points = POINTS[question["difficulty"]]
    choices = random.sample(question["choices"], 4)  # a shuffled copy
    removed = []

    print(f"\nQuestion {number}/{total}  [{question['category']}, {points} pt]")
    print(question["question"])
    while True:
        for letter, choice in zip(LETTERS, choices):
            if choice not in removed:
                print(f"  {letter}. {choice}")

        can_hint = hints > 0 and not removed
        extra = f", or H for a 50/50 hint ({hints} left)" if can_hint else ""
        while True:
            raw = input(f"Your answer{extra}: ").strip().upper()
            if raw == "H" and can_hint:
                break
            if len(raw) == 1 and raw in LETTERS and choices[LETTERS.index(raw)] not in removed:
                break
            print("  Please pick one of the letters shown.")

        if raw == "H":
            removed = fifty_fifty(choices, question["answer"])
            hints -= 1
            print("  💡 Two wrong answers removed:")
            continue

        if choices[LETTERS.index(raw)] == question["answer"]:
            print("  ✅ Correct!")
            return True, hints
        print(f"  ❌ Not quite. The answer was: {question['answer']}")
        return False, hints


def result_key(points, max_points):
    """Choose which face to show."""
    if points == max_points:
        return "perfect"
    share = points / max_points
    return "good" if share >= 0.7 else "okay" if share >= 0.4 else "bad"


def play_round(round_questions, hints):
    """Play one quiz. Returns (points, maximum points)."""
    points = correct = 0
    total = len(round_questions)
    for number, question in enumerate(round_questions, start=1):
        was_right, hints = ask_question(question, number, total, hints)
        if was_right:
            correct += 1
            points += POINTS[question["difficulty"]]
    max_points = sum(POINTS[q["difficulty"]] for q in round_questions)
    print(f"\nYou got {correct}/{total} right, for {points}/{max_points} points.")
    print(ART[result_key(points, max_points)])
    return points, max_points


def show_scores(scores, level):
    print(f"High scores ({level}):")
    ranked = [s for s in scores if s["level"] == level]
    for rank, s in enumerate(ranked, start=1):
        print(f"  {rank}. {s['name']:<12} {s['points']}/{s['max']}  {s['date']}")


def record_score(level, points, max_points):
    """Save a score if it makes the top list. Custom games are skipped (not comparable)."""
    if level == "Custom" or points == 0:
        return
    scores = load_scores()
    entry = {"name": "", "level": level, "points": points, "max": max_points,
             "date": date.today().isoformat()}
    updated = add_score(scores, entry)
    if any(s is entry for s in updated):
        entry["name"] = input("New high score! Your name: ").strip()[:12] or "Player"
        try:
            save_scores(updated)
        except OSError as error:
            print(f"  Couldn't save the score ({error}).")
    show_scores(updated, level)


def main():
    try:
        questions = load_questions()
    except (OSError, ValueError) as error:
        print(f"Error: can't load {QUESTIONS_FILE.name} ({error}).")
        return 1

    print("=== Quiz Game ===")
    print(f"{len(questions)} questions loaded.")
    while True:
        level, round_questions, hints = choose_settings(questions)
        points, max_points = play_round(round_questions, hints)
        record_score(level, points, max_points)
        if not input("\nPlay again? (y/n): ").strip().lower().startswith("y"):
            print("Thanks for playing!")
            return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyboardInterrupt, EOFError):
        print("\nThanks for playing!")
