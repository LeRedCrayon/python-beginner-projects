# Password Generator

A command-line tool that generates random passwords with the character types you choose and shows an estimate of how strong they are.

```
$ python password_generator.py -l 20 -n 2
k2#Wq9=Zr.Tn5vB&xJ[m
Gd8+Ls4}Pc7?Hy3(Ua%e

Strength: very strong (~128 bits of entropy)
```

## How to run

Requires Python 3.8 or newer. No third-party packages.

```bash
python password_generator.py                  # one 16-character password
python password_generator.py -l 24 -n 5       # five 24-character passwords
python password_generator.py --no-symbols     # letters and digits only
python password_generator.py --no-ambiguous   # skip look-alikes: O 0 o I l 1 |
python password_generator.py --help           # every option
```

## Options

| Option | Meaning |
| ------ | ------- |
| `-l`, `--length` | Password length, 4 to 128 (default 16) |
| `-n`, `--count` | How many passwords, 1 to 100 (default 1) |
| `--no-upper` / `--no-lower` / `--no-digits` / `--no-symbols` | Leave out a character type |
| `--no-ambiguous` | Leave out characters that look alike |

## How the code works

| Piece | What it does |
| ----- | ------------ |
| `build_pools()` | Builds one pool of characters per chosen type, and removes look-alikes if asked. |
| `generate_password()` | Picks one character from every pool (so each chosen type appears at least once), fills the rest from all pools, then shuffles. |
| `entropy_bits()` | Strength estimate: `length * log2(pool size)`. |
| `strength_label()` | Turns the bits into weak, fair, strong or very strong. |
| `main()` | Parses the options, validates them, and prints the passwords. |

Design choices worth knowing:

- **It uses `secrets`, not `random`.** Python's `random` module is predictable by design, so someone who sees enough output could work out the rest. `secrets` uses the operating system's secure random source and is the right tool for passwords.
- **Every type shows up at least once.** Purely random picking sometimes gives a "mixed" password with no digit, which fails many websites' rules. Picking one from each pool first prevents that, and the shuffle hides the pattern.
- **The entropy number is a rough guide.** It assumes every character was picked independently from the full pool, which is true here. It doesn't apply to passwords a human made up.
- **Nothing is saved or logged.** Passwords are only printed. Store them in a password manager, not a text file.

## Concepts practiced

The `secrets` module, `argparse` flags, string constants from the `string` module, list comprehensions, `math.log2`, and input validation with `parser.error()`.

## Ideas for extending it

- Add a passphrase mode (random words, like `correct-horse-battery`).
- Copy the result to the clipboard.
- Add a `--check` command that rates a password you type.
- Write `pytest` tests that check every character type appears.
