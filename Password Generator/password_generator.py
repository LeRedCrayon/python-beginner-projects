"""Password Generator

Examples:
  python password_generator.py                  one 16-character password
  python password_generator.py -l 24 -n 5       five 24-character passwords
  python password_generator.py --no-symbols     letters and digits only
  python password_generator.py --no-ambiguous   skip look-alikes (O/0, l/1/I)
"""

import argparse
import math
import secrets
import string

SYMBOLS = "!@#$%^&*()-_=+[]{};:,.?"
AMBIGUOUS = "O0oIl1|"
MIN_LENGTH, MAX_LENGTH = 4, 128


def build_pools(use_upper, use_lower, use_digits, use_symbols, no_ambiguous):
    """Return a list of character pools, one per chosen character type."""
    pools = []
    if use_lower:
        pools.append(string.ascii_lowercase)
    if use_upper:
        pools.append(string.ascii_uppercase)
    if use_digits:
        pools.append(string.digits)
    if use_symbols:
        pools.append(SYMBOLS)
    if no_ambiguous:
        pools = ["".join(c for c in pool if c not in AMBIGUOUS) for pool in pools]
    return pools


def generate_password(length, pools):
    """Build a password with at least one character from every pool.

    Uses the `secrets` module, which is meant for security. The normal
    `random` module is predictable and should never be used for passwords.
    """
    if not pools:
        raise ValueError("Pick at least one character type.")
    if length < len(pools):
        raise ValueError(f"Length must be at least {len(pools)} for these options.")

    # Guarantee one of each type, then fill the rest from everything.
    chars = [secrets.choice(pool) for pool in pools]
    everything = "".join(pools)
    chars += [secrets.choice(everything) for _ in range(length - len(chars))]

    # Shuffle so the guaranteed characters aren't always at the front.
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)


def entropy_bits(length, pools):
    """Estimate strength in bits: length * log2(number of possible characters)."""
    return length * math.log2(len("".join(pools)))


def strength_label(bits):
    if bits < 40:
        return "weak"
    if bits < 60:
        return "fair"
    if bits < 80:
        return "strong"
    return "very strong"


def build_parser():
    parser = argparse.ArgumentParser(description="Generate secure random passwords.")
    parser.add_argument("-l", "--length", type=int, default=16,
                        help=f"password length ({MIN_LENGTH}-{MAX_LENGTH}, default 16)")
    parser.add_argument("-n", "--count", type=int, default=1,
                        help="how many passwords to make (default 1)")
    parser.add_argument("--no-upper", action="store_true", help="leave out A-Z")
    parser.add_argument("--no-lower", action="store_true", help="leave out a-z")
    parser.add_argument("--no-digits", action="store_true", help="leave out 0-9")
    parser.add_argument("--no-symbols", action="store_true", help="leave out symbols")
    parser.add_argument("--no-ambiguous", action="store_true",
                        help="leave out look-alike characters (O 0 o I l 1 |)")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    if not MIN_LENGTH <= args.length <= MAX_LENGTH:
        parser.error(f"--length must be between {MIN_LENGTH} and {MAX_LENGTH}")
    if not 1 <= args.count <= 100:
        parser.error("--count must be between 1 and 100")

    pools = build_pools(not args.no_upper, not args.no_lower, not args.no_digits,
                        not args.no_symbols, args.no_ambiguous)
    try:
        passwords = [generate_password(args.length, pools) for _ in range(args.count)]
    except ValueError as error:
        parser.error(str(error))

    for password in passwords:
        print(password)

    bits = entropy_bits(args.length, pools)
    print(f"\nStrength: {strength_label(bits)} (~{bits:.0f} bits of entropy)")


if __name__ == "__main__":
    main()
