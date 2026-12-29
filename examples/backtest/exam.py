"""python3 exam.py FOLDER_OR_FILE ...     every strategy on the years the AI saw and on the years it never saw
Give it a folder made by new.py, or any .py file with a weights(history) function: your own strategy too."""
import importlib.util, sys
from pathlib import Path

import backtest as b

here = Path(__file__).parent


def strategy(f):
    spec = importlib.util.spec_from_file_location("s_" + f.resolve().parent.name + "_" + f.stem, f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.weights


shown, hidden = b.load(here / "shown.csv"), b.load(here / "hidden.csv")
k = {c: shown[c][-1] / hidden[c][0] for c in "ABCD"}                             # the hidden years start where the shown ones end,
both = {c: shown[c] + [x * k[c] for x in hidden[c][1:]] for c in "ABCD"}         # so a strategy has its history on the first hidden day
start = len(shown["A"]) - 1
print(f"{'':24s}{'1 became (shown)':>20s}{'worst drop':>12s}{'1 became (hidden)':>20s}{'worst drop':>12s}")
print(f"{'nothing, a quarter each':24s}{1 + b.hold(shown):20,.2f}{'':12s}{1 + b.hold(both, start):20,.2f}")
for f in map(Path, sys.argv[1:]):
    f = f / "strategy.py" if f.is_dir() else f
    w = strategy(f)
    a, z = b.run(w, shown), b.run(w, both, start)
    print(f"{(f.parent.name if f.name == 'strategy.py' else f.name):24s}{1 + a[0]:20,.2f}{a[1] * 100:11.0f}%{1 + z[0]:20,.2f}{z[1] * 100:11.0f}%")
