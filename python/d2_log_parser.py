import time
import random
from dataclasses import dataclass, asdict
import json
from datetime import datetime, timedelta

from d2_decorators import timer

with open("sample.log", "w", newline="") as f:
    base = datetime(2026, 12, 15, 21, 0, 0)
    for i in range(30):
        level=random.choice(["INFO", "INFO", "WARN", "ERROR"])
        message=random.choice(["3 rows had null amount", "Loaded 1200 rows from sales.csv", "Connection to warehouse timed out",  "Paid"])
        ts = (base + timedelta(seconds=i)).strftime("%Y-%m-%d %H:%M:%S")

        f.write(f"{ts} {level} {message}\n")

def read_log(path):
    with open(path) as f:
        for line in f:
            yield line.strip()

# for line in read_log("sample.log"): print(line)
@dataclass
class LogEntry:
    timestamp: str
    level: str
    message: str

def parse(line):

    parts = line.split(" ", 3)  # ['2026-12-15', '21:00:00', 'INFO', 'Pipeline started']
    date, time_, level, message = parts
    return LogEntry(f"{date} {time_}", level, message)

entries = [parse(line) for line in read_log("sample.log")]
print(entries[0])
print(entries[1])
print(entries[2])

counts = {}
for e in entries:
    counts[e.level] = counts.get(e.level, 0) + 1
print(counts)


def read_log(path):
    with open(path) as f:
        for line in f:
            yield line.strip()


for line in read_log("sample.log"): print(line)


@dataclass
class LogEntry:
    timestamp: str
    level: str
    message: str


def parse(line):
    parts = line.split(" ", 3)  # ['2026-12-15', '21:00:00', 'INFO', 'Pipeline started']
    date, time_, level, message = parts
    return LogEntry(f"{date} {time_}", level, message)


counts = {}
for e in entries:
    counts[e.level] = counts.get(e.level, 0) + 1
print(counts)

# top level: imports, timer, LogEntry, read_log, parse

@timer
def main():
    entries = [parse(line) for line in read_log("sample.log")]
    print(entries[0])
    print(entries[1])
    print(entries[2])

    counts = {}
    for e in entries:
        counts[e.level] = counts.get(e.level, 0) + 1
    print(counts)
    errors = [e for e in entries if e.level == "ERROR"]
    with open("errors.json", "w") as f:
        json.dump([asdict(e) for e in errors], f, indent=2)
    # errors = [parse(line) for line in read_log("errors.json")]
    with open("errors.json") as f:
        loaded = json.load(f)
    print(len(loaded), loaded[0])
    # json.dump

if __name__ == "__main__":
    main()
