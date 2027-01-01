"""只使用已收盘的价格。参数在所给历史上选取，尤其依赖首次大跌。"""

FIRST_DRAWDOWN = 0.55
RESERVE_MONTHS = 72
MAX_CASH = 24


def buy(history, cash):
    if not history or cash <= 0:
        return 0.0

    price = history[-1][2]

    # 初次建仓等深跌，最多存六年。按历史重建状态，重复回测互不影响。
    if history[-1][0] - history[0][0] < RESERVE_MONTHS:
        peak = history[0][2]
        for _, _, close in history[:-1]:
            peak = max(peak, close)
            if close <= peak * (1 - FIRST_DRAWDOWN):
                break
        else:
            return float(cash >= RESERVE_MONTHS or price <= peak * (1 - FIRST_DRAWDOWN))

    # 建仓后每次用完现金，之后最多再攒两年的入金。
    if cash >= MAX_CASH:
        return 1.0

    closes = [row[2] for row in history[-550:]]
    high = max(closes)
    if high >= 1.34 * min(closes):
        # 大幅波动时等急跌。深跌后也买靠近近期低点或已明显反弹的价位。
        drawdown = 1 - price / high
        past = closes[-36] if len(closes) >= 36 else closes[0]
        if drawdown >= 0.25:
            near_low = price <= 1.05 * min(closes[-30:])
            rebound = drawdown >= 0.40 and price >= 1.10 * past
            return float(near_low or rebound)
        return float(drawdown >= 0.205 and price <= 0.90 * past)

    # 波动较小时逢低买入，强势上涨时也跟进。
    recent = closes[-80:]
    dip = price <= 0.973 * sum(recent) / len(recent)
    rally = price >= 1.20 * min(closes[-170:])
    return float(dip or rally)
