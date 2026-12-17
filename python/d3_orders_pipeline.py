import csv
import json
from pathlib import Path

JSON_FILE = Path("orders.json")
CSV_FILE = Path("orders.csv")

# Step 1: the data. Orders have different numbers of lines (3, 1, 2)
# so the flatten step visibly turns 3 orders into 6 rows.
purchases = [
    {
        "order_id": 101,
        "items": [
            {"sku": "PEN-BLU", "qty": 10, "price": 1.50},
            {"sku": "NOTEBK-A5", "qty": 3, "price": 4.25},
            {"sku": "STAPLER", "qty": 1, "price": 12.00},
        ],
    },
    {
        "order_id": 102,
        "items": [
            {"sku": "MONITOR-27", "qty": 2, "price": 189.99},
        ],
    },
    {
        "order_id": 103,
        "items": [
            {"sku": "USB-C-CBL", "qty": 4, "price": 7.50},
            {"sku": "KEYBOARD", "qty": 1, "price": 45.00},
        ],
    },
]

# Step 2: save to JSON, then load it back (everything below uses the loaded copy)
with JSON_FILE.open("w") as fh:
    json.dump(purchases, fh, indent=2)

with JSON_FILE.open() as fh:
    loaded = json.load(fh)

print(f"Round-trip identical: {loaded == purchases}")

# Step 3: flatten to one row per line item, carrying the parent order_id
line_rows = []
for order in loaded:
    for line in order["items"]:
        line_rows.append({
            "order_id": order["order_id"],
            "sku": line["sku"],
            "qty": line["qty"],
            "price": line["price"],
        })

# Step 4: write the CSV
columns = ["order_id", "sku", "qty", "price"]
with CSV_FILE.open("w", newline="") as fh:
    writer = csv.DictWriter(fh, fieldnames=columns)
    writer.writeheader()
    writer.writerows(line_rows)

# Check: one CSV row per item
expected = sum(len(o["items"]) for o in loaded)
with CSV_FILE.open(newline="") as fh:
    written = sum(1 for _ in csv.DictReader(fh))
print(f"CSV rows: {written} (items in JSON: {expected})")

# Step 5: revenue per order = sum of qty * price over its items
print("\nRevenue per order")
grand_total = 0.0
for order in loaded:
    revenue = sum(line["qty"] * line["price"] for line in order["items"])
    grand_total += revenue
    print(f"  order {order['order_id']}: {revenue:>8.2f}")
print(f"  {'total':>9}: {grand_total:>8.2f}")
