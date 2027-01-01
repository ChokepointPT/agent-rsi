"""只用截至昨日的收盘价判断买点，触发时投入全部现金。"""


def _second_low(history):
    """从峰值下跌至少 40%，反弹至少 10% 后再创新低。"""
    peak = 0.0
    bottom = None
    rebounded = False
    for day, (_, _, close) in enumerate(history):
        if close >= peak:
            peak = close
            bottom = None
            rebounded = False
        elif bottom is None:
            if close <= 0.60 * peak:
                bottom = close
        elif close < bottom:
            if rebounded:
                return day
            bottom = close
        elif close >= 1.10 * bottom:
            rebounded = True
    return None


def buy(history, cash):
    # 最多攒 72 笔月供，避免一直等不到买点。
    if cash >= 72:
        return 1.0

    # 每次只从传入的历史计算，各次回测互不影响。
    entry = _second_low(history)
    if entry is None:
        return 0.0
    if entry == len(history) - 1:
        return 1.0

    closes = [row[2] for row in history[-850:]]
    price = closes[-1]

    # 长期折价时，在接近短期低点的位置买入。
    average = sum(closes[-756:]) / min(756, len(closes))
    if price <= 0.975 * average and price <= 1.002 * min(closes[-9:]):
        return 1.0

    # 长期价格区间较窄时，也接受接近两个月低点的买入机会。
    if max(closes) <= 1.51 * min(closes) and price <= 1.015 * min(closes[-43:]):
        return 1.0
    return 0.0
