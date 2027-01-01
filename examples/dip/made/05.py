"""Buy in stages as the close falls below its trailing geometric mean."""

from math import floor, log
from statistics import fmean

WINDOW = 500
FULL_DISCOUNT = 0.14
STEP = 0.006


def buy(history, cash):
    if not history or cash <= 0:
        return 0.0

    recent = history[-WINDOW:]
    _, _, yesterday = recent[-1]
    discount = fmean(log(close) for _, _, close in recent) - log(yesterday)

    # Keep one monthly deposit for each full step still short of the target.
    reserve = max(0, floor((FULL_DISCOUNT - discount) / STEP))
    return max(0.0, cash - reserve) / cash
