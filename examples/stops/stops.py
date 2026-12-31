"""Where do you put the stop, where the target? 8 stops x 8 targets, one purchase every day.

    python3 stops.py                TSMC (2330)
    python3 stops.py 2317 8 20      Hon Hai with your own pair: stop 8 %, target 20 %. 0 = not set
    python3 stops.py all            50 stocks, 150 calls to the price source, so it takes a while the first time
    python3 stops.py ways           the same 50: no stop, a stop, a stop and straight into the next one, ten stocks
    python3 stops.py next           the 50 stocks behind them, ranks 51 to 100 on the same day. Also: next ways

Python 3, nothing to install. Uses ../cross/cross.py for the prices, keep both folders next to each other.

Buy at the open of every trading day since 2004-02-12 and hold for up to 250 trading days. The stop sells at the
stop price, or at the open if the stock opens below it. The target works the same way upwards. If both are touched on
one day the stop counts. After a sale the money waits until the 250 days are over. Buying costs 0.1425 %, selling
0.1425 % and 0.3 % tax.
"""
import json
import random
import sys
import time
import urllib.error
import urllib.parse
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / 'cross'))
import cross                                                                        # noqa: E402

STOPS = [3, 5, 8, 10, 15, 20, 30, None]         # percent, None = not set. Written down before the first run
TARGETS = [3, 5, 10, 20, 30, 50, 100, None]
HOLD, START = 250, '2004-02-12'
KEEP = (1 - .004425) / (1 + .001425)            # what is left of 1 after fee and tax
# The 50 stocks with the largest trading value on 2004-02-11, the first day in the exchange's public daily table.
# Nobody could know then who would win. Companies that disappeared later are in the list.
FIFTY = """
2409 2882 3009 2886 2888 2887 2201 2892 2801 2823 2883 2303 2204 2002 1722 2475 2834
1313 2324 2311 2608 1310 2330 3012 2454 2880 2881 1304 3049 2891 2833 2317 2515 1440
2105 2822 2357 9904 9907 2890 2884 2845 2854 1718 2315 1101 1303 2014 3006 2323
""".split()
# ranks 51 to 100 on the same day, to see whether the answer hangs on the list
NEXT_FIFTY = """
1314 2885 1710 2520 1905 2301 2618 2023 2325 2352 2418 1606 2446 2807 2337 2382 2808
2327 6505 2379 9945 2827 1216 1504 1604 2607 2889 2603 2345 2381 2407 1301 2006 2501
1402 1201 2449 2856 2820 2610 2371 2349 1712 2391 2609 2107 2312 1605 2606 2103
""".split()


def prices(code):
    """[day, open, high, low, close] with payouts, splits and capital reductions put back."""
    saved = HERE / 'prices' / f'{code}.json'
    if saved.exists():
        return json.loads(saved.read_text())
    raw = patient('TaiwanStockPrice', code)
    factor = {day: f for (c, day), f in cross.reductions().items() if c == code}
    for dataset in ('TaiwanStockDividendResult', 'TaiwanStockSplitPrice'):
        for r in patient(dataset, code):
            if r['before_price'] and r['after_price']:
                factor[r['date']] = factor.get(r['date'], 1) * r['before_price'] / r['after_price']
    rows, k, last, before = [], 1.0, None, None
    for r in raw:
        if not (r['open'] and r['close']):
            continue
        k *= factor.get(r['date'], 1)
        if r['date'] in cross.REDUCED.get(code, {}):
            k *= before['close'] / cross.reference(before['close'], cross.REDUCED[code][r['date']])
        limit = 1.076 if r['date'] < '2015-06-01' else 1.106                        # the exchange stops at 7 %, later 10 %
        if last and r['close'] * k / last > limit and pause(before, r) > 7:         # an old capital reduction: count the first open as unchanged
            print(f"  {code} {r['date']}: {r['close'] * k / last - 1:+.0%} after a pause of {pause(before, r)} days, taken out")
            k *= last / (r['open'] * k)
        last, before = r['close'] * k, r
        high, low = max(r['max'], r['open'], r['close']), min(r['min'] or r['close'], r['open'], r['close'])
        rows.append([r['date'], r['open'] * k, high * k, low * k, last])
    saved.parent.mkdir(exist_ok=True)
    saved.write_text(json.dumps(rows))
    return rows


