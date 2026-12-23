"""Text File Statistics

Counts lines, words and characters in a text file and shows the most
common words with a little bar chart.

Examples:
  python text_stats.py sample.txt
  python text_stats.py essay.txt -n 15 --skip-common
  python text_stats.py                  (asks you for a file)
"""

import argparse
import re
import sys
from collections import Counter

# A small list of very common English words. Use --skip-common to hide
# them so the top 10 shows more interesting words.
STOPWORDS = {
    "a", "about", "after", "all", "also", "an", "and", "any", "are", "as", "at",
    "be", "because", "been", "but", "by", "can", "could", "did", "do", "for",
    "from", "had", "has", "have", "he", "her", "him", "his", "how", "i", "if",
    "in", "into", "is", "it", "its", "just", "me", "my", "no", "not", "of",
    "on", "one", "or", "our", "out", "she", "so", "some", "than", "that", "the",
    "their", "them", "then", "there", "they", "this", "to", "up", "us", "was",
    "we", "were", "what", "when", "which", "who", "will", "with", "would",
    "you", "your",
}

# A "word" is a run of letters (any language, so café works), optionally
# with apostrophes inside (don't, it's). [^\W\d_] means "a letter": not
# punctuation, not a digit, not an underscore. Numbers aren't words.
WORD_RE = re.compile(r"[^\W\d_]+(?:'[^\W\d_]+)*")
BAR_WIDTH = 30


def read_text(path):
    """Read a file as text. Bad bytes are replaced instead of crashing."""
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()
    # Null bytes, or lots of undecodable bytes, mean this isn't plain text.
    if "\x00" in text or (text and text.count("\ufffd") / len(text) > 0.10):
        raise ValueError("That doesn't look like a text file.")
    return text


def analyze(text, top_n=10, skip_common=False):
    """Return a dictionary of statistics for the given text."""
    # Curly apostrophes become straight ones so "don’t" counts as one word.
    words = WORD_RE.findall(text.lower().replace("\u2019", "'"))
    lines = text.splitlines()

    counted = [w for w in words if w not in STOPWORDS] if skip_common else words
    counts = Counter(counted)
    # Sort by count (high to low), then alphabetically, so ties are stable.
    top = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:top_n]

    return {
        "lines": len(lines),
        "blank_lines": sum(1 for line in lines if not line.strip()),
        "words": len(words),
        "unique_words": len(set(words)),
        "characters": len(text),
        "characters_no_spaces": len("".join(text.split())),
        "average_word_length": sum(len(w) for w in words) / len(words) if words else 0,
        "longest_word": max(words, key=lambda w: (len(w), w), default=""),
        "top_words": top,
    }


def show_report(name, stats, skip_common):
    print(f"\n=== {name} ===")
    print(f"Lines:             {stats['lines']:>8,}  ({stats['blank_lines']:,} blank)")
    print(f"Words:             {stats['words']:>8,}  ({stats['unique_words']:,} unique)")
    print(f"Characters:        {stats['characters']:>8,}  ({stats['characters_no_spaces']:,} without spaces)")
    print(f"Average word size: {stats['average_word_length']:>8.1f} letters")
    print(f"Longest word:      {stats['longest_word'] or '-':>8}")

    top = stats["top_words"]
    if not top:
        print("\nNo words to rank.")
        return
    note = " (common words skipped)" if skip_common else ""
    print(f"\nTop {len(top)} words{note}:")
    biggest = top[0][1]
    width = max(len(word) for word, _ in top)
    for rank, (word, count) in enumerate(top, start=1):
        bar = "█" * max(1, round(count / biggest * BAR_WIDTH))
        print(f"{rank:>3}. {word:<{width}}  {bar} {count}")


def analyze_file(path, top_n, skip_common):
    """Read, analyze and print one file. Returns True on success."""
    try:
        text = read_text(path)
    except FileNotFoundError:
        print(f"Error: can't find '{path}'.")
    except IsADirectoryError:
        print(f"Error: '{path}' is a folder, not a file.")
    except PermissionError:
        print(f"Error: no permission to read '{path}'.")
    except ValueError as error:
        print(f"Error: {error}")
    else:
        show_report(path, analyze(text, top_n, skip_common), skip_common)
        return True
    return False


def interactive(top_n, skip_common):
    print("=== Text File Statistics ===")
    while True:
        path = input("\nFile to analyze (or q to quit): ").strip().strip('"')
        if path.lower() in ("q", "quit", "exit"):
            print("Goodbye!")
            return
        if path:
            analyze_file(path, top_n, skip_common)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Count lines, words and top words in a text file.")
    parser.add_argument("file", nargs="?", help="text file to analyze (leave out to be asked)")
    parser.add_argument("-n", "--top", type=int, default=10, help="how many top words to show (default 10)")
    parser.add_argument("--skip-common", action="store_true",
                        help="ignore very common words like 'the' and 'and'")
    args = parser.parse_args(argv)

    if not 1 <= args.top <= 100:
        parser.error("--top must be between 1 and 100")

    if args.file is None:
        interactive(args.top, args.skip_common)
        return 0
    return 0 if analyze_file(args.file, args.top, args.skip_common) else 1


if __name__ == "__main__":
    sys.exit(main())
