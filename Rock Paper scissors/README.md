# Rock Paper Scissors

A command-line Rock Paper Scissors with three computer difficulty levels (the harder ones learn how you play), different match lengths, reaction faces, and a session record. It follows the same style as the number guessing game.

```
[Normal] Best of 3: first to 2. Ties don't count.
Round 1: (r)ock, (p)aper, (s)cissors, or (q)uit: r
  You: ✊ Rock     vs  Computer: ✌️ Scissors
   \(^▽^)/   You win the round!
  Score: You 1 - 0 Computer
```

## How to run

Requires Python 3.8 or newer. No third-party packages. Your terminal needs to show emoji for the hand symbols (most do).

```bash
python rock_paper_scissors.py
```

Type `r`, `p` or `s` (or the full word) to play, and `q` to leave a match, which counts as a loss.

## Computer levels

| Level | How the computer plays |
| ----- | ---------------------- |
| Easy | Picks completely at random |
| Normal | Half the time it plays the move that beats your last move, otherwise random |
| Hard | After 2 rounds, 70% of the time it plays the move that beats your favorite move, otherwise random |

Hard is beatable. It's random 30% of the time, and it can only react to patterns you actually have. Mixing up your moves is the way to win.

## Match lengths

| Choice | Points needed to win |
| ------ | -------------------- |
| Best of 3 | 2 |
| Best of 5 | 3 |
| Best of 7 | 4 |
| Custom | any number from 1 to 20 |

Ties don't count for either side, so you replay the round.

## Reaction faces

| Moment | Face |
| ------ | ---- |
| You win a round | `\(^▽^)/` |
| Computer wins a round | `(>_<)` |
| Tie | `(-_-)` |
| You win the match | `\(^o^)/` with stars and a trophy |
| You lose the match | `(T_T)` |
| You quit | `(._.)` |

All the art lives in the `ART` dictionary near the top of the file, so it is easy to swap.

## How the code works

| Piece | What it does |
| ----- | ------------ |
| `BEATS` / `BEATEN_BY` | Two dictionaries that answer "what does Rock beat?" and "what beats Rock?". The second one is built from the first, so there is only one rule to maintain. |
| `decide_round()` | Takes two moves and returns 1 (you win), -1 (computer wins) or 0 (tie). It never prints. |
| `computer_move()` | Picks the computer's move for the chosen level, using the history of your past moves. |
| `choose_settings()` | Shows the level and match-length menus and returns the choices. |
| `ask_move()` | Asks for a move until the answer is valid. Returns `None` if you quit. |
| `play_match()` | Runs one match: asks for moves, updates the score, shows faces, returns `"win"`, `"lose"` or `"forfeit"`. |
| `main()` | The outer loop: choose settings, play, update the record, ask to play again. |

Design choices worth knowing:

- **The rules are data, not `if` chains.** Instead of nine `if` cases for every pair of moves, `BEATS` stores three facts, and `decide_round()` needs only a short check. Adding Lizard and Spock later means adding entries, not rewriting logic.
- **The AI is separate from the game loop.** `computer_move()` takes the history and a random generator as inputs, so it can be tested on its own. I checked that Hard beats a player who only plays Rock about 80% of the time.
- **Ties don't advance the round number.** Round 2 is always the second decided round, so the score and the round count stay readable.
- **Quitting counts as a loss.** A player can't dodge a losing match by leaving.

## Concepts practiced

Dictionaries as rule tables, dictionary comprehensions, `random.choice` and `random.random`, `collections.Counter`, functions that return values instead of printing, `while` loops with multiple exit conditions, and input validation.

## Ideas for extending it

- Add Rock Paper Scissors Lizard Spock by extending `BEATS` (each move beats two others).
- Save win/loss records to a JSON file so they last between sessions.
- Show how often you played each move after the match.
- Write `pytest` tests for `decide_round()` and `computer_move()`.
