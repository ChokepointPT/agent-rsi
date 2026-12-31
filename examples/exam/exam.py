"""Pick the best strategy on the old days, then let it sit an exam on days it has never seen.

    python3 exam.py                      Apple: every pair of moving averages, 10,948 of them, ten seconds
    python3 exam.py NVDA .6              another ticker, another share of days to pick on
    python3 exam.py 2330                 Taiwan stocks and funds work too
    python3 exam.py all                  11 names, three ways to cut the days, 33 exams, about five minutes

Python 3, nothing to install. Uses the prices of ../cross/cross.py, keep both folders next to each other.
The rule: own it while the short average (2 to 50 days) is above the long one (10 to 250 days), otherwise
hold cash. The signal is known at the close, the trade happens at the next open, every trade costs a fee.
The best pair is picked on the first 70 % of the days only. The other 30 % is the exam, taken once.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'cross'))
import cross                                                                        # noqa: E402

PAIRS = [(a, b) for a in range(2, 51) for b in range(10, 251) if a < b]
SHARES = (.6, .7, .8)


def prices(name):
    """All days there are, kept in the folder `prices`."""
    saved = HERE / 'prices' / f'{name}.json'
    if not saved.exists():
        rows = cross.taiwan(name) if name[0].isdigit() else cross.us(name, 0)
        saved.parent.mkdir(exist_ok=True)
        saved.write_text(json.dumps(rows))
    return json.loads(saved.read_text())


def fees(name):
    return cross.costs(name) if name[0].isdigit() else (.001, .001)                 # US: 0.1 % for every trade


def trades(short, long):
    """Days on whose open the position changes: bought, sold, bought, sold ..."""
    above = [a is not None and b is not None and a > b for a, b in zip(short, long)]
    return [i + 1 for i in range(1, len(above)) if above[i] != above[i - 1]]


def result(days, first, last, opens, final, buy, sell):
    """What 1 becomes between the open of day `first` and the close of day `last`. Starts with cash."""
    inside = [d for d in days if first < d <= last]
    owned = sum(d <= first for d in days) % 2 == 1                                  # the signal of the evening before
    money, entry = 1.0, opens[first] if owned else None
    if owned:
        money *= 1 - buy
    for d in inside:
        if entry is None:
            entry, money = opens[d], money * (1 - buy)
        else:
            entry, money = None, money * opens[d] / entry * (1 - sell)
    return money * final / entry if entry else money


def exam(name, share=.7):
    rows = prices(name)
    days, opens, closes = zip(*rows)
    cut, end = int(len(rows) * share), len(rows) - 1
    buy, sell = fees(name)
    averages = {n: cross.average(closes, n) for n in sorted({x for p in PAIRS for x in p})}
    table = {}
    for a, b in PAIRS:
        t = trades(averages[a], averages[b])
        table[a, b] = (result(t, 0, cut - 1, opens, closes[cut - 1], buy, sell), result(t, cut, end, opens, closes[end], buy, sell))
    hold = (closes[cut - 1] / opens[0] * (1 - buy), closes[end] / opens[cut] * (1 - buy))
    best = max(table, key=lambda p: table[p][0])
    return dict(name=name, days=days, cut=cut, table=table, hold=hold, best=best,
                place=1 + sum(v[1] > table[best][1] for v in table.values()),
                ahead=[sum(v[i] > hold[i] for v in table.values()) for i in (0, 1)])


def show(r):
    (a, b), days, cut = r['best'], r['days'], r['cut']
    first, second = r['table'][r['best']]
    print(f"{r['name']}  {days[0]} to {days[cut - 1]}: the best of {len(PAIRS):,} pairs is {a} and {b} days, {first:.1f} times. Doing nothing: {r['hold'][0]:.1f} times.")
    print(f"      the exam, {days[cut]} to {days[-1]}: {second:.2f} times, place {r['place']:,}. Doing nothing: {r['hold'][1]:.2f} times. Pairs ahead of doing nothing: {r['ahead'][1]:,}.")


def everything():
    for share in SHARES:
        lost, places = 0, []
        for name in cross.NAMES:
            r = exam(name, share)
            show(r)
            lost += r['table'][r['best']][1] < r['hold'][1]
            places.append(r['place'])
        print(f'== picked on the first {share:.0%}: the winner fell behind doing nothing in {lost} of {len(places)} exams, '
              f'average place {sum(places) / len(places):,.0f} of {len(PAIRS):,}\n')


if __name__ == '__main__':
    args = sys.argv[1:] or ['AAPL']
    everything() if args[0] == 'all' else show(exam(args[0], float(args[1]) if len(args) > 1 else .7))
