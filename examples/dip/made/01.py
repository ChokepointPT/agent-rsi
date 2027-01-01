"""Buy in stages when the last close is unusually far below its trend."""

from math import log, sqrt, sumprod
from statistics import linear_regression

WINDOW = 1500
DEPTH = 1.8
STEP = 0.03
DAILY_LIMIT = 4.0


def _dip(history):
    """Distance below the fitted log-price trend in residual standard deviations."""
    prices = [log(close) for _, _, close in history[-WINDOW:]]
    n = len(prices)
    if n <= 2:
        return 0.0

    days = range(n)
    slope, intercept = linear_regression(days, prices)
    gaps = [intercept + slope * day - price for day, price in enumerate(prices)]
    scale = sqrt(sumprod(gaps, gaps) / n)
    return gaps[-1] / scale if scale else 0.0


def buy(history, cash):
    if cash <= 0:
        return 0.0
    # A deeper dip lowers the cash reserve. Never sell to rebuild it.
    reserve = max(0.0, (DEPTH - _dip(history)) / STEP)
    spend = min(DAILY_LIMIT, max(0.0, cash - reserve))
    return spend / cash
