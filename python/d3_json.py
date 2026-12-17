import csv
import json


orders = [
    {"order_id": 1, "items": [{"sku": "A1", "qty": 2, "price": 10.0},
                              {"sku": "B2", "qty": 1, "price": 25.0}]},
    {"order_id": 2, "items": [{"sku": "C1", "qty": 22, "price": 11.0},
                              {"sku": "D2", "qty": 11, "price": 22.0}]},
    {"order_id": 3, "items": [{"sku": "E1", "qty": 20, "price": 100.0},
                              {"sku": "F1", "qty": 10, "price": 250.0}]},
]

with open("orders.json", "w") as f:
    json.dump(orders, f, indent=2)

with open("orders.json") as k:
    data = json.load(k)
print(len(data), data[0]["order_id"])   # 3 1

rows = []

for order in orders:
    for item in order["items"]:
        rows.append({"order_id": order["order_id"], "sku": item["sku"], "qty": item["qty"], "price": item["price"]})
print(rows)

columns = ["order_id", "sku", "qty", "price"]
with open("orders.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)

with open("orders.csv", newline="") as f:
    csv_rows = list(csv.DictReader(f))
print(f"CSV rows: {len(csv_rows)} (items in JSON: {len(rows)})")
print("CSV order ids:", sorted({r["order_id"] for r in csv_rows}))

print("\nRevenue per order")
grand_total = 0.0
for order in data:
    revenue = sum(item["qty"] * item["price"] for item in order["items"])
    grand_total += revenue
    print(f"  order {order['order_id']}: {revenue:>8.2f}")
print(f"  {'total':>9}: {grand_total:>8.2f}")
