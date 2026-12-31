"""Keep Taiwan stocks over the Lunar New Year, or sell before? The first day after every holiday since 1999.

    python3 newyear.py

Python 3, nothing to install. Prices are kept in the folder `prices`. Delete it to download again.
It uses ../cross/cross.py for the prices of single stocks, so keep both folders next to each other.
"""
import json
import statistics
import sys
import urllib.parse
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'cross'))
import cross                                                        # noqa: E402

FIRST, LAST = '1999-01-01', '2026-12-31'


def saved(name, load):
    file = HERE / 'prices' / f'{name}.json'
    if not file.exists():
        file.parent.mkdir(exist_ok=True)
        file.write_text(json.dumps(load()))
    return json.loads(file.read_text())


def index():
    """The exchange's own index, closes only, no dividends."""
    query = dict(dataset='TaiwanStockPrice', data_id='TAIEX', start_date=FIRST, end_date=LAST)
    rows = cross.fetch('https://api.finmindtrade.com/api/v4/data?' + urllib.parse.urlencode(query))['data']
    return [(r['date'], r['close']) for r in rows if r['close']]


def holidays(days):
    """The New Year is the longest pause between January 10 and March 5: [(last day before, first day after)]."""
    pauses = {}
    for a, b in zip(days, days[1:]):
        if '01-10' <= a[5:] and b[5:] <= '03-05' and a[:4] == b[:4]:
            length = (date.fromisoformat(b) - date.fromisoformat(a)).days
            if length > pauses.get(a[:4], (0,))[0]:
                pauses[a[:4]] = (length, a, b)
    return [(a, b) for _, a, b in pauses.values()]


def percent(values):
    return f'{statistics.mean(values):+.2%}, up {sum(v > 0 for v in values)} of {len(values)}'


def main():
    taiex = saved('TAIEX', index)
    close = dict(taiex)
    pauses = holidays([d for d, _ in taiex])
    first_day = {b: close[b] / close[a] - 1 for a, b in pauses}
    every_day = [q[1] / p[1] - 1 for p, q in zip(taiex, taiex[1:])]
    print(f'{len(pauses)} holidays, {pauses[0][0][:4]} to {pauses[-1][0][:4]}')
    print('first day after the holiday:', percent(list(first_day.values())))
    print('any day:                    ', percent(every_day))
    print('the three worst:            ', ', '.join(f'{d} {v:+.2%}' for d, v in sorted(first_day.items(), key=lambda x: x[1])[:3]))

    # New York closes after Taipei. What Taiwan has not seen yet starts with the US close of the evening before the last day.
    spy = saved('SPY', lambda: [(d, c) for d, _, c in cross.us('SPY', since=912470400)])

    def before(day):
        return max(x for x in spy if x[0] < day)[1]
    us = {b: before(b) / before(a) - 1 for a, b in pauses}
    up = [b for _, b in pauses if us[b] > 0]
    down = [b for _, b in pauses if us[b] <= 0]
    print(f'\nUS stocks up during the holiday, {len(up)} times. Taiwan then: ', percent([first_day[b] for b in up]))
    print(f'US stocks down during the holiday, {len(down)} times. Taiwan then:', percent([first_day[b] for b in down]))

    print('\nIs it too late at the open? All holidays with US stocks up since 0050 exists:')
    for name in ('0050', '2330'):
        rows = {r[0]: r for r in saved(name, lambda: cross.taiwan(name))}
        pairs = [(a, b) for a, b in pauses if b in up and a in rows and b >= '2004']
        print(f'  {name}  last close to open {percent([rows[b][1] / rows[a][2] - 1 for a, b in pairs])}'
              f'   open to close {percent([rows[b][2] / rows[b][1] - 1 for a, b in pairs])}')

    cost = .001425 * 2 + .003
    keep = dodge = 1.0
    for p, q in zip(taiex, taiex[1:]):
        keep *= q[1] / p[1]
        dodge *= (1 - cost) if q[0] in first_day else q[1] / p[1]
    print(f'\nheld all the time {keep:.2f} times. Sold before every holiday and back at the first close, {cost:.3%} each time: {dodge:.2f} times')


if __name__ == '__main__':
    main()
