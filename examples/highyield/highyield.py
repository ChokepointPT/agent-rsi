"""highyield.py   24 high dividend funds of Taiwan against 0050, every payout put back in, 2007 to 2026

    python3 highyield.py                          every fund from its own first day to 2026-12-31
    python3 highyield.py first 2023-12-31         the same, but looked at on another day
    python3 highyield.py 2025-12-31 2026-12-31    all bought on one day, looked at on another
    python3 highyield.py --all                    the tables of the film

Score: what the money in the fund became, when the same money in 0050 over the same days counts as 100.
daily.csv holds one line per trading day. Every fund starts at 1 on its first day, payouts and splits are put back in.
Plain Python, one second. The past, not advice."""
import csv, sys
from bisect import bisect_right
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent
YOUNG = 60          # a fund with fewer trading days than this is not counted as ahead or behind
NAMES = {r['code']: r['name'] for r in csv.DictReader(open(HERE/'funds.csv', encoding='utf-8'))}
_rows = list(csv.reader(open(HERE/'daily.csv', encoding='utf-8')))
DAYS = [r[0] for r in _rows[1:]]
VALUE = {code: [float(r[k]) if r[k] else None for r in _rows[1:]] for k, code in enumerate(_rows[0]) if k}
FIRST = {code: next(i for i, v in enumerate(line) if v) for code, line in VALUE.items()}
BASE = '0050'
FUNDS = [c for c in VALUE if c != BASE]


def at(day):
    """the last trading day up to this date"""
    return bisect_right(DAYS, day) - 1


def table(start, end):
    """(score, code, growth, growth of 0050) for every fund. start None: each from its own first day"""
    out = []
    for c in FUNDS:
        a = FIRST[c] if start is None else start
        if VALUE[c][a] is None or a >= end or (start is None and end - a < YOUNG):
            continue
        mine, base = VALUE[c][end] / VALUE[c][a], VALUE[BASE][end] / VALUE[BASE][a]
        out.append((100 * mine / base, c, mine, base))
    return sorted(out, reverse=True)


ahead = lambda q: sum(x[0] > 100 for x in q)


def stops():
    """looked at on the last day of each year, every fund from its own first day"""
    return [(y, len(q), ahead(q)) for y in range(2018, 2027) for q in [table(None, at(f'{y}-12-31'))]]


def years():
    """each calendar year alone: funds, ahead, 0050 in %, the fund in the middle in %"""
    out = []
    for y in range(2018, 2027):
        q = table(at(f'{y-1}-12-31'), at(f'{y}-12-31'))
        out.append((y, len(q), ahead(q), 100 * (q[0][3] - 1), 100 * (median(x[2] for x in q) - 1)))
    return out


def late():
    """bought at the end of each month of 2026, looked at on the last day of 2026"""
    return [(m, len(q), ahead(q)) for m in range(1, 12) for q in [table(at(f'2026-{m:02d}-31'), at('2026-12-31'))]]


def fall(code, a, b):
    """the deepest fall from a high between two days, in %"""
    top, worst = 0, 0
    for v in VALUE[code][a:b+1]:
        top = max(top, v); worst = min(worst, v / top - 1)
    return 100 * worst


def falls():
    """each year: deepest fall of 0050, of the fund in the middle, funds that fell less, funds"""
    out = []
    for y in range(2018, 2027):
        a, b = at(f'{y-1}-12-31'), at(f'{y}-12-31')
        q, base = [fall(c, a, b) for c in FUNDS if VALUE[c][a]], fall(BASE, a, b)
        out.append((y, base, median(q), sum(x > base for x in q), len(q)))
    return out


def show(start, end):
    q = table(start, end)
    print(f"{'每支从上市那天' if start is None else DAYS[start]} 到 {DAYS[end]}，{len(q)} 支里赢过 0050 的 {ahead(q)} 支")
    for s, c, mine, base in q:
        print(f"{s:6.1f} 分  {c:7s}{DAYS[FIRST[c]]}  10 万变成 {1e5*mine:>11,.0f}   0050 {1e5*base:>11,.0f}  {NAMES[c]}")


if __name__ == '__main__':
    arg = sys.argv[1:]
    if arg == ['--all']:
        show(None, len(DAYS) - 1)
        print('\n停在每年最后一天，从上市算起：年、几支、赢几支'); [print(*r) for r in stops()]
        print('\n每一年分开算：年、几支、赢几支、0050 %、正中间那支 %'); [print(y, n, w, f'{z:+.1f} {m:+.1f}') for y, n, w, z, m in years()]
        L = late(); print(f'\n2026 年每个月底买，抱到年底：{sum(r[1] for r in L)} 次里赢 {sum(r[2] for r in L)} 次'); [print(f'{m} 月底', n, w) for m, n, w in L]
        print('\n一年里最深跌多少：年、0050 %、正中间那支 %、跌得比 0050 少的、几支'); [print(y, f'{z:.1f} {m:.1f}', w, n) for y, z, m, w, n in falls()]
    else:
        start = None if not arg or arg[0] == 'first' else at(arg[0])
        show(start, at(arg[1]) if len(arg) > 1 else len(DAYS) - 1)
