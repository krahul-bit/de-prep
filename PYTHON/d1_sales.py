# d1_sales.py: write CSV, read it back, total per category, write JSON
import csv
import json

WRITE_CSV = True  # set to False (and delete sales.csv) to test the missing-file path

rows = [
    ("2026-12-01", "books", 120.0),
    ("2026-12-01", "games", 60.0),
    ("2026-12-02", "music", 15.0),
    ("2026-12-02", "books", 80.0),
    ("2026-12-03", "games", 45.0),
    ("2026-12-03", "music", 25.0),
    ("2026-12-04", "books", 30.0),
    ("2026-12-04", "games", 90.0),
    ("2026-12-05", "music", 10.0),
    ("2026-12-05", "books", 50.0),
]

if WRITE_CSV:
    with open("sales.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "category", "amount"])
        writer.writerows(rows)

totals = {}
try:
    with open("sales.csv", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cat = row["category"]
            totals[cat] = totals.get(cat, 0) + float(row["amount"])
except FileNotFoundError:
    print("sales.csv not found, run the writer first")
else:
    print(totals)
    with open("totals.json", "w") as f:
        json.dump(totals, f, indent=2)
    print("wrote totals.json")
