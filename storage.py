"""
storage.py  -  Data handling module
Mess / Cafeteria Feedback Analyzer (2026CSAE100)

Responsible for:
  * validating every value entered by the user
  * reading feedback from a CSV file
  * saving / appending feedback to a CSV file
"""

import csv
import os
from datetime import datetime

# ---------------------------------------------------------------
# Constants used across the project
# ---------------------------------------------------------------
DATA_FILE = "feedback.csv"
FIELDS = ["date", "meal", "dish", "rating", "comment"]   # CSV columns
MEALS = ("Breakfast", "Lunch", "Snacks", "Dinner")       # tuple: fixed values


# ---------------------------------------------------------------
# Validation functions (each one raises ValueError on bad input)
# ---------------------------------------------------------------
def validate_date(text):
    """Accept a date in YYYY-MM-DD format; future dates are not allowed."""
    text = text.strip()
    try:
        d = datetime.strptime(text, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Date must be in YYYY-MM-DD format (e.g. 2026-11-20).")
    if d.date() > datetime.now().date():
        raise ValueError("Date cannot be in the future.")
    return text


def validate_meal(text):
    """Accept a meal name (any case) or its number 1-4."""
    text = text.strip()
    if text.isdigit() and 1 <= int(text) <= len(MEALS):
        return MEALS[int(text) - 1]
    for meal in MEALS:
        if text.lower() == meal.lower():
            return meal
    raise ValueError("Meal must be one of: " + ", ".join(MEALS) + " (or 1-4).")


def validate_dish(text):
    """Dish name must be 2-40 characters; stored in Title Case so that
    'poha' and 'POHA' are treated as the same dish."""
    text = " ".join(text.split())            # remove extra spaces
    if len(text) < 2 or len(text) > 40:
        raise ValueError("Dish name must be 2 to 40 characters long.")
    return text.title()


def validate_rating(text):
    """Rating must be a whole number from 1 to 5."""
    try:
        rating = int(str(text).strip())
    except ValueError:
        raise ValueError("Rating must be a whole number from 1 to 5.")
    if rating < 1 or rating > 5:
        raise ValueError("Rating must be between 1 and 5.")
    return rating


def validate_comment(text):
    """Comment is optional but limited to 100 characters."""
    text = " ".join(text.split())
    if len(text) > 100:
        raise ValueError("Comment must be at most 100 characters.")
    return text


def make_record(date, meal, dish, rating, comment):
    """Validate all fields and return one feedback record (a dictionary)."""
    return {
        "date": validate_date(date),
        "meal": validate_meal(meal),
        "dish": validate_dish(dish),
        "rating": validate_rating(rating),
        "comment": validate_comment(comment),
    }


# ---------------------------------------------------------------
# File handling functions
# ---------------------------------------------------------------
def load_feedback(filename=DATA_FILE):
    """Read all valid records from the CSV file.

    Returns (records, skipped) where skipped is the number of
    damaged rows that were ignored. If the file does not exist,
    an empty list is returned instead of crashing."""
    records = []
    skipped = 0
    try:
        with open(filename, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    records.append(make_record(
                        row.get("date", ""), row.get("meal", ""),
                        row.get("dish", ""), row.get("rating", ""),
                        row.get("comment", "") or ""))
                except (ValueError, AttributeError):
                    skipped += 1            # bad row -> skip it
    except FileNotFoundError:
        return [], 0
    return records, skipped


def append_feedback(record, filename=DATA_FILE):
    """Add one record at the end of the CSV file (creates it if needed)."""
    new_file = not os.path.exists(filename) or os.path.getsize(filename) == 0
    with open(filename, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerow(record)
