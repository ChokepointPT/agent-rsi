from math import log
from statistics import fmean


WINDOW = 700
LOG_DISCOUNT = 0.09
RELAX_PER_UNIT = 0.003
DAILY_LIMIT = 3.0


def buy(history, cash):
    """Wait for a discount, requiring less of one as cash builds up."""
    if not history or cash <= 0:
        return 0.0

    recent = history[-WINDOW:]
    mean_log = fmean(log(close) for _, _, close in recent)
    discount = mean_log - log(recent[-1][-1])
    if discount < LOG_DISCOUNT - RELAX_PER_UNIT * cash:
        return 0.0
    return min(cash, DAILY_LIMIT) / cash
