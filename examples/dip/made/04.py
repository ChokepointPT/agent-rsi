"""Wait for a discount, gradually relaxing the target as deposits accumulate."""

from math import log


WINDOW = 700
LOG_DISCOUNT = 0.09
RELAXATION = 0.0001


def buy(history, cash):
    if not history:
        return False

    recent = history[-WINDOW:]
    mean_log = sum(log(close) for _, _, close in recent) / len(recent)
    _, _, yesterday = recent[-1]
    required = LOG_DISCOUNT - RELAXATION * cash * cash
    return mean_log - log(yesterday) >= required
