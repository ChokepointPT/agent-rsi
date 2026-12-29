"""python3 touch.py winner.py     how much of a backtest is left when its numbers are rounded, or when it sees prices one day later"""
import re, sys
from pathlib import Path

import backtest as b

src, p = Path(sys.argv[1]).read_text(), b.load(Path(__file__).parent / "shown.csv")


def run(code, late=0):
    m = {}
    exec(compile(code, "strategy", "exec"), m)
    w = m["weights"]
    return 1 + b.run((lambda h: w({k: v[:-1] for k, v in h.items()})) if late else w, p)[0]


print(f"as written                 1 -> {run(src):,.0f}")
print(f"every threshold rounded    1 -> {run(re.sub(r'< (-?[0-9.]+)', lambda m: '< ' + str(float(round(float(m[1])))), src)):,.0f}")
print(f"one day late               1 -> {run(src, 1):,.0f}")
