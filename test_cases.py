"""
test_cases.py  -  Automatic tests for the Mess Feedback Analyzer
Run with:  python test_cases.py
Each test prints the input, expected output, actual output and PASS/FAIL.
"""

import os
import tempfile
import storage
import analysis

passed = 0
total = 0


def check(number, description, expected, actual):
    """Compare expected and actual output and print the result."""
    global passed, total
    total += 1
    result = "PASS" if expected == actual else "FAIL"
    if result == "PASS":
        passed += 1
    print(f"Test {number}: {description}")
    print(f"   Expected: {expected}")
    print(f"   Actual  : {actual}")
    print(f"   Result  : {result}\n")


def error_message(function, value):
    """Return the error message raised by a validator, or 'accepted'."""
    try:
        function(value)
        return "accepted"
    except ValueError:
        return "rejected"


def rec(date, meal, dish, rating, comment=""):
    return {"date": date, "meal": meal, "dish": dish, "rating": rating, "comment": comment}


# 1  Normal case: record is cleaned and stored correctly
r = storage.make_record("2026-11-20", "lunch", "  paneer   butter masala ", "5", "Tasty")
check(1, "Normal input: lowercase meal, extra spaces in dish",
      ("Lunch", "Paneer Butter Masala", 5), (r["meal"], r["dish"], r["rating"]))

# 2  Boundary case: lowest and highest valid rating, just-outside values
check(2, "Boundary ratings 1 and 5 accepted; 0 and 6 rejected",
      ["accepted", "accepted", "rejected", "rejected"],
      [error_message(storage.validate_rating, x) for x in ("1", "5", "0", "6")])

# 3  Invalid rating text
check(3, "Invalid rating 'abc' (not a number)", "rejected",
      error_message(storage.validate_rating, "abc"))

# 4  Invalid date formats / future date
check(4, "Invalid dates: '20-11-2026', '2026-13-45', '2099-01-01'",
      ["rejected", "rejected", "rejected"],
      [error_message(storage.validate_date, x) for x in ("20-11-2026", "2026-13-45", "2099-01-01")])

# 5  Missing data file does not crash the program
check(5, "Loading a file that does not exist", ([], 0),
      storage.load_feedback("no_such_file.csv"))

# 6  Ranking order and minimum-review rule
data = [rec("2026-11-01", "Lunch", "A", 5), rec("2026-11-02", "Lunch", "A", 4),
        rec("2026-11-03", "Lunch", "A", 5),
        rec("2026-11-01", "Lunch", "B", 2), rec("2026-11-02", "Lunch", "B", 3),
        rec("2026-11-03", "Lunch", "B", 1),
        rec("2026-11-01", "Lunch", "C", 5), rec("2026-11-02", "Lunch", "C", 5)]  # only 2 reviews
ranking = [(d, round(a, 2), c) for d, a, c in analysis.rank_dishes(data)]
check(6, "Ranking: A(avg 4.67) above B(avg 2.0); C ignored (only 2 reviews)",
      [("A", 4.67, 3), ("B", 2.0, 3)], ranking)

# 7  Meal summary
ms = {m: (round(a, 2), c) for m, (a, c) in analysis.meal_summary(data).items()}
check(7, "Meal summary for the same data (8 reviews, all Lunch)",
      {"Lunch": (3.75, 8)}, ms)

# 8  Trend detection (falling ratings over three weeks)
trend_data = [rec("2026-10-19", "Lunch", "X", 5), rec("2026-10-26", "Lunch", "X", 4),
              rec("2026-11-02", "Lunch", "X", 3)]
check(8, "Weekly trend with ratings 5 -> 4 -> 3",
      "DECLINING (-2.00)", analysis.trend_direction(analysis.weekly_trend(trend_data)))

# 9  Complaint keyword detection counts only low-rated comments
cdata = [rec("2026-11-01", "Dinner", "Y", 2, "Too oily and cold"),
         rec("2026-11-02", "Dinner", "Y", 5, "Not oily at all, loved it"),
         rec("2026-11-03", "Dinner", "Y", 1, "Oily! Oily!")]
check(9, "Complaint detection: only ratings <= 3, each keyword once per comment",
      {"oily": 2, "cold": 1}, analysis.complaint_counts(cdata))

# 10 Damaged CSV rows are skipped
tmp = os.path.join(tempfile.gettempdir(), "test_damaged.csv")
with open(tmp, "w", encoding="utf-8") as f:
    f.write("date,meal,dish,rating,comment\n")
    f.write("2026-11-01,Lunch,Dal Fry,4,Good\n")        # valid
    f.write("not-a-date,Lunch,Dal Fry,4,Good\n")        # bad date
    f.write("2026-11-02,Brunch,Dal Fry,4,Good\n")       # bad meal
    f.write("2026-11-03,Lunch,Dal Fry,9,Good\n")        # bad rating
records, skipped = storage.load_feedback(tmp)
os.remove(tmp)
check(10, "CSV with 1 valid and 3 damaged rows", (1, 3), (len(records), skipped))

print(f"SUMMARY: {passed} of {total} tests passed")
