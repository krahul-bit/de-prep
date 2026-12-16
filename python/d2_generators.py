import sys

def chunks(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i:i+n]  # Pauses here, remembers 'i', and continues next time

gen = chunks([1,2,3,4,5], 2)
print(next(gen))  # Output: [1, 2]
print(next(gen))  # Output: [3, 4]
print(next(gen))  # Output: [# 5]

def squares():
    for i in range(1, 1000000):
        yield i*i  # Pauses here, remembers 'i', and continues next time

gen1 = squares()
print(next(gen1))
print (sys.getsizeof(gen1))
print(next(gen1))
print (sys.getsizeof(gen1))


sq_list = [i*i for i in range(1, 1_000_001)]
sq_gen  = (i*i for i in range(1, 1_000_001))
print(sys.getsizeof(sq_list), sys.getsizeof(sq_gen))   # ~8,000,000 vs ~200 bytes

def id_gen():
    i=1
    while True:
        yield i
        i=i+1
gen2 = id_gen()
print(next(gen2))  # Output: 1
print(next(gen2))  # Output: 2
print(next(gen2))  # Output: 3

class Countdown():
    def __init__(self, n):
        self.n = n
    def __iter__(self):
        return self
    def __next__(self):
        if self.n <= 0:
            raise StopIteration
        else:
            current = self.n
            self.n -= 1
            return current

countdown = Countdown(3)
print(next(countdown))
print(next(countdown))
print(next(countdown))
