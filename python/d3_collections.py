from collections import Counter, defaultdict, deque, namedtuple
#
# Counter: top 3 words in a paragraph
# defaultdict(list): employees grouped by department
# deque(maxlen=3): a sliding window
# namedtuple: a Point

text = "the cat saw the dog and the dog saw the cat"
words = text.split()
print(Counter(words).most_common(3))

employees = [('HR', 'Amar'), ('Finance', 'Ram'), ('Engineering', 'Radha'), ('HR', 'Aman'), ('HR', 'Shiva'), ('Finance', 'Prince')]
d = defaultdict(list)
for k, v in employees:
    d[k].append(v)

print(sorted(d.items()))

example_deque = deque(maxlen=3)
for i in [10, 20, 30, 40, 50]:
    example_deque.append(i)
    print(list(example_deque))

Point = namedtuple('Point', ['a', 'b'])   # creates a new class called Point

p = Point(70, 80)
print(p)          # Point(a=70, b=80)   <- readable printout
print(p.a, p.b)   # 70 80               <- access by name
print(p[0], p[1]) # 70 80               <- access by position still works
