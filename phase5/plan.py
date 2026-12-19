import csv
from datetime import datetime, timedelta
from pathlib import Path
from random import Random

root = Path(__file__).parent
tasks = {int(t["id"]): t for t in csv.DictReader((root / "tasks.csv").open())}
pred = {j: set(map(int, t["after"].split())) for j, t in tasks.items()}
succ = {j: {i for i in tasks if j in pred[i]} for j in tasks}
d = {j: int(t["hours"]) for j, t in tasks.items()}
# Each role has capacity one. A task reserves its listed roles throughout.
roles = {j: set(t["role"]) for j, t in tasks.items()}
r = {j: len(roles[j]) for j in tasks}
assert sum(d[j] * r[j] for j in tasks) == 440
es, ef, ls, lf = {}, {}, {}, {}
for j in tasks:  # input in topological order
    es[j] = max((ef[i] for i in pred[j]), default=0)
    ef[j] = es[j] + d[j]
bound = max(ef.values())
for j in reversed(tasks):
    lf[j] = min((ls[i] for i in succ[j]), default=bound)
    ls[j] = lf[j] - d[j]

rules = [
    "SLK",
    "FREE",
    "LST",
    "LFT",
    "LSTLFT",
    "GRPW",
    "LPT",
    "MIS",
    "GRD",
    "GRWC",
    "GCRWC",
    "ROT",
]
keys = {}
for j, s in succ.items():
    keys[j] = [
        ls[j] - es[j],
        min((es[i] for i in s), default=bound) - ef[j],
        ls[j],
        lf[j],
        ls[j] + lf[j],
        -d[j] - sum(d[i] for i in s),
        -d[j],
        -len(s),
        -d[j] * r[j],
        -r[j],
        -r[j] - sum(r[i] for i in s),
        -r[j] / d[j],
    ]


def schedule(order):
    end = {}
    busy = {k: [] for k in "БФД"}
    while len(end) < len(tasks):
        j = next(i for i in order if i not in end and pred[i] <= end.keys())
        start = max((end[i] for i in pred[j]), default=0)
        for a, b in sorted(slot for k in roles[j] for slot in busy[k]):
            if start + d[j] <= a:
                break
            start = max(start, b)
        end[j] = start + d[j]
        for k in roles[j]:
            busy[k].append((start, end[j]))
    return max(end.values()), end


rng = Random(42)
results = {}
for col, name in enumerate(rules):
    results[name] = schedule(sorted(tasks, key=lambda j: keys[j][col]))
for i in range(5000):
    results[f"R{i + 1}"] = schedule(rng.sample(list(tasks), len(tasks)))
best = min(results, key=lambda k: results[k][0])
span, end = results[best]
print(bound, best, span, {k: sum(d[j] for j in tasks if k in roles[j]) for k in "БФД"})
with (root / "scores.csv").open("w") as f:
    w = csv.writer(f)
    w.writerow(["rule", "hours"])
    w.writerows((k, v[0]) for k, v in results.items())


def date(hour, finish=False):
    day, h = divmod(hour - int(finish), 8)
    return (
        datetime(2027, 1, 11, 9)
        + timedelta(days=day + 2 * (day // 5), hours=h + int(finish))
    ).strftime("%d.%m %H:%M")


with (root / "schedule.csv").open("w") as f:
    w = csv.writer(f)
    w.writerow(
        [
            *tasks[1],
            "EST",
            "EFT",
            "LST",
            "LFT",
            "start_h",
            "end_h",
            "start_2027",
            "finish_2027",
        ]
    )
    for j, t in tasks.items():
        a = end[j] - d[j]
        assert all(end[i] <= a for i in pred[j])
        assert all(
            i == j or not roles[j] & roles[i] or end[i] <= a or end[j] <= end[i] - d[i]
            for i in tasks
        )
        w.writerow(
            [
                *t.values(),
                es[j],
                ef[j],
                ls[j],
                lf[j],
                a,
                end[j],
                date(a),
                date(end[j], True),
            ]
        )
