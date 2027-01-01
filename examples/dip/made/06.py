"""Buy at the open when available cash exceeds the desired reserve."""

from math import log
from statistics import fmean


WINDOW = 550
FULL_DISCOUNT = 0.12
DISCOUNT_STEP = 0.006


def buy(history, cash):
    if not history or not cash:
        return 0.0

    # A positive gap means yesterday closed below the geometric mean.
    _, _, yesterday = next(reversed(history))
    mean_log = fmean(log(close) for _, _, close in history[-WINDOW:])
    gap = mean_log - log(yesterday)

    # Each additional step of discount releases one monthly deposit.
    reserve = max(0.0, (FULL_DISCOUNT - gap) / DISCOUNT_STEP)
    return max(0.0, cash - reserve) / cash
