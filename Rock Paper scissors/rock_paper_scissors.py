"""Rock Paper Scissors

Features:
  - Three computer difficulty levels (the harder ones learn your habits)
  - Match lengths: best of 3, 5, 7, or a custom first-to-N
  - Reaction faces after every round and match
  - Play again without restarting, with a session record
"""

import random
from collections import Counter

MOVES = {"r": "Rock", "p": "Paper", "s": "Scissors"}
EMOJI = {"Rock": "✊", "Paper": "✋", "Scissors": "✌️"}

# BEATS[x] is the move that x defeats.
BEATS = {"Rock": "Scissors", "Paper": "Rock", "Scissors": "Paper"}
# BEATEN_BY[x] is the move that defeats x.
BEATEN_BY = {loser: winner for winner, loser in BEATS.items()}

# key: (name, description)
LEVELS = {
    "1": ("Easy", "the computer picks completely at random"),
    "2": ("Normal", "half the time it plays what beats your last move"),
    "3": ("Hard", "it studies your favorite move and tries to beat it"),
}

# key: (label, points needed to win the match)
LENGTHS = {
    "1": ("Best of 3", 2),
    "2": ("Best of 5", 3),
    "3": ("Best of 7", 4),
}

ART = {
    "round_win": r"   \(^▽^)/   You win the round!",
    "round_lose": r"    (>_<)    The computer takes it.",
    "tie": r"    (-_-)    A tie, go again.",
    "match_win": r"""
   \(^o^)/   YOU WIN THE MATCH! 🏆
    ★ ★ ★
""",
    "match_lose": r"""
    (T_T)    The computer wins the match. 😢
""",
    "forfeit": r"""
    (._.)    You left the match.
""",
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


def decide_round(player, computer):
    """Return 1 if the player wins, -1 if the computer wins, 0 for a tie."""
    if player == computer:
        return 0
    return 1 if BEATS[player] == computer else -1


def computer_move(level, history, rng=random):
    """Pick the computer's move. `history` is the list of the player's past moves."""
    options = list(BEATS)
    if level == "Normal" and history and rng.random() < 0.5:
        return BEATEN_BY[history[-1]]
    if level == "Hard" and len(history) >= 2 and rng.random() < 0.7:
        counts = Counter(history)
        top = max(counts.values())
        favorites = [move for move, n in counts.items() if n == top]
        return BEATEN_BY[rng.choice(favorites)]
    return rng.choice(options)


def choose_settings():
    """Return (level_name, length_label, points_to_win) for the next match."""
    print("\nChoose the computer's level:")
    for key, (name, description) in LEVELS.items():
        print(f"  {key}. {name:<7} {description}")
    level = LEVELS[str(ask_int("Your choice (1-3): ", 1, 3))][0]

    print("\nChoose the match length:")
    for key, (label, points) in LENGTHS.items():
        print(f"  {key}. {label:<10} first to {points}")
    print("  4. Custom")
    choice = ask_int("Your choice (1-4): ", 1, 4)
    if choice == 4:
        points = ask_int("First to how many points? (1-20): ", 1, 20)
        return level, "Custom match", points
    label, points = LENGTHS[str(choice)]
    return level, label, points


def ask_move(round_number):
    """Ask for a move. Returns a move name, or None if the player quits."""
    while True:
        raw = input(f"Round {round_number}: (r)ock, (p)aper, (s)cissors, or (q)uit: ").strip().lower()
        if raw in ("q", "quit"):
            return None
        for key, name in MOVES.items():
            if raw in (key, name.lower()):
                return name
        print("  Please type r, p, s (or the full word).")


def play_match(level, label, points_to_win):
    """Play one match. Returns "win", "lose" or "forfeit"."""
    print(f"\n[{level}] {label}: first to {points_to_win}. Ties don't count.")
    player_score = computer_score = 0
    history = []
    round_number = 1

    while player_score < points_to_win and computer_score < points_to_win:
        move = ask_move(round_number)
        if move is None:
            print(ART["forfeit"])
            return "forfeit"

        computer = computer_move(level, history, random)
        history.append(move)
        print(f"  You: {EMOJI[move]} {move:<8} vs  Computer: {EMOJI[computer]} {computer}")

        outcome = decide_round(move, computer)
        if outcome == 1:
            player_score += 1
            print(ART["round_win"])
        elif outcome == -1:
            computer_score += 1
            print(ART["round_lose"])
        else:
            print(ART["tie"])
            continue  # a tie doesn't use up a round number

        print(f"  Score: You {player_score} - {computer_score} Computer\n")
        round_number += 1

    if player_score > computer_score:
        print(ART["match_win"])
        return "win"
    print(ART["match_lose"])
    return "lose"


def main():
    print("=== Rock Paper Scissors ===")
    wins = losses = 0
    while True:
        result = play_match(*choose_settings())
        if result == "win":
            wins += 1
        else:
            losses += 1
        print(f"Record: {wins} won, {losses} lost.")

        again = input("\nPlay again? (y/n): ").strip().lower()
        if not again.startswith("y"):
            print("Thanks for playing!")
            break


if __name__ == "__main__":
    main()
