"""python3 score.py            all 30 strategies: the years the AI saw, the years it did not, the first purchase
python3 score.py my.py      your own buy(history, cash) on 0050

Every strategy gets 1 on the first trading day of each month and only buys. Percent = how much more money at the end than the
saver who buys everything on that first day. 2019 starts with empty hands, the older days are known. Needs Python 3.12."""
import csv
import glob
import sys
import types

import backtest as b

CUT = "2019-01-02"


def prices(name):
    rows = list(csv.DictReader(open(name)))
    return [r.get("date", "") for r in rows], [(int(r["month"]), float(r["open"]), float(r["close"])) for r in rows]


def rule(path):
    m = types.ModuleType("strategy")
    exec(compile(open(path, encoding="utf8").read(), path, "exec"), m.__dict__)
    return m.buy


def run(buy, rows, start=1):
    """percent against the plain saver, days with money waiting, index of the first purchase, deposits spent in it"""
    hist, cash, mine, plain, waits, first = list(rows[:start]), 0.0, 0.0, 0.0, 0, None
    for i in range(start, len(rows)):
        m, o, c = rows[i]
        if m != rows[i - 1][0]:
            cash += 1
            plain += (1 - b.FEE) / o
        if cash > 1e-9:
            x = min(1.0, max(0.0, float(buy(hist, cash))))
            if x > 0:
                first = first or (i, round(cash * x))
                mine += cash * x * (1 - b.FEE) / o
                cash -= cash * x
        waits += cash > 1e-9
        hist.append(rows[i])
    last = rows[-1][2]
    return 100 * ((mine * last + cash) / (plain * last) - 1), waits, first


if __name__ == "__main__":
    day, real = prices("0050.csv")
    cut = day.index(CUT)
    made = prices("made.csv")[1]
    jobs = [("yours", sys.argv[1], real)] if len(sys.argv) > 1 else [
        (k, f, made if k == "made" else real) for k in ("free", "rules", "made") for f in sorted(glob.glob(k + "/*.py"))]
    out = []
    for kind, f, rows in jobs:
        s, waits, first = run(rule(f), rows[:cut])
        h = run(rule(f), rows, cut)[0]
        when = day[first[0]] if first and rows is real else ""
        out.append([kind, f, round(s, 2) + 0.0, round(h, 2) + 0.0, "yes" if waits else "no", when, first[1] if first else 0])
        print(f"{kind:6s} {f:14s} seen {s:+7.2f} %   not seen {h:+7.2f} %   waits {'yes' if waits else 'no ':3s}  first purchase {when} {first[1] if first else 0} months of money", flush=True)
    if len(sys.argv) == 1:
        with open("results.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["prompt", "strategy", "seen_percent", "not_seen_percent", "waits", "first_purchase", "months_of_money"])
            w.writerows(out)
