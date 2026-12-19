import csv
from collections import Counter
from pathlib import Path
from random import Random

ROOT = Path(__file__).parent
N = 100_000


def duration(work, samples, rng):
    weeks = 0
    while work > 0:
        work -= rng.choice(samples)
        weeks += 1
    return weeks


def monte_carlo(tasks, history, model, rng, iterations=N):
    """Вернуть число прогонов для каждого срока завершения в неделях."""
    if model not in ("count", "hours"):
        raise ValueError(model)
    samples = [float(row[model]) for row in history]
    runs = Counter()
    for _ in range(iterations):
        if model == "count":
            work = len(tasks)
        else:
            work = sum(
                rng.triangular(float(t["low"]), float(t["high"]), float(t["mode"]))
                for t in tasks
            )
        weeks = duration(work, samples, rng)
        runs[weeks] += 1
    return runs


def main():
    rng = Random(42)
    with (ROOT / "tasks.csv").open() as f:
        tasks = list(csv.DictReader(f))
    with (ROOT / "history.csv").open() as f:
        history = list(csv.DictReader(f))

    with (ROOT / "forecast.csv").open("w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["model", "weeks", "runs", "cdf"])
        for model in ("count", "hours"):
            runs = monte_carlo(tasks, history, model, rng)
            total = 0
            for week, n in sorted(runs.items()):
                total += n
                out.writerow([model, week, n, total / N])


if __name__ == "__main__":
    main()
