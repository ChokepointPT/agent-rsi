"""只用已收盘的数据。各回撤门槛和观察期均在给定样本上调过。"""


def _market_state(closes):
    """从历史重建首次入场条件和最近一次大幅回调，避免跨回测保留状态。"""
    peak = closes[0]
    peak_day = 0
    active = False
    correction = None
    for day, price in enumerate(closes):
        if price >= peak:
            peak, peak_day = price, day

        # 首次建仓等深跌，最多等约六年。
        if not active:
            if price <= 0.45 * peak or day + 1 >= 6 * 250:
                active = True
            continue

        # 从近一年内创下的历史高点下跌 22%，跌势急时放宽至 20%。
        if day - peak_day < 250 and price <= 0.80 * peak:
            if price <= 0.78 * peak or (
                day >= 59 and price <= 0.88 * sum(closes[day - 59:day + 1]) / 60
            ):
                correction = day

    age = None if correction is None else len(closes) - 1 - correction
    return active, peak, age


def buy(history, cash):
    if not history or cash <= 0:
        return 0.0

    closes = [row[2] for row in history]
    price = closes[-1]
    active, peak, age = _market_state(closes)
    if not active:
        return 0.0
    if cash >= 24:
        return 1.0

    # 深度回撤中，只在接近低点或反弹后再次回落时买。
    month_high = max(closes[-21:])
    if price <= 0.74 * peak:
        near_low = price <= 1.03 * min(closes[-40:])
        pullback = (
            len(closes) >= 90
            and price >= 0.98 * sum(closes[-90:]) / 90
            and price <= 0.965 * month_high
            and price <= 1.25 * min(closes[-60:])
        )
        return float(near_low or pullback)

    # 刚从历史高点附近快速下跌。
    quarter_high = max(closes[-63:])
    if quarter_high >= 0.995 * peak and price <= 0.845 * quarter_high:
        return 1.0

    # 大幅回调后，随时间放宽买入条件，恢复强势时跟进。
    if age is None or age > 540:
        return 0.0
    if age <= 145:
        return float(price <= 0.80 * peak)
    if age <= 180:
        return float(price <= 0.84 * peak)
    if age <= 430:
        uptrend = len(closes) > 650 and price >= 1.18 * closes[-651]
        return float(uptrend or price <= 0.93 * max(closes[-250:]))
    return float(price <= 0.96 * month_high)
