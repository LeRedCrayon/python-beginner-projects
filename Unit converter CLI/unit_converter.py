"""Unit Converter CLI

Two ways to use it:
  Quick:        python unit_converter.py 10 km mi
  Interactive:  python unit_converter.py
"""

import sys

# Every unit is stored as "how many base units one of it equals".
# Bases: meter, kilogram, liter, meter/second.
UNITS = {
    "length": {
        "m": 1, "km": 1000, "cm": 0.01, "mm": 0.001,
        "mi": 1609.344, "yd": 0.9144, "ft": 0.3048, "in": 0.0254,
    },
    "weight": {
        "kg": 1, "g": 0.001, "mg": 0.000001,
        "lb": 0.45359237, "oz": 0.028349523125,
    },
    "volume": {
        "l": 1, "ml": 0.001, "gal": 3.785411784, "qt": 0.946352946,
        "cup": 0.2365882365, "floz": 0.0295735295625,
    },
    "speed": {
        "m/s": 1, "km/h": 1 / 3.6, "mph": 0.44704, "kn": 1852 / 3600,
    },
}

# Temperature can't use a simple multiplier (0 C is not 0 F), so it
# gets its own formulas, converting through Celsius.
TEMPERATURE = ("c", "f", "k")


def find_category(unit):
    """Return the category name a unit belongs to, or None."""
    if unit in TEMPERATURE:
        return "temperature"
    for category, table in UNITS.items():
        if unit in table:
            return category
    return None


def to_celsius(value, unit):
    if unit == "c":
        return value
    if unit == "f":
        return (value - 32) * 5 / 9
    return value - 273.15  # kelvin


def from_celsius(value, unit):
    if unit == "c":
        return value
    if unit == "f":
        return value * 9 / 5 + 32
    return value + 273.15  # kelvin


def convert(value, from_unit, to_unit):
    """Convert a value between two units of the same category.

    Raises ValueError for unknown units, mixed categories, or impossible
    temperatures (below absolute zero).
    """
    from_unit, to_unit = from_unit.lower(), to_unit.lower()
    category = find_category(from_unit)
    if category is None:
        raise ValueError(f"Unknown unit: '{from_unit}'")
    if find_category(to_unit) is None:
        raise ValueError(f"Unknown unit: '{to_unit}'")
    if find_category(to_unit) != category:
        raise ValueError(
            f"Can't convert {category} ({from_unit}) to {find_category(to_unit)} ({to_unit})"
        )

    if category == "temperature":
        celsius = to_celsius(value, from_unit)
        if celsius < -273.15:
            raise ValueError("That is below absolute zero.")
        return from_celsius(celsius, to_unit)

    table = UNITS[category]
    return value * table[from_unit] / table[to_unit]


def format_result(value, from_unit, to_unit, result):
    return f"{value:g} {from_unit} = {result:,.6g} {to_unit}"


def list_units():
    print("\nSupported units:")
    for category, table in UNITS.items():
        print(f"  {category:<12}{', '.join(table)}")
    print(f"  {'temperature':<12}{', '.join(TEMPERATURE)}")


def ask_float(prompt):
    while True:
        raw = input(prompt).strip().replace(",", "")
        try:
            return float(raw)
        except ValueError:
            print("  Please enter a number.")


def interactive():
    print("=== Unit Converter ===")
    list_units()
    print("\nType 'units' to see the list again, or 'q' to quit.")
    while True:
        value_text = input("\nValue (or q): ").strip()
        if value_text.lower() in ("q", "quit", "exit"):
            print("Goodbye!")
            return
        if value_text.lower() == "units":
            list_units()
            continue
        try:
            value = float(value_text.replace(",", ""))
        except ValueError:
            print("  Please enter a number.")
            continue

        from_unit = input("From unit: ").strip().lower()
        to_unit = input("To unit:   ").strip().lower()
        try:
            result = convert(value, from_unit, to_unit)
        except ValueError as error:
            print(f"  {error}")
            continue
        print(f"  {format_result(value, from_unit, to_unit, result)}")


def quick(args):
    if len(args) != 3:
        print("Usage: python unit_converter.py <value> <from_unit> <to_unit>")
        print("Example: python unit_converter.py 72 f c")
        return 2
    try:
        value = float(args[0])
        result = convert(value, args[1], args[2])
    except ValueError as error:
        print(f"Error: {error}")
        return 1
    print(format_result(value, args[1].lower(), args[2].lower(), result))
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 1:
        interactive()
    else:
        sys.exit(quick(sys.argv[1:]))
