# d1_exceptions.py: try/except/finally, file I/O


def safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return None


def to_int(s):
    try:
        return int(s)
    except ValueError:
        return -1


def get_field(row, key):
    try:
        return row[key]
    except KeyError:
        return "missing"


def read_file(path):
    try:
        with open(path) as f:
            return f.read()
    except FileNotFoundError:
        return "file not found"


def sum_valid(values):
    total, bad = 0, 0
    try:
        for v in values:
            try:
                total += int(v)
            except ValueError:
                bad += 1
    finally:
        print("done")
    return f"sum={total} bad={bad}"


if __name__ == "__main__":
    print(safe_divide(10, 2))              # 5.0
    print(safe_divide(1, 0))               # None
    print(to_int("42"))                    # 42
    print(to_int("abc"))                   # -1
    print(get_field({"id": 1}, "name"))    # missing
    print(read_file("nope.txt"))           # file not found
    print(sum_valid(["1", "x", "3"]))      # done, then sum=4 bad=1
