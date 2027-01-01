"""year.py   enter every share draw of a year, or only the ones the rule allows: what is left at the end of the year?

    python3 year.py               every year in draws.csv
    python3 year.py 2026 --gap 10 one year, another rule (the market price at least 10 % above the draw's price)
    python3 year.py 2026 --purse 100000   only as many draws as this purse can pay for at the same time

One person enters each draw once, as the rules of the exchange say. 20 NT$ for every application, 50 more for a winner. The winner sells at the
open of the day the shares arrive: fee 0.1425 % (at least 20 NT$), sales tax 0.3 %. The chance to win is the official one.
The people are simulated (200,000 of them, seed 1), the mean is exact. Plain Python, a few seconds a year. Nothing here is advice."""
import csv, random, sys
from datetime import date, timedelta
from pathlib import Path


def load():
    for r in csv.DictReader(open(Path(__file__).with_name('draws.csv'), encoding='utf-8')):
        if r['called_off'] or not r['open_on_delivery'] or not float(r['chance_pct'] or 0):
            continue
        n, price, sell = int(r['shares']), float(r['price']), float(r['open_on_delivery'])
        v = n * sell
        r.update(p=float(r['chance_pct']) / 100, net=v - max(20, v * .001425) - v * .003 - n * price - 50, cost=n * price,
                 gap=float(r['market_on_last_day']) / price - 1 if r['market_on_last_day'] else None)
        r['ev'] = r['p'] * r['net'] - 20
        yield r


def people(D, n=200000, seed=1):
    rnd, left = random.Random(seed), [-20.0 * len(D)] * n
    for d in D:                                                 # jump from winner to winner instead of asking everybody
        p, net, i = d['p'], d['net'], 0
        if p >= 1:
            left = [x + net for x in left]
            continue
        want = sum(rnd.random() < p for _ in range(n)) if n * p > 2000 else None
        for i in (rnd.sample(range(n), want) if want is not None else [k for k in range(n) if rnd.random() < p]):
            left[i] += net
    return sorted(left)


def purse(D, have):                                             # the money is away from the working day after the last day until the one after the draw
    work = lambda d: d + timedelta(days=1 + (d.weekday() == 4) * 2 + (d.weekday() == 5))
    day, away, took = lambda s: date(*map(int, s.split('-'))), [], []
    for last in sorted({d['last_day'] for d in D}):
        t = work(day(last))
        away = [a for a in away if a[0] > t]
        for d in sorted((d for d in D if d['last_day'] == last), key=lambda d: -(d['gap'] or 0)):
            if sum(a[1] for a in away) + d['cost'] + 70 <= have:
                away.append((work(day(d['draw_day'])), d['cost'] + 70))
                took.append(d)
    return took


def line(name, D):
    if not D:
        return f'  {name}: 沒有'
    L = people(D)
    lose = sum(x < 0 for x in L) / len(L)
    return (f"  {name}: {len(D)} 次，平均每人 {sum(d['ev'] for d in D):,.0f}，正中間的人 {L[len(L) // 2]:,.0f}，{100 * lose:.0f}% 的人賠錢，"
            f"抽到反而賠 {sum(d['net'] < 0 for d in D)} 次，期望抽到 {sum(d['p'] for d in D):.1f} 張")


if __name__ == '__main__':
    A = sys.argv[1:]
    opt = lambda k, v: float(A[A.index(k) + 1]) if k in A else v
    gap, have = opt('--gap', 5) / 100, opt('--purse', 0)
    D = list(load())
    for y in [a for a in A if len(a) == 4 and a.isdigit()] or sorted({d['draw_day'][:4] for d in D}):
        Y = [d for d in D if d['draw_day'][:4] == y]
        R = [d for d in Y if d['gap'] is not None and d['gap'] >= gap]
        print(y)
        print(line('全抽', Y))
        print(line(f'市場價比承銷價高 {100 * gap:g}% 才抽', purse(R, have) if have else R))
