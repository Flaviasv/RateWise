# RateWise

A pricing calculator for independent instructors. Enter your class details and costs, and RateWise works out what to charge.

## What it does

- Choose the class type: Private, Group, or Corporate
- Pick a single class or a multi-week course
- Enter rent and commute as a per-class cost or a flat total
- Add an optional discount and compare before/after prices
- Get a suggested drop-in price for group courses
- See your earnings after costs
- Save quotes and review them in history

## How to run

1. Install Python 3.
2. Open a terminal in this folder.
3. Run `python main.py`.

## Files

- `main.py` — the graphical interface
- `calculator.py` — the pricing formulas
- `database.py` — saves quotes to a SQLite database

## Built with

- Python
- Tkinter (interface)
- SQLite (storage)