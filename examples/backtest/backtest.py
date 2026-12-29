"""python3 backtest.py      runs strategy.py on data.csv, prints the result, adds a line to tries.log and keeps the version in tries/
strategy.py must contain  weights(history):  history = {"A": [...], "B": [...], "C": [...], "D": [...]}, all closes up to yesterday, oldest first.
It returns how much of the money goes into each, for example {"A": 0.25, "D": 0.5}. Nothing below 0, all together at most 1, the rest is cash.
The change is made at today's close and costs 0.1 % of what is moved. It earns from tomorrow on."""
import csv, importlib.util, shutil
from pathlib import Path

FEE, START = 0.001, 250          # the first 250 days are only history


def load(path):
    rows = list(csv.DictReader(open(path)))
    return {k: [float(r[k]) for r in rows] for k in "ABCD"}


def run(weights, p, start=START):
    n, money, top, worst, w, moved = len(p["A"]), 1.0, 1.0, 0.0, dict.fromkeys("ABCD", 0.0), 0.0
    for t in range(start, n - 1):
        got = weights({k: v[:t] for k, v in p.items()}) or {}
        new = {k: max(0.0, float(got.get(k, 0) or 0)) for k in "ABCD"}
        s = sum(new.values())
        if s > 1: new = {k: x / s for k, x in new.items()}
        turn = sum(abs(new[k] - w[k]) for k in new)
        moved += turn
        money *= 1 - FEE * turn
        r = {k: p[k][t + 1] / p[k][t] - 1 for k in new}
        g = 1 + sum(new[k] * r[k] for k in new)
        money *= g
        w = {k: new[k] * (1 + r[k]) / g for k in new}
        top = max(top, money)
        worst = min(worst, money / top - 1)
    return money - 1, worst, moved


def hold(p, start=START):
    n = len(p["A"])
    return sum(p[k][n - 1] / p[k][start] for k in "ABCD") / 4 * (1 - FEE) - 1


if __name__ == "__main__":
    here = Path(__file__).parent
    spec = importlib.util.spec_from_file_location("strategy", here / "strategy.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    p = load(here / "data.csv")
    a, b, c = run(m.weights, p)
    line = f"return {a * 100:+.1f}%   worst drop {b * 100:.1f}%   traded {c:.0f} times the money"
    print(line, f"  (a quarter of each, never touched: {hold(p) * 100:+.1f}%)")
    (here / "tries").mkdir(exist_ok=True)
    n = len(list((here / "tries").glob("*.py"))) + 1
    shutil.copy(here / "strategy.py", here / "tries" / f"{n:03d}.py")
    open(here / "tries.log", "a").write(f"{n:03d} {line}\n")
