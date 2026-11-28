"""
analysis.py  -  Computational module
Mess / Cafeteria Feedback Analyzer (2026CSAE100)

Contains the problem-solving logic of the project:
  * ranking / scoring of dishes
  * meal-wise summary
  * weekly trend detection
  * complaint keyword (pattern) identification
  * rule-based suggestions and alerts
  * automatic report generation
"""

from datetime import datetime
from storage import MEALS

MIN_REVIEWS = 3          # a dish needs at least this many reviews to be ranked

# Complaint keyword -> suggested action (dictionary)
COMPLAINT_FIXES = {
    "oily": "reduce the amount of oil used in cooking",
    "cold": "serve food hot / improve food holding temperature",
    "salty": "reduce salt and standardise the recipe",
    "bland": "improve seasoning and spices",
    "stale": "use fresh ingredients and avoid reheating old food",
    "undercooked": "increase cooking time and check before serving",
    "overcooked": "reduce cooking time",
    "late": "start serving on time",
    "dirty": "improve hygiene and cleaning of utensils",
    "hair": "enforce hair-caps / gloves for kitchen staff",
    "small": "increase the portion size",
}


# ---------------------------------------------------------------
# Small helper functions
# ---------------------------------------------------------------
def average(values):
    """Average of a list of numbers (0 for an empty list)."""
    if len(values) == 0:
        return 0
    return sum(values) / len(values)


def make_bar(value, max_value=5, width=20):
    """Text bar for simple visualisation, e.g. 3.5/5 -> '##############'."""
    return "#" * int(round(value / max_value * width))


def sorted_by_date(records):
    """Return records in chronological order (ISO dates sort correctly)."""
    return sorted(records, key=lambda r: r["date"])


def week_label(date_text):
    """Convert '2026-11-20' into an ISO week label such as '2026-W47'."""
    iso = datetime.strptime(date_text, "%Y-%m-%d").isocalendar()
    return f"{iso[0]}-W{iso[1]:02d}"


# ---------------------------------------------------------------
# 1. Ranking / scoring of dishes
# ---------------------------------------------------------------
def dish_ratings(records):
    """Dictionary: dish -> list of ratings."""
    result = {}
    for r in records:
        result.setdefault(r["dish"], []).append(r["rating"])
    return result


def rank_dishes(records, min_reviews=MIN_REVIEWS):
    """Return a list of tuples (dish, average, count) sorted from best to worst.
    Dishes with fewer than min_reviews reviews are left out because their
    average would not be reliable."""
    ranking = []
    for dish, ratings in dish_ratings(records).items():
        if len(ratings) >= min_reviews:
            ranking.append((dish, average(ratings), len(ratings)))
    # highest average first; if equal, the dish with more reviews first
    ranking.sort(key=lambda t: (-t[1], -t[2]))
    return ranking


# ---------------------------------------------------------------
# 2. Meal-wise summary
# ---------------------------------------------------------------
def meal_summary(records):
    """Dictionary: meal -> (average rating, number of reviews)."""
    summary = {}
    for meal in MEALS:
        ratings = [r["rating"] for r in records if r["meal"] == meal]
        if ratings:
            summary[meal] = (average(ratings), len(ratings))
    return summary


# ---------------------------------------------------------------
# 3. Trend detection
# ---------------------------------------------------------------
def weekly_trend(records, meal=None):
    """Return a list of tuples (week, average, count) in week order.
    If meal is given, only that meal is considered."""
    weeks = {}
    for r in records:
        if meal is None or r["meal"] == meal:
            weeks.setdefault(week_label(r["date"]), []).append(r["rating"])
    return [(w, average(weeks[w]), len(weeks[w])) for w in sorted(weeks)]


def trend_direction(weekly):
    """Compare the first and last week and describe the trend."""
    if len(weekly) < 2:
        return "Not enough data (need at least 2 weeks)"
    change = weekly[-1][1] - weekly[0][1]
    if change >= 0.3:
        return f"IMPROVING (+{change:.2f})"
    if change <= -0.3:
        return f"DECLINING ({change:.2f})"
    return f"STABLE ({change:+.2f})"


def find_declining_dishes(records, min_reviews=4, drop=0.5):
    """Find dishes whose recent ratings are clearly lower than their older ones.
    The reviews of each dish are split into an older half and a newer half."""
    declining = []
    by_dish = {}
    for r in sorted_by_date(records):
        by_dish.setdefault(r["dish"], []).append(r["rating"])
    for dish, ratings in by_dish.items():
        if len(ratings) >= min_reviews:
            mid = len(ratings) // 2
            old_avg = average(ratings[:mid])
            new_avg = average(ratings[mid:])
            if old_avg - new_avg >= drop:
                declining.append((dish, old_avg, new_avg))
    return declining


