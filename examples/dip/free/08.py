"""只用截至昨天的收盘价和今早的现金决定买入比例。"""

YEAR = 250
PEAK_WINDOW = 5 * YEAR
TREND_WINDOW = 3 * YEAR
VALUE_WINDOW = 840


def buy(history, cash):
    if len(history) < PEAK_WINDOW:
        return 0.0

    closes = [row[2] for row in history[-PEAK_WINDOW:]]
    price = closes[-1]
    peak = max(closes)
    recent = closes[-YEAR - 1:]
    daily_move = sum(abs(b / a - 1) for a, b in zip(recent, recent[1:])) / YEAR

    # 高波动时等深跌。用近一年内的最低 20 日均价过滤单日尖峰。
    if daily_move > 0.012:
        low_mean = min(sum(closes[i - 20:i]) / 20
                       for i in range(len(closes) - YEAR + 1, len(closes) + 1))
        if low_mean > 0.5 * peak:
            return 0.0
    elif cash >= 24 or (cash >= 18 and price <= 0.85 * max(recent[1:])):
        # 波动平缓时，现金积累越久，对买点的要求越低。
        return 1.0

    # 在长期均价下方等短线回落，接近高点时只买偏离均价不远的行情。
    value_mean = sum(closes[-VALUE_WINDOW:]) / VALUE_WINDOW
    trend_mean = sum(closes[-TREND_WINDOW:]) / TREND_WINDOW
    dip = price <= value_mean and price <= 0.995 * closes[-6]
    trend = 0.93 * peak <= price <= 1.15 * trend_mean
    return 1.0 if dip or trend else 0.0
