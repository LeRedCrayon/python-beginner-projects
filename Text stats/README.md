# Text File Statistics

A command-line tool that reads a text file and reports how many lines, words and characters it has, plus the 10 most common words with a small bar chart.

```
$ python text_stats.py sample.txt

=== sample.txt ===
Lines:                    7  (3 blank)
Words:                  111  (74 unique)
Characters:             581  (467 without spaces)
Average word size:      4.1 letters
Longest word:      particular

Top 10 words:
  1. the      ██████████████████████████████ 17
  2. and      ███████ 4
  3. had      █████ 3
  4. morning  █████ 3
  5. of       █████ 3
  6. on       █████ 3
  7. to       █████ 3
  8. a        ████ 2
  9. boats    ████ 2
 10. cat      ████ 2
```

## How to run

Requires Python 3.8 or newer. No third-party packages. A `sample.txt` is included to try it on.

```bash
python text_stats.py sample.txt                   # analyze a file
python text_stats.py essay.txt -n 15              # show the top 15 words
python text_stats.py essay.txt --skip-common      # hide "the", "and", "of"...
python text_stats.py                              # interactive: asks for a file
```

In interactive mode you can check several files in a row and type `q` to quit.

## Options

| Option | Meaning |
| ------ | ------- |
| `file` | The text file to analyze. Leave it out to be asked. |
| `-n`, `--top` | How many top words to show, 1 to 100 (default 10) |
| `--skip-common` | Ignore very common English words so the ranking shows more interesting ones |

With `--skip-common` the same sample file gives `morning`, `boats`, `cat`, `day` and `harbor` instead.

## How the code works

| Piece | What it does |
| ----- | ------------ |
| `WORD_RE` | A regular expression that defines what a word is: letters (including accented ones), with apostrophes allowed inside, like `don't`. |
| `read_text()` | Opens the file as UTF-8 and rejects files that look binary. |
| `analyze()` | The core function. It returns a dictionary of statistics and never prints. |
| `show_report()` | Prints the report and draws the bars. |
| `analyze_file()` | Reads, analyzes and reports one file, with a friendly error for each thing that can go wrong. |
| `interactive()` / `main()` | The two ways to run the tool. |

Design choices worth knowing:

- **Words are not the same as `wc -w`.** `wc` splits on whitespace, so `"hello,"` and `42` each count as a word. This tool counts runs of letters, so punctuation and numbers don't inflate the count. On the sample file both happen to give 111, but they will differ on most real files.
- **Ties are sorted alphabetically.** Sorting by `(-count, word)` means the same file always gives the same ranking.
- **Bars are scaled to the top word.** The most common word gets a full bar and the rest are proportional, with a minimum of one block so every word is visible.
- **Bad files don't crash it.** A missing file, a folder, a permission problem, a binary file and an empty file each get a clear message or a sensible report. Undecodable bytes are replaced, not fatal.
- **It reads UTF-8.** Files saved in an older encoding (like Latin-1) still load, but accented letters may be lost.

## Concepts practiced

File reading with `open()`, `with` blocks, regular expressions, `collections.Counter`, sorting with a `key` function, sets for unique counts, `argparse`, and exception handling for different error types.

## Ideas for extending it

- Count sentences and paragraphs.
- Add a custom stopword file with `--stopwords words.txt`.
- Export the results as JSON or CSV.
- Compare two files and show which words they share.
- Next step: in the Middle tier, the same idea comes back with NLTK, which does tokenizing and stopword removal properly.
