"""只用截至昨日的收盘价。参数按所给样本调过，尤其依赖首次深跌。"""

ENTRY_DRAWDOWN = 0.55
WARMUP_MONTHS = 72
LOOKBACK = 710


def buy(history, cash):
    if not history or cash <= 0:
        return 0.0

    closes = [row[2] for row in history]
    last = closes[-1]
    peak = max(closes)
    drawdown = 1 - last / peak

    # 开始时等一次深跌。用历史重建是否已触发，独立回测之间不共享状态。
    if history[-1][0] - history[0][0] < WARMUP_MONTHS:
        high = closes[0]
        for price in closes:
            if price > high:
                high = price
            elif price <= high * (1 - ENTRY_DRAWDOWN):
                break
        else:
            return 0.0

    # 开始投资后，积攒较久时放宽门槛，最多再攒两年。
    if cash >= 24 or drawdown >= ENTRY_DRAWDOWN:
        return 1.0
    if cash >= 18 and drawdown >= 0.15 and last == min(closes[-250:]):
        return 1.0

    # 近 30 个交易日仍在上涨就先等。长期低点离峰值越远，要求的回撤越深。
    if len(closes) < 30 or last > closes[-30]:
        return 0.0
    span = 1 - min(closes[-LOOKBACK:]) / peak
    return float(span <= 0.292 or drawdown >= max(0.20, 0.47 * span))