def pause(a, b):
    return (date.fromisoformat(b['date']) - date.fromisoformat(a['date'])).days


def patient(dataset, code):
    """FinMind allows a limited number of calls per hour without a login. Wait and go on."""
    query = urllib.parse.urlencode(dict(dataset=dataset, data_id=code, start_date='2003-01-01', end_date=cross.END))
    while True:
        try:
            data = json.load(cross.urllib.request.urlopen('https://api.finmindtrade.com/api/v4/data?' + query, timeout=90))['data']
            time.sleep(1)
            return sorted(data, key=lambda r: r['date'])
        except urllib.error.HTTPError as e:
            if e.code != 402:
                raise
            print('  the hourly limit is used up, waiting ten minutes', flush=True)
            time.sleep(600)


def purchases(rows, stops, targets):
    """For every purchase: the result of each (stop, target), as what 1 becomes."""
    n = len(rows)
    gone = rows[-1][0] < cross.END[:8] + '01'                                       # the company is no longer listed
    down, up = sorted(s for s in stops if s), sorted(t for t in targets if t)
    for i, (day, buy, *_) in enumerate(rows):
        if day < START or i + 5 >= n or (i + HOLD > n and not gone):
            continue
        sold_low, sold_high = {}, {}                                                # level -> (day of the sale, price)
        waiting_low, waiting_high = list(down), list(up)
        end = min(i + HOLD, n)
        for j in range(i, end):
            _, opened, high, low, _ = rows[j]
            if j == i:
                opened = buy
            while waiting_low and low <= buy * (1 - waiting_low[0] / 100):
                s = waiting_low.pop(0)
                sold_low[s] = j, min(opened, buy * (1 - s / 100))
            while waiting_high and high >= buy * (1 + waiting_high[0] / 100):
                t = waiting_high.pop(0)
                sold_high[t] = j, max(opened, buy * (1 + t / 100))
            if not waiting_low and not waiting_high:
                break
        last = end - 1, rows[end - 1][4]
        yield {(s, t): min(sold_low.get(s, last), sold_high.get(t, last), key=lambda x: x[0])[1] / buy * KEEP
               if not (s in sold_low and t in sold_high and sold_low[s][0] == sold_high[t][0]) else sold_low[s][1] / buy * KEEP
               for s in stops for t in targets}


def after_the_stop(rows, stop):
    """(purchases, sold by the stop, of those with 250 days to look at, above the buying price again in that time)"""
    n, gone, count = len(rows), rows[-1][0] < cross.END[:8] + '01', [0, 0, 0, 0]
    for i, (day, buy, *_) in enumerate(rows):
        if day < START or i + 5 >= n or (i + HOLD > n and not gone):
            continue
        count[0] += 1
        j = next((j for j in range(i, min(i + HOLD, n)) if rows[j][3] <= buy * (1 - stop / 100)), None)
        if j is not None:
            count[1] += 1
            if j + HOLD < n or gone:
                count[2] += 1
                count[3] += any(row[2] >= buy for row in rows[j + 1:j + 1 + HOLD])
    return count


def summary(values):
    values = sorted(values)
    n = len(values)
    return sum(values) / n - 1, sum(v > 1 for v in values) / n, values[int(.05 * (n - 1))] - 1


def name(x):
    return 'none' if x is None else f'{x} %'


def table(title, cell, form):
    print(f'\n{title}\n  stop / target ' + ''.join(f'{name(t):>8}' for t in TARGETS))
    for s in STOPS:
        print(f'  {name(s):>13} ' + ''.join(f'{format(cell[s, t], form):>8}' for t in TARGETS))


