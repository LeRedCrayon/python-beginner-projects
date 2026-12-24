# JSON Quiz Game

A multiple-choice quiz for the terminal with difficulty levels, a custom mode, 50/50 hints and saved high scores. The questions live in a JSON file, so you can add your own without touching the code.

```
Question 1/5  [Programming, 1 pt]
What does print(2 + 3) show in Python?
  A. 5
  B. 2 + 3
  C. 23
  D. 6
Your answer, or H for a 50/50 hint (2 left):
```

## How to run

Requires Python 3.8 or newer. No third-party packages. Keep `questions.json` in the same folder as the script.

```bash
python quiz_game.py
```

## Game modes

| Mode | Questions | Points each | Hints |
| ---- | --------- | ----------- | ----- |
| Easy | 5 | 1 | 2 |
| Normal | 7 | 2 | 1 |
| Hard | 10 | 3 | none |
| Custom | you choose | by difficulty | you choose |

Custom mode also lets you pick the category: Geography, History, Programming, Science, or Any. A hint removes two wrong answers.

The top 5 scores per level are saved in `highscores.json`. Custom games aren't ranked, because their settings differ too much to compare.

## Result faces

| Share of points | Face |
| --------------- | ---- |
| 100% | `\(^o^)/` with stars |
| 70% or more | `\(^▽^)/` |
| 40% or more | `(-_-)` |
| Below 40% | `(T_T)` |

## Add your own questions

Add an entry like this to `questions.json`. It needs four different choices, and `answer` must match one of them exactly. A new category shows up in the menu by itself.

```json
{
  "category": "Science",
  "difficulty": "easy",
  "question": "Which planet is known as the Red Planet?",
  "choices": ["Mars", "Venus", "Jupiter", "Mercury"],
  "answer": "Mars"
}
```

If you make a mistake, the game tells you which question is wrong when it starts.

## How the code works

| Piece | What it does |
| ----- | ------------ |
| `load_questions()` / `check_question()` | Load the file and check every question before the game starts. |
| `filter_questions()` | Picks questions by category and difficulty. |
| `ask_question()` | Shows one question, handles the hint and checks the answer. |
| `fifty_fifty()` | Chooses which two wrong answers to remove. |
| `play_round()` | Runs one quiz and adds up the points. |
| `add_score()` | Adds a score and keeps the best 5 per level. |

Design choices worth knowing:

- **Data is separate from code.** The same program could run a quiz on any topic by swapping the JSON file.
- **Answers are stored as text, not as a letter.** The choices are shuffled every time, so "the answer is B" would stop being true.
- **`random.sample()` never repeats.** You won't see the same question twice in one round.
- **Files are found next to the script.** `Path(__file__)` makes the game work from any folder.

## Concepts practiced

Reading and writing JSON, checking data, separating data from code, `random.sample`, sorting with a key, `pathlib`, and raising exceptions.

## Ideas for extending it

- Add a time limit or a streak bonus.
- Add true/false questions.
- Fetch questions from a free trivia API.
- Write `pytest` tests for `check_question()` and `add_score()`.
