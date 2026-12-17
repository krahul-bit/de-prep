from itertools import chain, groupby, combinations, accumulate, islice

#
# chain three lists
# groupby sorted records by department, with sums
# combinations of 3 from 5
# accumulate for a running total
# islice for the first 5 of a generator
#
chain_t = chain.from_iterable(['ABC', 'DEF','GHI'])
print(list(chain_t))

a = [1, 2]
b = [3, 4]
c = [5, 6]

for x in chain(a, b, c):
    print(x, end=' ')


records = [
    {"dept": "HR", "salary": 50},
    {"dept": "Finance", "salary": 70},
    {"dept": "HR", "salary": 60},
    {"dept": "Finance", "salary": 80},
    {"dept": "Engineering", "salary": 90},
]

# groupby only groups neighbouring equal keys, so sort first or the same dept repeats
records.sort(key=lambda r: r["dept"])
print(records)

for dept, rows in groupby(records, key=lambda r: r["dept"]):
    total =sum(r['salary'] for r in rows)    # sum the salary of each row
    print(dept, total)

items = ['A', 'B', 'C', 'D', 'E']

for i in combinations(items, 3):
    print(i)

sales = [1, 2, 15, 25, 300]

print(list(accumulate(sales)))

def squares():
    n = 1
    while True:
        yield n * n
        n += 1

print(list(islice(squares(), 5)))