"""Tip and Bill Splitter

Enter a bill, pick a tip, split it between any number of people.
Optionally round each share up to a whole dollar.
"""

TIP_PRESETS = {"1": 10, "2": 15, "3": 18, "4": 20}


def ask_float(prompt, minimum=None, maximum=None):
    """Keep asking until the player types a number in range."""
    while True:
        raw = input(prompt).strip().replace("$", "").replace(",", "")
        try:
            value = float(raw)
        except ValueError:
            print("  Please enter a number, like 42.50.")
            continue
        if minimum is not None and value < minimum:
            print(f"  Must be at least {minimum}.")
            continue
        if maximum is not None and value > maximum:
            print(f"  Must be at most {maximum}.")
            continue
        return value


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


def ask_yes_no(prompt):
    return input(prompt).strip().lower().startswith("y")


def choose_tip_percent():
    """Show the tip menu and return the chosen percentage."""
    print("\nTip options:")
    for key, percent in TIP_PRESETS.items():
        print(f"  {key}. {percent}%")
    print("  5. Custom")
    choice = ask_int("Your choice (1-5): ", 1, 5)
    if choice == 5:
        return ask_float("Tip percentage: ", 0, 100)
    return TIP_PRESETS[str(choice)]


def calculate_split(bill, tip_percent, people, round_up=False):
    """Return a dict with the tip, total, and each person's share.

    Money is rounded to cents. With round_up=True each share is rounded
    up to the next whole dollar, so the group may pay slightly extra.
    """
    tip = round(bill * tip_percent / 100, 2)
    total = round(bill + tip, 2)
    share = total / people
    if round_up:
        share = float(-(-share // 1))  # ceiling without importing math
    share = round(share, 2)
    return {
        "tip": tip,
        "total": total,
        "share": share,
        "paid": round(share * people, 2),
    }


def show_result(bill, tip_percent, people, result, round_up):
    print("\n--- Receipt ---")
    tip_label = f"Tip ({tip_percent:g}%):"
    print(f"{'Bill:':<15}${bill:>9.2f}")
    print(f"{tip_label:<15}${result['tip']:>9.2f}")
    print(f"{'Total:':<15}${result['total']:>9.2f}")
    print(f"{'People:':<15}{people:>10}")
    print("-" * 25)
    print(f"{'Each pays:':<15}${result['share']:>9.2f}")
    if round_up:
        extra = round(result["paid"] - result["total"], 2)
        print(f"(Rounded up: group pays ${extra:.2f} extra, a bigger tip for the server)")
    elif people > 1 and round(result["share"] * people, 2) != result["total"]:
        print("(Shares are rounded to the cent, so the total may be off by a penny.)")


def main():
    print("=== Tip and Bill Splitter ===")
    while True:
        bill = ask_float("\nBill amount: $", 0.01)
        tip_percent = choose_tip_percent()
        people = ask_int("Split between how many people? ", 1)
        round_up = ask_yes_no("Round each share up to a whole dollar? (y/n): ")

        result = calculate_split(bill, tip_percent, people, round_up)
        show_result(bill, tip_percent, people, result, round_up)

        if not ask_yes_no("\nSplit another bill? (y/n): "):
            print("Thanks! Enjoy your meal.")
            break


if __name__ == "__main__":
    main()