# ---------------------------------------------------------------
# 4. Pattern identification: complaint keywords
# ---------------------------------------------------------------
def extract_words(comment):
    """Lower-case a comment and split it into plain words."""
    for ch in ".,!?;:()'\"-":
        comment = comment.replace(ch, " ")
    return comment.lower().split()


def complaint_counts(records, max_rating=3, dish=None):
    """Count complaint keywords found in comments of low-rated reviews.
    Returns a dictionary keyword -> count. Optionally for a single dish."""
    counts = {}
    for r in records:
        if r["rating"] <= max_rating and (dish is None or r["dish"] == dish):
            seen = set()                       # count a keyword once per comment
            for word in extract_words(r["comment"]):
                if word in COMPLAINT_FIXES and word not in seen:
                    seen.add(word)
                    counts[word] = counts.get(word, 0) + 1
    return counts


def top_complaints(counts, n=5):
    """Return the n most frequent complaints as a list of (keyword, count)."""
    return sorted(counts.items(), key=lambda t: (-t[1], t[0]))[:n]


# ---------------------------------------------------------------
# 5. Rule-based suggestions and alerts
# ---------------------------------------------------------------
def generate_suggestions(records):
    """Apply simple rules to the analysed data and return a list of messages."""
    suggestions = []

    for dish, avg, count in rank_dishes(records):
        extra = ""
        complaints = top_complaints(complaint_counts(records, dish=dish), 1)
        if complaints:
            word = complaints[0][0]
            extra = f" Most common complaint: '{word}' -> {COMPLAINT_FIXES[word]}."
        if avg < 2.5:
            suggestions.append(f"REVISIT / REMOVE: {dish} (avg {avg:.2f}/5 from {count} reviews).{extra}")
        elif avg < 3.5:
            suggestions.append(f"IMPROVE: {dish} (avg {avg:.2f}/5 from {count} reviews).{extra}")
        elif avg >= 4.2:
            suggestions.append(f"KEEP & PROMOTE: {dish} (avg {avg:.2f}/5 from {count} reviews).")

    for dish, old_avg, new_avg in find_declining_dishes(records):
        suggestions.append(f"ALERT: {dish} is getting worse (recent avg {new_avg:.2f} vs earlier {old_avg:.2f}).")

    summary = meal_summary(records)
    if summary:
        worst_meal = min(summary, key=lambda m: summary[m][0])
        if summary[worst_meal][0] < 3.5:
            suggestions.append(f"FOCUS AREA: {worst_meal} has the lowest meal average ({summary[worst_meal][0]:.2f}/5).")

    return suggestions


# ---------------------------------------------------------------
# 6. Automatic report generation
# ---------------------------------------------------------------
def build_report(records):
    """Create the full analysis report as one string."""
    lines = []
    line = "=" * 60
    lines.append(line)
    lines.append("   MESS / CAFETERIA FEEDBACK REPORT")
    lines.append("   Generated on: " + datetime.now().strftime("%Y-%m-%d %H:%M"))
    lines.append(line)

    if not records:
        lines.append("No feedback data available.")
        return "\n".join(lines)

    all_ratings = [r["rating"] for r in records]
    lines.append(f"Total reviews : {len(records)}")
    lines.append(f"Overall average: {average(all_ratings):.2f} / 5")
    lines.append(f"Dates covered : {sorted_by_date(records)[0]['date']} to {sorted_by_date(records)[-1]['date']}")

    ranking = rank_dishes(records)
    lines.append("\n--- TOP 3 DISHES ---")
    for i, (dish, avg, count) in enumerate(ranking[:3], start=1):
        lines.append(f"{i}. {dish:<22} {avg:.2f}  ({count} reviews)")
    lines.append("\n--- BOTTOM 3 DISHES ---")
    for i, (dish, avg, count) in enumerate(ranking[::-1][:3], start=1):
        lines.append(f"{i}. {dish:<22} {avg:.2f}  ({count} reviews)")

    lines.append("\n--- MEAL-WISE AVERAGE ---")
    for meal, (avg, count) in meal_summary(records).items():
        lines.append(f"{meal:<10} {avg:.2f}  {make_bar(avg)}  ({count})")

    weekly = weekly_trend(records)
    lines.append("\n--- WEEKLY TREND (all meals) ---")
    for week, avg, count in weekly:
        lines.append(f"{week}  {avg:.2f}  {make_bar(avg)}  ({count})")
    lines.append("Trend: " + trend_direction(weekly))

    lines.append("\n--- TOP COMPLAINTS (ratings 3 or below) ---")
    complaints = top_complaints(complaint_counts(records))
    if complaints:
        for word, count in complaints:
            lines.append(f"'{word}': {count} mentions")
    else:
        lines.append("No complaint keywords found.")

    lines.append("\n--- SUGGESTIONS & ALERTS ---")
    suggestions = generate_suggestions(records)
    if suggestions:
        for s in suggestions:
            lines.append("* " + s)
    else:
        lines.append("No action needed.")
    lines.append(line)
    return "\n".join(lines)
