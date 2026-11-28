"""
main.py  -  Menu / user interface module
Mess / Cafeteria Feedback Analyzer (2026CSAE100)

Run this file to start the program:   python main.py
"""

from datetime import datetime
import storage
import analysis

REPORT_FILE = "report.txt"


# ---------------------------------------------------------------
# Input helper
# ---------------------------------------------------------------
def ask(prompt, validator, allow_blank=False):
    """Keep asking until the validator accepts the input (exception handling)."""
    while True:
        text = input(prompt)
        if allow_blank and text.strip() == "":
            return ""
        try:
            return validator(text)
        except ValueError as error:
            print("  Invalid input ->", error)


# ---------------------------------------------------------------
# Menu actions
# ---------------------------------------------------------------
def add_feedback():
    print("\n--- ADD FEEDBACK ---")
    today = datetime.now().strftime("%Y-%m-%d")
    date = ask(f"Date (YYYY-MM-DD) [Enter = today {today}]: ",
               storage.validate_date, allow_blank=True) or today
    print("Meals: 1.Breakfast  2.Lunch  3.Snacks  4.Dinner")
    meal = ask("Meal (name or number): ", storage.validate_meal)
    dish = ask("Dish name: ", storage.validate_dish)
    rating = ask("Rating (1-5): ", storage.validate_rating)
    comment = ask("Comment (optional, Enter to skip): ", storage.validate_comment, allow_blank=True)

    record = storage.make_record(date, meal, dish, rating, comment)
    storage.append_feedback(record)
    print(f"Saved: {record['dish']} ({record['meal']}) rated {record['rating']}/5")


def print_records(records):
    if not records:
        print("No matching feedback found.")
        return
    print(f"\n{'Date':<11}{'Meal':<11}{'Dish':<22}{'Rate':<6}Comment")
    print("-" * 70)
    for r in records:
        print(f"{r['date']:<11}{r['meal']:<11}{r['dish']:<22}{r['rating']:<6}{r['comment']}")
    print(f"({len(records)} record(s))")


def view_feedback(records):
    print("\n--- VIEW FEEDBACK ---")
    print("1. Last 10 entries   2. Filter by meal   3. Search by dish name")
    choice = input("Choose: ").strip()
    ordered = analysis.sorted_by_date(records)
    if choice == "1":
        print_records(ordered[-10:])
    elif choice == "2":
        meal = ask("Meal (name or number): ", storage.validate_meal)
        print_records([r for r in ordered if r["meal"] == meal])
    elif choice == "3":
        text = input("Dish name (or part of it): ").strip().lower()
        if text == "":
            print("Please type something to search.")
        else:
            print_records([r for r in ordered if text in r["dish"].lower()])
    else:
        print("Invalid choice.")


def show_ranking(records):
    print("\n--- DISH RANKING (minimum", analysis.MIN_REVIEWS, "reviews) ---")
    ranking = analysis.rank_dishes(records)
    if not ranking:
        print("Not enough data to rank dishes.")
        return
    print(f"{'Rank':<6}{'Dish':<22}{'Avg':<7}{'Reviews':<9}Chart")
    for i, (dish, avg, count) in enumerate(ranking, start=1):
        print(f"{i:<6}{dish:<22}{avg:<7.2f}{count:<9}{analysis.make_bar(avg)}")
    print(f"\nBest : {ranking[0][0]} ({ranking[0][1]:.2f})")
    print(f"Worst: {ranking[-1][0]} ({ranking[-1][1]:.2f})")


def show_meal_summary(records):
    print("\n--- MEAL-WISE SUMMARY ---")
    summary = analysis.meal_summary(records)
    if not summary:
        print("No data available.")
        return
    for meal, (avg, count) in summary.items():
        print(f"{meal:<10} {avg:.2f}/5  {analysis.make_bar(avg):<20} ({count} reviews)")


def show_trend(records):
    print("\n--- WEEKLY TREND ---")
    print("Enter a meal for a meal-wise trend, or press Enter for all meals.")
    meal = ask("Meal: ", storage.validate_meal, allow_blank=True) or None
    weekly = analysis.weekly_trend(records, meal)
    if not weekly:
        print("No data available.")
        return
    print(f"\n{'Week':<10}{'Avg':<7}{'Reviews':<9}Chart")
    for week, avg, count in weekly:
        print(f"{week:<10}{avg:<7.2f}{count:<9}{analysis.make_bar(avg)}")
    print("Trend:", analysis.trend_direction(weekly))


def show_complaints(records):
    print("\n--- COMPLAINT ANALYSIS (reviews rated 3 or below) ---")
    complaints = analysis.top_complaints(analysis.complaint_counts(records), 8)
    if not complaints:
        print("No complaint keywords found.")
        return
    for word, count in complaints:
        print(f"{word:<12}{count:<4}{'*' * count}   -> {analysis.COMPLAINT_FIXES[word]}")


def show_suggestions(records):
    print("\n--- SUGGESTIONS & ALERTS ---")
    suggestions = analysis.generate_suggestions(records)
    if not suggestions:
        print("No action needed.")
    for s in suggestions:
        print("*", s)


def save_report(records):
    text = analysis.build_report(records)
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"\nReport saved to '{REPORT_FILE}'.")


# ---------------------------------------------------------------
# Main program
# ---------------------------------------------------------------
def main():
    print("=" * 50)
    print("  MESS / CAFETERIA FEEDBACK ANALYZER")
    print("=" * 50)
    records, skipped = storage.load_feedback()
    print(f"Loaded {len(records)} feedback record(s).")
    if skipped > 0:
        print(f"Warning: {skipped} damaged row(s) in the file were ignored.")

    while True:
        print("\n1. Add feedback          5. Weekly trend")
        print("2. View feedback         6. Complaint analysis")
        print("3. Dish ranking          7. Suggestions & alerts")
        print("4. Meal-wise summary     8. Generate report file")
        print("9. Exit")
        try:
            choice = input("Enter choice (1-9): ").strip()
        except EOFError:
            break

        if choice == "1":
            add_feedback()
            records, skipped = storage.load_feedback()   # reload new data
        elif choice == "2":
            view_feedback(records)
        elif choice == "3":
            show_ranking(records)
        elif choice == "4":
            show_meal_summary(records)
        elif choice == "5":
            show_trend(records)
        elif choice == "6":
            show_complaints(records)
        elif choice == "7":
            show_suggestions(records)
        elif choice == "8":
            save_report(records)
        elif choice == "9":
            print("Thank you. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 9.")


if __name__ == "__main__":
    main()
