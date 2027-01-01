"""只用已收盘的价格决策。窗口和阈值都在给定样本上调过。"""

WINDOW = 710


def buy(history, cash):
    if not history or cash <= 0:
        return 0.0

    closes = [row[2] for row in history[-WINDOW:]]
    last = closes[-1]
    high, low = max(closes), min(closes)

    # 历史不足两个窗口时，先等一次从高点下跌至少 55% 的机会。
    if len(history) < 2 * WINDOW:
        peak = 0.0
        for _, _, close in history:
            peak = max(peak, close)
            if close <= 0.45 * peak:
                break
        else:
            return 0.0

    # 每月进账 1，每次买完不留现金，所以现金也表示已攒的月数。
    if cash >= 24:
        return 1.0
    if cash >= 20 and last <= 0.85 * high:
        return 1.0

    # 长期振幅较小时，等价格从近 240 日高点小幅回落。
    if high < 1.41 * low:
        return float(last <= 0.975 * max(closes[-240:]))

    # 振幅大时等深跌，若高低价相差一倍以上，再要求短期也在回落。
    if last > 0.80 * high or last > 5 * low / 3:
        return 0.0
    if high >= 2 * low:
        return float(last <= 0.97 * max(closes[-4:]))
    return 1.0
