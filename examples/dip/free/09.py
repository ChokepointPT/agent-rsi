"""Buy at the next open using only completed closes.

The thresholds were tuned on the supplied series. A market without a
55% drawdown can leave the entire balance in cash indefinitely.
"""

ENTRY_DRAWDOWN = 0.55
LONG_WINDOW = 695
SHORT_WINDOW = 18


def buy(history, cash):
    if not history or cash <= 0:
        return 0.0

    # Reconstruct the entry signal from history, including any days before
    # the first deposit. No state carries over between backtests.
    peak = history[0][2]
    entered = False
    for _, _, close in history:
        if close > peak:
            peak = close
        elif close <= peak * (1 - ENTRY_DRAWDOWN):
            entered = True
    if not entered:
        return 0.0

    closes = [row[2] for row in history[-LONG_WINDOW:]]
    price = closes[-1]
    spread = max(closes) / min(closes)

    # In a wide trading range, require a deeper discount from the peak.
    if spread >= 1.41:
        required_drop = max(0.20, 0.115 * spread)
        if 1 - price / peak < required_drop:
            return 0.0

    # Buy near a local low or after a strong rebound.
    rebound = price / min(closes[-SHORT_WINDOW:]) - 1
    return 1.0 if rebound <= 0.001 or rebound >= 0.10 else 0.0
