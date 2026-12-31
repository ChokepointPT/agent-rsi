"""Buy the golden cross, sell the death cross. What is left, next to doing nothing?

    python3 cross.py                     TSMC (2330), 5 and 20 days
    python3 cross.py 0050 50 200         any Taiwan stock or fund, any two averages
    python3 cross.py AAPL 10 20          US tickers work too
    python3 cross.py all                 11 names, all 15 pairs of the six usual averages

Python 3, nothing to install. The rule: when the short average closes above the long one, buy at the
next day's open. When it closes below, sell at the next day's open. All in or all out, cash earns nothing.
When both averages are exactly the same, nothing has crossed yet and nothing is done.
Prices are kept in the folder `prices`. Delete it to download again.
"""
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from functools import lru_cache
from pathlib import Path

START, END = '2004-01-01', '2026-12-31'
NAMES = ['2330', '0050', '2317', '2454', '2412', '2882', 'SPY', 'QQQ', 'AAPL', 'NVDA', 'TSLA']
USUAL = [5, 10, 20, 60, 120, 240]                # a week, two weeks, a month, a quarter, half a year, a year
PAIRS = [(a, b) for a in USUAL for b in USUAL if a < b]
WARMUP = 240                                    # days of prices needed before the first decision
REDUCED = {'2412': {'2008-01-09': .0909091, '2009-03-20': .1646705, '2010-02-08': .0909091}, '2303': {'2007-10-09': .3}}
# ^ Chunghwa Telecom and UMC paid back this share of their capital. The exchange's list starts in 2011, these are from the companies.


def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        return json.load(urllib.request.urlopen(request, timeout=90))
    except urllib.error.HTTPError as e:
        if e.code == 402:                       # FinMind without a login: a limited number of calls per hour
            sys.exit('The free hourly limit of the price source is used up. Try again in an hour.')
        raise


def finmind(dataset, code):
    query = dict(dataset=dataset, data_id=code, start_date='2002-06-01', end_date=END)
    return fetch('https://api.finmindtrade.com/api/v4/data?' + urllib.parse.urlencode(query))['data']


@lru_cache
def reductions():
    """A company can pay back part of its capital: fewer shares, a higher price, nothing gained. The exchange lists the
    last price before and the reference price after. Without this Hon Hai (2317) gains 21 % in 2018 that nobody ever got."""
    url = f'https://www.twse.com.tw/rwd/zh/reducation/TWTAUU?startDate=20110101&endDate={END.replace("-", "")}&response=json'
    found = {}
    for r in fetch(url)['data']:
        year, month, day = r[0].split('/')      # Taiwan counts years from 1911
        before, after = (float(x.replace(',', '')) for x in r[3:5])
        found[r[1].strip(), f'{int(year) + 1911}-{month}-{day}'] = before / after
    return found


def reference(last, share):
    """The price after paying back `share` of the capital. 10 dollars is the face value of a share."""
    return (last - 10 * share) / (1 - share)


def taiwan(code):
    """Prices as traded. On every ex day and split the exchange names a reference price: that puts the payout back."""
    factor = {day: f for (c, day), f in reductions().items() if c == code}
    for dataset in ('TaiwanStockDividendResult', 'TaiwanStockSplitPrice'):
        for r in finmind(dataset, code):
            factor[r['date']] = factor.get(r['date'], 1) * r['before_price'] / r['after_price']
    rows, k, last = [], 1.0, None
    for r in finmind('TaiwanStockPrice', code):
        if r['open'] and r['close']:
            if r['date'] in REDUCED.get(code, {}):
                k *= last / reference(last, REDUCED[code][r['date']])
            k, last = k * factor.get(r['date'], 1), r['close']
            rows.append((r['date'], r['open'] * k, r['close'] * k))
    return rows


def us(ticker, since=1022889600):
    """Yahoo's prices, payouts put back through its adjusted close. `since` in seconds, 1022889600 is 2002-06-01."""
    url = f'https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?period1={since}&period2=1830384000&interval=1d'
    d = fetch(url)['chart']['result'][0]
    quote, adjusted = d['indicators']['quote'][0], d['indicators']['adjclose'][0]['adjclose']
    rows = []
    for t, o, c, a in zip(d['timestamp'], quote['open'], quote['close'], adjusted):
        day = time.strftime('%Y-%m-%d', time.gmtime(t))
        if o and c and a and day <= END:
            rows.append((day, o * a / c, a))
    return rows


def costs(name):
    """(buying, selling). Taiwan: list price fee 0.1425 %, tax 0.3 % on stocks and 0.1 % on funds. US: 0.05 % each way."""
    if not name[0].isdigit():
        return .0005, .0005
    return .001425, .001425 + (.001 if name.startswith('00') else .003)


