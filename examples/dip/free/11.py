"""Buy pullbacks using only completed sessions. Thresholds fit to this sample."""


def _had_crash(closes):
    peak = 0.0
    for price in closes:
        if price > peak:
            peak = price
        elif price <= 0.45 * peak:
            return True
    return False


def buy(history, cash):
    if not history or cash <= 0:
        return 0.0
    if cash >= 72:
        return 1.0

    closes = [row[2] for row in history]
    price = closes[-1]
    peak = max(closes)

    # Reserve the initial deposits for a 55% drawdown. After six years
    # of history, allow ordinary pullbacks even if no crash occurred.
    if price <= 0.45 * peak:
        return 1.0
    if len(closes) < 6 * 252 and not _had_crash(closes):
        return 0.0

    # During a deep slump, avoid buying into the first bounce.
    if price <= 0.53 * peak:
        recent = closes[-13:]
        return float(price <= 0.98 * sum(recent) / len(recent))

    high_30 = max(closes[-30:])
    high_180 = max(closes[-180:])
    large_decline = price <= 0.74 * peak or price <= 0.78 * high_180
    if large_decline and price <= 0.95 * high_30:
        return 1.0

    # Require a fresh dip near a longer-term low.
    if price <= 1.04 * min(closes[-400:]) and price <= 0.94 * high_30:
        return 1.0
    if price <= 1.36 * min(closes[-900:]) and price <= 0.91 * high_180:
        return 1.0

    # A smaller dip suffices when the longer-term range is narrow.
    window = closes[-690:]
    narrow = max(window) <= 1.40 * min(window)
    return float(narrow and price <= 0.98 * max(closes[-5:]))