def ways(fifty=FIFTY):
    """Four people. All buy at the open of the same day and look again 250 trading days later."""
    dice = random.Random(2004)
    tables = {code: {r[0]: r for r in prices(code)} for code in fifty}
    days = sorted({day for t in tables.values() for day in t})
    days = days[days.index(next(d for d in days if d >= START)):]
    closes = {}                                                                     # a company that is gone keeps its last price
    for code, t in tables.items():
        last, closes[code] = None, []
        for day in days:
            last = t[day][4] if day in t else last
            closes[code].append(last)

    def leave(code, i, end, stop):
        """Bought at the open of day i. Returns (day of the sale, price as a share of the buying price)."""
        t, buy = tables[code], tables[code][days[i]][1]
        for j in range(i, end if stop else i):
            row = t.get(days[j])
            if row and row[3] <= buy * (1 - stop / 100):
                return j, min(buy if j == i else row[1], buy * (1 - stop / 100)) / buy
        return end - 1, closes[code][end - 1] / buy

    result = {way: {} for way in ('no stop', 'stop 10 %, money waits', 'stop 10 %, next stock at once', 'ten stocks, no stop')}
    for i in range(len(days) - HOLD):
        end, open_today = i + HOLD, [c for c in fifty if days[i] in tables[c]]
        alone = [leave(c, i, end, None)[1] * KEEP for c in open_today]
        result['no stop'][days[i]] = alone
        result['stop 10 %, money waits'][days[i]] = [leave(c, i, end, 10)[1] * KEEP for c in open_today]
        result['ten stocks, no stop'][days[i]] = [sum(dice.sample(alone, 10)) / 10 for _ in range(20)]
        chains = []
        for _ in range(5):
            value, j = 1.0, i
            while j < end:
                sold, part = leave(dice.choice([c for c in fifty if days[j] in tables[c]]), j, end, 10)
                value, j = value * part * KEEP, sold + 1
            chains.append(value)
        result['stop 10 %, next stock at once'][days[i]] = chains
    print(f"{'':32}{'average':>9}{'one in twenty':>16}{'bought 10/2007 to 6/2008':>27}")
    for way, by_day in result.items():
        everything = [v for values in by_day.values() for v in values]
        before = [v for day, values in by_day.items() if '2007-10-01' <= day <= '2008-06-30' for v in values]
        mean, _, bad = summary(everything)
        print(f'{way:32}{mean:+9.1%}{bad:+16.1%}{sum(before) / len(before) - 1:+27.1%}')


def main(args):
    if args[-1:] == ['ways']:
        return ways(NEXT_FIFTY if args[:1] == ['next'] else FIFTY)
    codes = {'all': FIFTY, 'next': NEXT_FIFTY}.get(args[0] if args else '', args[:1] or ['2330'])
    own = tuple(float(x) or None for x in args[1:3]) if len(args) > 2 else None
    stops, targets = (STOPS, TARGETS) if not own else ([own[0], None], [own[1], None])
    results = {(s, t): [] for s in stops for t in targets}
    for code in codes:
        for one in purchases(prices(code), stops, targets):
            for pair, value in one.items():
                results[pair].append(value)
    print(f'{len(codes)} stock(s), {len(results[None, None]):,} purchases, each held for up to {HOLD} trading days')
    cells = {pair: summary(values) for pair, values in results.items()}
    if own:
        for pair in (own, (None, None)):
            mean, wins, bad = cells[pair]
            print(f'stop {name(pair[0]):>6}, target {name(pair[1]):>6}: average {mean:+.1%}, ends with a gain in {wins:.1%}, one in twenty ends at {bad:+.1%} or worse')
        return
    table('average result', {p: c[0] for p, c in cells.items()}, '+.1%')
    table('how often it ends with a gain', {p: c[1] for p, c in cells.items()}, '.1%')
    table('one in twenty ends here or worse', {p: c[2] for p, c in cells.items()}, '+.1%')
    total, hit, seen, back = (sum(x) for x in zip(*(after_the_stop(prices(code), 10) for code in codes)))
    print(f'\na stop at 10 % is reached in {hit / total:.1%} of all purchases, {back / seen:.1%} of those are above the buying price again within {HOLD} days')
    best = sorted((v - 1 for v in results[None, None]), reverse=True)
    print(f'without stop and target the best tenth earns {sum(best[:len(best) // 10]) / sum(best):.0%} of what is left in the end')


if __name__ == '__main__':
    main(sys.argv[1:])
