# Viva notes (read before the evaluation)

Each member should be able to explain ALL three files, not only their own. Practise saying each answer in your own words.

## Big picture (30 seconds)
"Our program stores mess feedback in a CSV file. `storage.py` checks and saves the data, `analysis.py` does the calculations (ranking, trends, complaints, suggestions), and `main.py` is the menu that connects everything."

## storage.py
- **validate_* functions**: each one checks one field and raises `ValueError` with a message if it is wrong. `ask()` in main.py catches this with `try/except` and asks again.
- **validate_dish**: `" ".join(text.split())` removes extra spaces, `.title()` makes "poha" and "POHA" the same dish.
- **load_feedback**: reads with `csv.DictReader`; bad rows are skipped and counted; a missing file returns `[]` instead of crashing (`FileNotFoundError`).
- **append_feedback**: opens the file in `"a"` (append) mode; writes the header only if the file is new.

## analysis.py
- **rank_dishes**: builds a dictionary dish -> list of ratings, averages them, keeps dishes with at least 3 reviews, sorts with `key=lambda t: (-t[1], -t[2])` (highest average first, more reviews wins a tie).
- **weekly_trend / week_label**: `isocalendar()` gives the year and week number; ratings are grouped by week.
- **trend_direction**: last week average minus first week average; +0.3 or more = improving, -0.3 or less = declining.
- **find_declining_dishes**: sorts one dish's reviews by date, splits them into older half and newer half, alerts if the average drops by 0.5 or more.
- **complaint_counts**: only ratings 3 or below; the `seen` set makes each keyword count once per comment.
- **generate_suggestions**: if / elif rules on the average (>= 4.2 keep, < 3.5 improve, < 2.5 revisit) plus the dish's top complaint.

## main.py
- `while True` loop shows the menu; `if / elif` chooses the action; unknown input prints "Invalid choice".
- After adding feedback the data is reloaded so new records appear in the analysis immediately.

## Questions you may be asked
1. Why do we need at least 3 reviews to rank a dish? (One or two ratings can give a misleading average.)
2. What happens if feedback.csv is missing or has a damaged row? (Empty list / row skipped and counted.)
3. Why `"a"` mode in append_feedback and `"w"` for the report? (Append adds a row; write replaces the old report.)
4. What is the output of `rank_dishes` for A = 5,4,5 and B = 2,3,1? (A 4.67 first, then B 2.0.)
5. Small modification examples: change the "improve" limit from 3.5 to 3.0; add a new complaint word such as "burnt" to `COMPLAINT_FIXES`; change the minimum reviews (`MIN_REVIEWS`) from 3 to 5. Know the exact line for each.
