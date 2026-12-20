# Unit Converter CLI

A command-line converter for length, weight, volume, speed and temperature. Use it in one line or as an interactive prompt.

```
$ python unit_converter.py 72 f c
72 f = 22.2222 c

$ python unit_converter.py 10 km mi
10 km = 6.21371 mi
```

## How to run

Requires Python 3.8 or newer. No third-party packages.

```bash
python unit_converter.py                 # interactive mode
python unit_converter.py 5 kg lb         # quick mode: value, from unit, to unit
```

In interactive mode, type `units` to list every unit and `q` to quit.

## Supported units

| Category | Units |
| -------- | ----- |
| Length | m, km, cm, mm, mi, yd, ft, in |
| Weight | kg, g, mg, lb, oz |
| Volume | l, ml, gal, qt, cup, floz (US measures) |
| Speed | m/s, km/h, mph, kn |
| Temperature | c, f, k |

Unit names are not case sensitive. Converting between categories (like kg to ft) gives a clear error instead of nonsense.

## How the code works

| Piece | What it does |
| ----- | ------------ |
| `UNITS` | A dictionary of dictionaries. Each unit is stored as how many base units it equals (meter, kilogram, liter, meter/second). |
| `find_category()` | Looks up which category a unit belongs to. |
| `convert()` | The core function. It checks the units, then converts: `value * from_factor / to_factor`. |
| `to_celsius()` / `from_celsius()` | Temperature formulas, converting through Celsius. |
| `interactive()` / `quick()` | Two front ends that share the same `convert()` function. |

Design choices worth knowing:

- **A base unit keeps the table small.** Converting any length to any other length only needs one factor per unit, instead of a table for every pair. With 8 length units that is 8 numbers instead of 56.
- **Temperature is special.** 0 C is not 0 F, so a multiplier can't work. Temperature uses formulas and passes through Celsius, and it rejects values below absolute zero.
- **`convert()` raises `ValueError`; it doesn't print.** The calling code decides how to show the error, which keeps the function easy to test.
- **Every unit name is unique across categories.** The program finds the category from the unit alone, so you never have to type it.

## Concepts practiced

Nested dictionaries, functions that raise exceptions, `sys.argv` for command-line arguments, f-string number formatting (`:g`, `:,.6g`), and exit codes.

## Ideas for extending it

- Add currency conversion using a live exchange-rate API.
- Add more categories (area, time, data size).
- Accept phrases like `10 km to mi`.
- Write `pytest` tests for `convert()`, including the temperature edge cases.
