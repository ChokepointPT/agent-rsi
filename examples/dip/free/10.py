"""只用截至昨天的收盘价判断是否在今天开盘时花掉全部现金。"""

from functools import lru_cache
from itertools import pairwise
from math import log, sqrt
from statistics import pstdev

RANGE = 500
AVERAGE = 400
YEAR = 250
RECOVERY = 390
COOLDOWN = 42
MOMENTUM = 195


@lru_cache(maxsize=512)
def _low_volatility(prices):
    returns = (log(b / a) for a, b in pairwise(prices))
    return pstdev(returns) * sqrt(YEAR) <= 0.25


def buy(history, cash):
    if len(history) < RANGE:
        return 0.0

    closes = [row[2] for row in history[-(RANGE + RECOVERY - 1):]]
    price = closes[-1]
    if price > min(closes[-RANGE:]) * (5 / 3):
        return 0.0

    # 等待深跌。普通回调还要求波动率较低，极端回撤则直接买入。
    total = sum(closes[-AVERAGE:])
    discounted = price <= 0.88 * total / AVERAGE
    recovering = price >= closes[-1 - MOMENTUM]

    # 逆向找最近一次信号，每一步的均线、峰值和波动率都截至当日。
    peak_bound = max(closes)
    for end in range(len(closes), RANGE - 1, -1):
        close = closes[end - 1]
        crash = (close <= 0.45 * peak_bound
                 and close <= 0.45 * max(closes[end - RANGE:end]))
        if crash or (close <= 0.88 * total / AVERAGE
                     and _low_volatility(tuple(closes[end - YEAR - 1:end]))):
            age = len(closes) - end
            # 信号当天买入。之后暂停约两个月，再逢低或随趋势加仓。
            return float(age == 0 or (age >= COOLDOWN and (discounted or recovering)))

        if not (discounted or recovering):
            break
        total += closes[end - AVERAGE - 1] - close

    return 0.0
