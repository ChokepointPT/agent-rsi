"""The same backtest with the five mistakes taken out one after another. Let your AI look first, then compare.

    python3 fixed.py                 the table of the film
    python3 fixed.py 20040212        the same with the ranking of another day
    python3 fixed.py days            every day on which a stock rises more than the exchange allows

Python 3 with numpy and pandas, like backtest.py. Both share the folder data/. The first run fetches about 260 tables
from two free sources, one of them has an hourly limit, so it can take two hours. After that it takes a minute.
"""
import sys

import numpy as np
import pandas as pd

from backtest import START, prices, settings, stocks, table

BUY, SELL = np.log(1 - .001425), np.log(1 - .004425)        # fee, and for a sale also the tax of 0.3 %


def too_much(p):
    """Rows whose close is higher than the exchange allows: 10 % a day, 7 % before June 2015. No limit in the first week."""
    limit = np.where(p.index >= '2015-06-01', 1.11, 1.08)
    return [i for i in np.flatnonzero((p.close / p.close.shift()).to_numpy() > limit) if i > 5]


def joined(p):
    """Mistake 3: a capital reduction. The company turns ten shares into one and the price jumps. Count that day's open as unchanged."""
    p = p.copy()
    for i in too_much(p):
        p.iloc[i:] *= p.close.iloc[i - 1] / p.open.iloc[i]
    return p


def table_of(codes, repaired):
    """For every stock: the growth from open to open, and which setting holds the stock after which close."""
    out = []
    for code in codes:
        p = joined(prices(code)) if repaired else prices(code)
        names, held = [], []
        for name, buy, sell in settings(p):
            h = pd.Series(np.nan, p.index)
            h[buy], h[sell] = 1, 0
            names.append(name)
            held.append(h[p.index >= START])
        p = p[p.index >= START]
        growth = np.log(np.append(p.open.to_numpy()[1:], p.close.iloc[-1]) / p.open.to_numpy())
        out.append(dict(names=names, growth=growth, year=p.index.str[:4].to_numpy(), held=np.array([h.ffill().fillna(0) for h in held]),
                        nothing=growth.sum() + BUY + SELL))
    return out


def money(s, held, peek, costs):
    """The logarithm of the money, day by day. Mistake 1: peek = buy at this morning's open what this evening's close says."""
    if not peek:
        held = np.concatenate([np.zeros_like(held[..., :1]), held[..., :-1]], axis=-1)
    change = np.diff(held, axis=-1, prepend=0)
    day = s['growth'] * held
    if costs:                                               # mistake 2
        day = day + (change > 0) * BUY + (change < 0) * SELL
        day[..., -1] += held[..., -1] * SELL
    return day


def best_afterwards(data, peek=False, costs=True):
    """Mistake 5: try all settings, report the best."""
    end = np.mean([money(s, s['held'], peek, costs).sum(axis=1) for s in data], axis=0)
    return np.exp(end.max()), data[0]['names'][int(end.argmax())]


def best_so_far(data):
    """Every January the setting that was best until December. The first year has no record, so it stays out."""
    each = [money(s, s['held'], False, True) for s in data]
    years = sorted(set(np.concatenate([s['year'] for s in data])))
    pick = {y: int(np.mean([m[:, s['year'] < y].sum(axis=1) for m, s in zip(each, data)], axis=0).argmax()) for y in years[1:]}
    end = []
    for s in data:
        held = np.zeros(len(s['growth']))
        for y, i in pick.items():
            held[s['year'] == y] = s['held'][i][s['year'] == y]
        end.append(money(s, held, False, True).sum())
    return np.exp(np.mean(end)), f"{len(set(pick.values()))} different settings"


def main(day):
    today, then = stocks(), list(table(day).code[:50])      # mistake 4: today's ranking
    raw, good, old = table_of(today, False), table_of(today, True), table_of(then, True)
    steps = [('all five mistakes', best_afterwards(raw, peek=True, costs=False)), ('1 no peeking', best_afterwards(raw, costs=False)), ('2 fee and tax', best_afterwards(raw)),
             ('3 capital reductions', best_afterwards(good)), (f'4 the 50 largest of {day}', best_afterwards(old)), ('5 best so far, not best afterwards', best_so_far(old))]
    for text, (value, name) in steps:
        print(f'{text:38}{value:18,.2f}   {name}')
    for text, data in (("today's list, doing nothing", good), ('the last list, doing nothing', old)):
        print(f"{text:38}{np.exp(np.mean([s['nothing'] for s in data])):18,.2f}")


def days():
    for code in stocks():
        p = prices(code)
        for i in too_much(p):
            print(f'{code}  {p.index[i - 1]}  {p.close.iloc[i - 1]:10.2f}   {p.index[i]}  {p.close.iloc[i]:10.2f}   {p.close.iloc[i] / p.close.iloc[i - 1] - 1:+.1%}')


if __name__ == '__main__':
    days() if sys.argv[1:] == ['days'] else main(sys.argv[1] if sys.argv[1:] else '20040211')
