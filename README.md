# Mess / Cafeteria Feedback Analyzer

Python project for **Computational Thinking and Programming (2026CSAE100)**, Bennett University.

Team: Priyanshi Singh (S26CSEU3345), Abhishek Aggarwal (S26CSEU3424), Aniket Gussain (S26CSEU3350)

## What it does
Students' ratings (1-5) and comments for mess/cafeteria dishes are stored in a CSV file and analysed to:
- rank dishes and summarise each meal (breakfast, lunch, snacks, dinner)
- show weekly trends and alert when a dish is getting worse
- find repeated complaints (oily, cold, bland, salty ...) in low-rated comments
- give rule-based suggestions (KEEP / IMPROVE / REVISIT) and generate `report.txt`

## Files
| File | Purpose |
|---|---|
| `main.py` | Menu and user interface (run this) |
| `analysis.py` | Ranking, trends, complaints, suggestions, report text |
| `storage.py` | Input validation and CSV reading/writing |
| `feedback.csv` | Sample data (160 reviews, 19 Oct - 22 Nov 2026) |
| `test_cases.py` | Automatic tests (10 tests) |
| `sample_report.txt` | Example of the generated report |
| `images/` | Output screenshots and flowcharts used in the report |

## How to run
Python 3.8+ is enough; only standard-library modules are used (csv, datetime, os).
```
python main.py
python test_cases.py
```