def average(close, n):
    out, total = [None] * len(close), 0.0
    for i, c in enumerate(close):
        total += c - (close[i - n] if i >= n else 0)
        if i >= n - 1:
            out[i] = total / n
    return out


def worst_fall(path):
    top = path[0]
    worst = 0
    for v in path:
        top = max(top, v)
        worst = min(worst, v / top - 1)
    return worst


def follow(rows, short, long, first, buy, sell):
    """Follow the rule from day `first` on. Returns the value of 1 day by day, the days of the trades, and the days held."""
    close = [r[2] for r in rows]
    a, b = average(close, short), average(close, long)
    value, inside = 1.0, False
    path, trades, held = [1.0], [], []
    for i in range(first + 1, len(rows)):
        gap = a[i - 1] / b[i - 1] - 1           # yesterday's close decides, so nothing is known too early
        want = inside if abs(gap) < 1e-9 else gap > 0
        opened = rows[i][1]
        if inside:
            value *= opened / close[i - 1]
        if want != inside:
            value *= 1 - (buy if want else sell)
            inside = want
            trades.append(i)
        if inside:
            value *= close[i] / opened
        path.append(value)
        held.append(want)
    return path, trades, held


def load(name):
    saved = Path(__file__).parent / 'prices' / f'{name}.json'
    if saved.exists():
        rows = json.loads(saved.read_text())
    else:
        rows = taiwan(name) if name[0].isdigit() else us(name)
        saved.parent.mkdir(exist_ok=True)
        saved.write_text(json.dumps(rows))
    for p, q in zip(rows, rows[1:]):            # one wrong day turns the whole result around
        limit = .3 if not name[0].isdigit() else .076 if q[0] < '2015-06-01' else .106     # Taiwan stops at 7 %, later 10 % a day
        if q[0] >= START and abs(q[2] / p[2] - 1) > limit:
            print(f'  look at {name} {q[0]}: {q[2] / p[2] - 1:+.0%} in one day')
    first = max(WARMUP, next(i for i, r in enumerate(rows) if r[0] >= START))
    return rows, first


def one(name, short, long):
    rows, first = load(name)
    close = [r[2] for r in rows]
    nothing = [c / close[first] for c in close[first:]]
    years = (len(nothing) - 1) / 246
    path, trades, held = follow(rows, short, long, first, *costs(name))
    free = follow(rows, short, long, first, 0, 0)[0]
    print(f'{name}, {rows[first][0]} to {rows[-1][0]}, averages of {short} and {long} days')
    print(f'  do nothing               {nothing[-1]:8.2f} times   worst fall {worst_fall(nothing):.0%}')
    print(f'  the rule, no costs       {free[-1]:8.2f} times')
    print(f'  the rule, fee and tax    {path[-1]:8.2f} times   worst fall {worst_fall(path):.0%}')
    print(f'  {len(trades)} trades, about {len(trades) / years:.0f} a year, in the market {sum(held) / len(held):.0%} of the days')
    day = [close[i] / close[i - 1] - 1 for i in range(first + 1, len(rows))]
    order = sorted(range(len(day)), key=lambda i: day[i])
    best, bad = order[-20:], set(order[:50])
    missed = [i for i in best if not held[i]]
    after = [i for i in missed if any(j in bad for j in range(i - 10, i))]
    print(f'  20 best days: {len(missed)} missed, {len(after)} of them within 10 trading days after one of the 50 worst')
    print(f'  20 worst days: {sum(not held[i] for i in order[:20])} avoided')


def everything():
    print('what 1 becomes after fee and tax, * = ahead of doing nothing')
    print(' ' * 24 + ''.join(f'{f"{a}/{b}":>9}' for a, b in PAIRS))
    wins, slow, shallower = [], 0, 0
    for name in NAMES:
        rows, first = load(name)
        nothing = [r[2] / rows[first][2] for r in rows[first:]]
        cells = ''
        for a, b in PAIRS:
            path = follow(rows, a, b, first, *costs(name))[0]
            ahead = path[-1] > nothing[-1]
            if ahead:
                wins.append((name, f'{a}/{b}'))
            if b >= 60:
                slow += 1
                shallower += worst_fall(path) > worst_fall(nothing)
            cells += f'{path[-1]:8.2f}' + ('*' if ahead else ' ')
        print(f'{name:5} do nothing {nothing[-1]:7.2f} {cells}')
    print(f'{len(wins)} of {len(NAMES) * len(PAIRS)} ahead of doing nothing: ' + ', '.join(f'{n} {p}' for n, p in wins))
    print(f'pairs with a long average of 60 days or more: smaller worst fall in {shallower} of {slow}')


if __name__ == '__main__':
    args = sys.argv[1:]
    if args[:1] == ['all']:
        everything()
    else:
        one((args[0] if args else '2330').upper(), int(args[1]) if len(args) > 1 else 5, int(args[2]) if len(args) > 2 else 20)
