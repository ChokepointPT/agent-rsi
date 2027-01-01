"""All signals use completed sessions. Thresholds were tuned on the supplied series."""

from math import log, sqrt


YEAR = 252
QUARTER = YEAR // 4
WINDOW = 3 * YEAR
CRASH = 0.55


def waiting_for_crash(closes):
    """A fast rise to a record high starts or renews a four-year wait."""
    start = max(0, len(closes) - 4 * YEAR)
    peak = max(closes[:start], default=0.0)
    waiting = False
    for i in range(start, len(closes)):
        price = closes[i]
        if price > peak:
            peak = price
            if price >= 1.20 * closes[max(0, i - QUARTER)]:
                waiting = True
        elif price <= (1 - CRASH) * peak:
            waiting = False
    return waiting


def buy(history, cash):
    if cash <= 0 or len(history) <= QUARTER:
        return 0.0

    closes = [row[2] for row in history]
    if waiting_for_crash(closes):
        return 0.0

    # Outside the crash wait, limit the cash reserve to two years of deposits.
    recent = closes[-WINDOW:]
    high = max(recent)
    if cash >= 24 or high <= 1.44 * min(recent):
        return 1.0

    # In a wide trading range, require a deeper dip when volatility is high.
    squared = sum(log(b / a) ** 2 for a, b in zip(recent, recent[1:]))
    volatility = sqrt(YEAR * squared / (len(recent) - 1))
    target = min(0.26, max(0.20, volatility))
    if recent[-1] > (1 - target) * high:
        return 0.0
    if volatility > 0.26 and recent[-1] > 0.97 * max(recent[-10:]):
        return 0.0
    return 1.0
