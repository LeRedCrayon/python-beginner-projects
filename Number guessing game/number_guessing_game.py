"""Number Guessing Game

Features:
  - Three difficulty levels plus a customizable mode
  - Hints that only start after a set number of wrong guesses
  - Play again without restarting the program
"""

import random

# name: (low, high, tries, hint_after)
# hint_after = number of wrong guesses before hints start (None = no hints)
DIFFICULTIES = {
    "1": ("Easy", 1, 20, 10, 5),
    "2": ("Normal", 1, 50, 5, 3),
    "3": ("Hard", 1, 100, 1, None),
}


# Swap any of these for your own art. Keep each under ~40 characters wide.
ART = {
    "perfect": r"""
   \(^o^)/   FIRST TRY!
    ★ ★ ★    Are you psychic?! 🔮
""",
    "win": r"""
   \(^▽^)/   You got it! 🎉
""",
    "close": r"""
    (>_<)    So close! 😖
""",
    "lose": r"""
    (T_T)    Better luck next time. 😢
""",
}


def show_art(key):
    print(ART[key])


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


def choose_settings():
    """Return (name, low, high, tries, hint_after) for the next round."""
    print("\nChoose a difficulty:")
    for key, (name, low, high, tries, hint_after) in DIFFICULTIES.items():
        hint_text = f"hints after {hint_after} wrong guesses" if hint_after else "no hints"
        noun = "try" if tries == 1 else "tries"
        print(f"  {key}. {name:<7} range {low}-{high}, {tries} {noun}, {hint_text}")
    print("  4. Custom")

    choice = ask_int("Your choice (1-4): ", 1, 4)
    if choice != 4:
        return DIFFICULTIES[str(choice)]

    low = ask_int("Lowest number: ")
    high = ask_int("Highest number: ", low + 1)
    tries = ask_int("Number of tries: ", 1)
    hint_after = ask_int(
        "Give hints after how many wrong guesses? (0 = no hints): ", 0, tries
    )
    return ("Custom", low, high, tries, hint_after or None)


def play_round(name, low, high, tries, hint_after):
    """Play one game. Returns True if the player won."""
    secret = random.randint(low, high)
    hint_text = f"hints start after {hint_after} wrong guesses" if hint_after else "no hints"
    print(f"\n[{name}] I'm thinking of a number from {low} to {high}.")
    print(f"You have {tries} {'try' if tries == 1 else 'tries'}; {hint_text}.")

    wrong = 0
    last_guess = low
    for attempt in range(1, tries + 1):
        guess = ask_int(f"Guess {attempt}/{tries}: ", low, high)

        if guess == secret:
            print(f"Correct! You got it in {attempt} {'guess' if attempt == 1 else 'guesses'}.")
            # A first-try win on a 1-try game is the whole game, so only
            # call it "perfect" when the player had more than one try.
            show_art("perfect" if attempt == 1 and tries > 1 else "win")
            return True

        wrong += 1
        if attempt == tries:
            last_guess = guess
            break
        if hint_after is not None and wrong >= hint_after:
            print("  Hint: go higher." if guess < secret else "  Hint: go lower.")
        else:
            print("  Not it.")

    print(f"Out of tries. The number was {secret}.")
    # "Close" = last guess was within 10% of the range (at least 1 away).
    close_enough = max(1, (high - low) // 10)
    show_art("close" if abs(last_guess - secret) <= close_enough else "lose")
    return False


def main():
    print("=== Number Guessing Game ===")
    wins = games = 0
    while True:
        settings = choose_settings()
        games += 1
        wins += play_round(*settings)
        print(f"Record: {wins} won out of {games}.")

        again = input("\nPlay again? (y/n): ").strip().lower()
        if not again.startswith("y"):
            print("Thanks for playing!")
            break


if __name__ == "__main__":
    main()
