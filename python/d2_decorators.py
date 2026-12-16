import functools
import time
import random

def timer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start1 = time.perf_counter()
        result = func(*args, **kwargs)
        end1 = time.perf_counter()
        run_time = end1 - start1
        print(f"Finished {func.__name__}() in {run_time:.4f} secs")
        return result
    return wrapper

@timer
def timer_Test(num_times):
     for _ in range(num_times):
         sum([number**2 for number in range(10_000)])

timer_Test(100)
print(timer_Test.__name__)


def retry(n):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for i in range(n):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_error = e
                    print(f"attempt {i + 1} failed: {e}")
            raise last_error
        return wrapper
    return decorator

@retry(3)
def flaky():
    if random.random() < 0.7:
        raise ValueError("bad luck")
    return "ok"

print(flaky())


# 1. As a class
class Timer:
    def __enter__(self):
        self.start = time.perf_counter()
        return self
        # record the start time, return self
    def __exit__(self, exc_type, exc, tb):
        self.end = time.perf_counter()
        print(self.end - self.start)
        # print the elapsed time

# 2. With contextlib
from contextlib import contextmanager
@contextmanager
def timer_cm():
    start = time.perf_counter()
    yield                          # the with-block body runs here
    print(f"took {time.perf_counter() - start:.4f} secs")

with Timer(): sum(range(10**6))
with timer_cm(): sum(range(10**6))
