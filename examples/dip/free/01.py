"""只用截至昨日的收盘价。窗口和阈值经过样本内调参。"""


def buy(history, cash):
    if not history or cash <= 0:
        return 0.0

    # 等收盘价比起始收盘价低至少 2% 才开始，最迟第 72 笔入金时买入。
    # 一旦触发，即使后来价格回升，也不再回到初始等待状态。
    if history[-1][0] - history[0][0] < 72:
        entry = 0.98 * history[0][2]
        if all(close > entry for _, _, close in history):
            return float(cash >= 72)

    # 还没有完整的长期窗口时按月买。之后最多攒 24 笔入金。
    if len(history) < 850 or cash >= 24:
        return 1.0

    prices = [row[2] for row in history[-850:]]
    last = prices[-1]

    def mean(days):
        return sum(prices[-days:]) / days

    def narrow(days, ratio):
        window = prices[-days:]
        return max(window) <= ratio * min(window)

    # 长期均价下方，买在近期低点附近，或在大跌后出现反弹时买入。
    if last <= 0.975 * mean(755):
        annual = mean(250)
        near_low = (last <= 1.02 * min(prices[-32:]) and
                    last <= 1.035 * min(prices[-106:]))
        rising = last > 1.08 * annual and last <= 1.04 * min(prices[-30:])
        rebound = last <= 0.90 * annual and last > 1.045 * prices[-58]
        if near_low or rising or rebound:
            return 1.0

    # 长期波幅较小时，短期回调即可买入。
    if narrow(850, 1.51):
        if last <= 0.991 * prices[-51]:
            return 1.0
        if last > 1.10 * mean(320) and last <= 0.975 * max(prices[-20:]):
            return 1.0

    # 若近一年多的波幅收窄，等价格接近区间底部。
    return float(narrow(310, 1.20) and last <= 0.845 * max(prices[-250:]))
