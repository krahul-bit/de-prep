# d1_functions.py: functions, default args, *args, **kwargs, lambda


def greet(name, greeting="Hello"):
    return f"{greeting}, {name}!"


def total(*nums):
    return sum(nums)


def build_config(**opts):
    return ", ".join(f"{k}={v}" for k, v in sorted(opts.items()))


def log(level, *msgs, sep=" | "):
    return f"[{level}] {sep.join(msgs)}"


def sort_by(rows, key):
    return sorted(rows, key=lambda r: r[key])


if __name__ == "__main__":
    print(greet("Rahul"))                          # Hello, Rahul!
    print(greet("Rahul", "Hi"))                    # Hi, Rahul!
    print(total(1, 2, 3, 4))                       # 10
    print(total())                                 # 0
    print(build_config(retries=3, env="prod"))     # env=prod, retries=3
    print(log("INFO", "start", "load", "done"))    # [INFO] start | load | done

    rows = [{"name": "b", "rows": 300}, {"name": "a", "rows": 100}, {"name": "c", "rows": 200}]
    print([r["name"] for r in sort_by(rows, "rows")])  # ['a', 'c', 'b']
