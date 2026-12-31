"""Does an indicator know more than a coin?

    python3 coin.py                 TSMC (2330) with KD, RSI, MACD and Bollinger bands
    python3 coin.py 2317            another stock from Taiwan
    python3 coin.py all             50 stocks, 150 calls to the price source, so it takes a while the first time
    python3 coin.py next            the 50 stocks behind them, ranks 51 to 100 on the same day

Python 3, nothing to install. Uses ../stops/stops.py for the prices, keep the folders next to each other.

The signal is read at the close and traded at the next open with all the money, fee and tax included, from 2004-02-12 on.
Question 1: how often is the stock higher 20 trading days after a buy signal, and how often after any day at all?
Question 2: take the calendar of days in and out of the market and move it by a number of days. The trades are as many
and the days in the market are as many, only the dates are others. That is the coin. How many of these coins end with
less money than the indicator?
"""
import random
import sys
from math import exp, log
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'stops'))
from stops import FIFTY, START, prices                                              # noqa: E402

BUY, SELL = log(1 - .001425), log(1 - .004425)
AFTER, EDGE, COINS = 20, 60, 1000
NEXT_FIFTY = """
1314 2885 1710 2520 1905 2301 2618 2023 2325 2352 2418 1606 2446 2807 2337 2382 2808
2327 6505 2379 9945 2827 1216 1504 1604 2607 2889 2603 2345 2381 2407 1301 2006 2501
1402 1201 2449 2856 2820 2610 2371 2349 1712 2391 2609 2107 2312 1605 2606 2103
""".split()


def average(values, weight):
    """Exponential average, starts at the first value."""
    out = [values[0]]
    for v in values[1:]:
        out.append(out[-1] + weight * (v - out[-1]))
    return out


def crosses(a, b):
    """1 = a goes above b on this day, -1 = below, 0 = nothing. Touching is not crossing."""
    return [0] + [1 if a[i] > b[i] and a[i - 1] <= b[i - 1] else -1 if a[i] < b[i] and a[i - 1] >= b[i - 1] else 0 for i in range(1, len(a))]


def kd(rows, days=9):
    """Buy: K crosses above D and D is below 20. Sell: K crosses below D and D is above 80."""
    k, d = [50.0], [50.0]
    for i in range(1, len(rows)):
        if i < days - 1:
            k.append(50.0), d.append(50.0)
            continue
        window = rows[i - days + 1:i + 1]
        high, low = max(r[2] for r in window), min(r[3] for r in window)
        raw = (rows[i][4] - low) / (high - low) * 100 if high > low else 50
        k.append(k[-1] * 2 / 3 + raw / 3)
        d.append(d[-1] * 2 / 3 + k[-1] / 3)
    return [1 if c == 1 and x < 20 else -1 if c == -1 and x > 80 else 0 for c, x in zip(crosses(k, d), d)]


def rsi(rows, days=14):
    """Buy: comes back above 30. Sell: falls back below 70."""
    close = [r[4] for r in rows]
    change = [0] + [b - a for a, b in zip(close, close[1:])]
    up = sum(max(c, 0) for c in change[1:days + 1]) / days
    down = sum(max(-c, 0) for c in change[1:days + 1]) / days
    value = [50.0] * days + [100 * up / (up + down) if up + down else 50]
    for c in change[days + 1:]:
        up, down = (up * (days - 1) + max(c, 0)) / days, (down * (days - 1) + max(-c, 0)) / days
        value.append(100 * up / (up + down) if up + down else 50)
    low, high = crosses(value, [30] * len(value)), crosses(value, [70] * len(value))
    return [1 if a == 1 else -1 if b == -1 else 0 for a, b in zip(low, high)]


def macd(rows, fast=12, slow=26, signal=9):
    """Buy: the difference of two averages crosses above its own average. Sell: below."""
    close = [r[4] for r in rows]
    line = [a - b for a, b in zip(average(close, 2 / (fast + 1)), average(close, 2 / (slow + 1)))]
    return crosses(line, average(line, 2 / (signal + 1)))


