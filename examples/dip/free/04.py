"""用截至昨天的收盘价判断回撤。参数按给定样本回测选取。"""

YEAR = 252


def buy(history, cash):
    if not history or cash <= 0:
        return 0.0

    # 初期先等深跌。最多等六年，之后即使没出现过深跌也转入常规买入。
    if len(history) < 6 * YEAR:
        peak = 0.0
        for _, _, close in history:
            peak = max(peak, close)
            if close <= 0.45 * peak:
                break
        else:
            return 0.0

    # 常规阶段最多积攒两年的入金。
    if cash >= 24:
        return 1.0

    closes = [row[2] for row in history[-3 * YEAR:]]
    high = max(closes)
    last = closes[-1]
    year_high = max(closes[-YEAR:])

    # 三年价格区间较窄时买小回调，否则要求长短两个周期都明显回落。
    if high <= 1.44 * min(closes):
        return 1.0 if last <= 0.975 * year_high else 0.0
    if last <= 0.775 * high and last <= 0.835 * year_high:
        return 1.0
    return 0.0
