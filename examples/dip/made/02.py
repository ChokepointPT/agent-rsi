"""Buy more as the close falls below a growth-adjusted geometric mean."""

from math import log
from statistics import fmean


WINDOW = 800
DAILY_LOG_GROWTH = 0.00023
FULL_BUY_GAP = 0.17
GAP_PER_DOLLAR = 0.006


def buy(history, cash):
    if not history or cash <= 0:
        return 0.0

    # Project each historical close forward to yesterday in log prices.
    recent = history[-WINDOW:]
    trend = fmean(
        log(close) + age * DAILY_LOG_GROWTH
        for age, (_, _, close) in enumerate(reversed(recent))
    )
    gap = trend - log(recent[-1][-1])

    # Spend only the cash above the target reserve. Never sell to refill it.
    reserve = max(0.0, (FULL_BUY_GAP - gap) / GAP_PER_DOLLAR)
    return max(0.0, cash - reserve) / cash