def bollinger(rows, days=20, width=2):
    """Buy: the close comes back above the lower band. Sell: it falls back below the upper band."""
    close, low, high = [r[4] for r in rows], [], []
    for i in range(len(rows)):
        window = close[max(0, i - days + 1):i + 1]
        mean = sum(window) / len(window)
        spread = (sum((v - mean) ** 2 for v in window) / len(window)) ** .5 if len(window) == days else float('nan')
        low.append(mean - width * spread), high.append(mean + width * spread)
    return [1 if a == 1 else -1 if b == -1 else 0 for a, b in zip(crosses(close, low), crosses(close, high))]


INDICATORS = {'KD': kd, 'RSI': rsi, 'MACD': macd, 'Bollinger': bollinger}           # your own rule goes here


def exam(rows, rule):
    """Everything about one stock and one rule. The money is kept as a logarithm, so trades can be added."""
    signs = rule(rows)
    first = next(i for i, r in enumerate(rows) if r[0] >= START)
    opens = [r[1] for r in rows[first:]] + [rows[-1][4]]
    signs, n = signs[first:], len(rows) - first
    held, bought = [], None                                                         # (day in, day out)
    for i in range(1, n):
        if signs[i - 1] == 1 and bought is None:
            bought = i
        elif signs[i - 1] == -1 and bought is not None:
            held.append((bought, i))
            bought = None
    if bought is not None:
        held.append((bought, n))
    total = [0.0]
    for i in range(2 * n):                                                          # twice around, so a moved calendar can start again at the front
        total.append(total[-1] + log(opens[i % n + 1] / opens[i % n]))
    costs = len(held) * (BUY + SELL)

    def money(shift):
        return sum(total[b + shift] - total[a + shift] for a, b in held) + costs

    later = [opens[i + 1 + AFTER] > opens[i + 1] for i in range(n - 1 - AFTER)]
    after_signal = [x for x, sign in zip(later, signs) if sign == 1]
    return {'days': n, 'money': money, 'trades': len(held), 'after signal': (sum(after_signal), len(after_signal)), 'any day': (sum(later), len(later)),
            'nothing': log(rows[-1][4] / opens[0]) + BUY + SELL}


def report(name, results, dice):
    """One line. With several stocks each coin moves all calendars by the same number of days."""
    def together(shift):
        return sum(r['money'](shift % r['days'] if EDGE <= shift % r['days'] <= r['days'] - EDGE else EDGE) for r in results) / len(results)

    longest = max(r['days'] for r in results)
    own = sum(r['money'](0) for r in results) / len(results)
    coins = [together(dice.randrange(EDGE, longest - EDGE)) for _ in range(COINS)]
    beaten = sum(c < own for c in coins) / COINS
    nothing = sum(r['nothing'] for r in results) / len(results)
    better = sum(r['money'](0) > r['nothing'] for r in results)
    hits, signals = (sum(r['after signal'][i] for r in results) for i in (0, 1))
    any_hits, any_days = (sum(r['any day'][i] for r in results) for i in (0, 1))
    trades = sum(r['trades'] for r in results) / len(results)
    print(f'{name:10}{hits / signals:12.1%}{any_hits / any_days:10.1%}{trades:9.0f}{exp(own):10.2f}{exp(sum(coins) / COINS):10.2f}{beaten:10.0%}{exp(nothing):13.2f}{better:10}')


def main(args):
    codes = {'all': FIFTY, 'next': NEXT_FIFTY}.get(args[0] if args else '', args[:1] or ['2330'])
    rows = {code: prices(code) for code in codes}
    print(f'{len(codes)} stock(s), 1 from {START} becomes ...\n')
    print(f"{'':10}{'up 20 days after':>22}{'':9}{'indi-':>10}{'typical':>10}{'coins':>10}{'doing':>13}{'better':>10}")
    print(f"{'':10}{'signal':>12}{'any day':>10}{'trades':>9}{'cator':>10}{'coin':>10}{'beaten':>10}{'nothing':>13}{'than that':>10}")
    for name, rule in INDICATORS.items():
        report(name, [exam(rows[code], rule) for code in codes], random.Random(2004))


if __name__ == '__main__':
    main(sys.argv[1:])
