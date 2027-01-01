"""A fund that moves twice as much every day (Taiwan 00631L) against the plain index fund (0050).

    python3 double.py

Python 3, nothing to install. Prices are kept in the folder `prices`. Delete it to download again.
Four questions: what became of one payment, of saving every month, of half fund and half cash,
and what the same rule would have done in the crashes of 2000 and 2008, before the fund existed.
"""
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from math import log
from pathlib import Path

END = '2026-12-31'
DAYS = 245                                      # trading days in a year in Taiwan


def table(dataset, code, start):
    saved = Path(__file__).parent / 'prices' / f'{dataset}_{code}.json'
    if not saved.exists():
        query = urllib.parse.urlencode(dict(dataset=dataset, data_id=code, start_date=start, end_date=END))
        request = urllib.request.Request('https://api.finmindtrade.com/api/v4/data?' + query, headers={'User-Agent': 'python-script/1.0'})
        try:
            rows = json.load(urllib.request.urlopen(request, timeout=90))['data']
        except urllib.error.HTTPError as e:
            if e.code == 402:
                sys.exit('The free hourly limit of the price source is used up. Try again in an hour.')
            raise
        saved.parent.mkdir(exist_ok=True)
        saved.write_text(json.dumps(rows))
    return json.loads(saved.read_text())


def fund(code):
    """Closing prices with payouts and splits put back: from such a day on, everything is multiplied by before / after."""
    factor = {}
    for dataset in ('TaiwanStockDividendResult', 'TaiwanStockSplitPrice'):
        for r in table(dataset, code, '2014-01-01'):
            factor[r['date']] = factor.get(r['date'], 1) * r['before_price'] / r['after_price']
    out, k = {}, 1.0
    for r in table('TaiwanStockPrice', code, '2014-01-01'):
        k *= factor.get(r['date'], 1)
        if r['close']:
            out[r['date']] = r['close'] * k
    return out


def worst_fall(path, days):
    top, worst = 0, (0, 0, 0)
    for i, v in enumerate(path):
        if v > path[top]:
            top = i
        worst = min(worst, (v / path[top] - 1, top, i))
    return f'{worst[0]:.1%} from {days[worst[1]]} to {days[worst[2]]}'


def saving(path, days, start, stop=END):
    """The same amount on the first trading day of every month. Value at the end divided by what was paid in."""
    units = paid = 0
    for i in range(1, len(path)):
        if days[i] > stop:
            break
        if days[i] >= start and days[i][:7] != days[i - 1][:7]:
            units, paid = units + 1 / path[i], paid + 1
        value = units * path[i]
    return value / paid


def half_and_half(path, days, month, interest=.01):
    a = b = .5
    for i in range(1, len(path)):
        a *= path[i] / path[i - 1]
        b *= 1 + interest / DAYS
        if days[i][:7] != days[i - 1][:7] and int(days[i][5:7]) == month:
            a = b = (a + b) / 2
    return a + b


def twice(index, extra=0.0):
    """Twice the index's move of every day. `extra` is what the real fund earned on top, per year."""
    path = [1.0]
    for a, b in zip(index, index[1:]):
        path.append(path[-1] * (1 + 2 * (b / a - 1) + extra / DAYS))
    return path


def crash(name, path, days, start, low):
    i, j = days.index(start), days.index(low)
    level = [v / path[i] for v in path[i:]]
    back = next((days[i + n] for n in range(1, len(level)) if min(level[n:]) >= 1), 'not yet')
    print(f'  {name:22} {start} to {low}: {level[j - i]:.3f} left, back for good on {back}')


def main():
    double, plain = fund('00631L'), fund('0050')
    days = sorted(set(double) & set(plain))
    d, p = [double[x] / double[days[0]] for x in days], [plain[x] / plain[days[0]] for x in days]
    print(f'{days[0]} to {days[-1]}')
    print(f'  one payment            00631L {d[-1]:.1f} times, 0050 {p[-1]:.1f} times')
    print(f'  worst fall             00631L {worst_fall(d, days)}, 0050 {worst_fall(p, days)}')
    print(f'  saving every month     00631L {saving(d, days, days[0]):.1f} times what was paid in, 0050 {saving(p, days, days[0]):.1f} times')
    half = [half_and_half(d, days, m) for m in range(1, 13)]
    print(f'  half 00631L half cash, evened out once a year: {min(half):.1f} to {max(half):.1f} times, depending on the month. 0050 {p[-1]:.1f} times')

    rows = [(r['date'], r['close']) for r in table('TaiwanStockPrice', 'TAIEX', '1999-01-01') if r['close']]
    when, index = [r[0] for r in rows], [r[1] for r in rows]
    since = when.index(days[0])
    real = twice(index[since:])[-1]
    extra = log(d[-1] / real) / (len(when) - since - 1) * DAYS
    print(f'\nBefore the fund existed, estimated from the index. Since {days[0]} twice the daily move gives {real:.1f} times,')
    print(f'the real fund {d[-1]:.1f} times, that is {extra:.1%} a year more, mostly dividends. So there are two estimates:')
    strict, wide = twice(index), twice(index, extra)
    for start, low in (('2000-02-17', '2001-10-03'), ('2007-10-30', '2008-11-20')):
        crash('twice the move', strict, when, start, low)
        crash('plus that extra', wide, when, start, low)
    print('  saving every month from February 2000, value against what was paid in:')
    for stop in ('2008-11-20', END):
        print(f'    to {stop}: {saving(strict, when, "2000-02-15", stop):.2f} to {saving(wide, when, "2000-02-15", stop):.2f}, the index itself {saving(index, when, "2000-02-15", stop):.2f} (no dividends)')


if __name__ == '__main__':
    main()
