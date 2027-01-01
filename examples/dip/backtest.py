"""python3 backtest.py     runs buy() of strategy.py on data.csv and compares it with the saver who buys on the first day of every month

strategy.py must contain  buy(history, cash)
  history   list of (month, open, close), oldest day first, up to YESTERDAY. month counts up, a new number is a new month
  cash      the money in your hand this morning, this month's deposit is already in it
  returns   which part of cash to spend at today's open, 0.0 to 1.0
It is called on every trading day. Every month brings 1, on its first trading day. You only buy, you never sell.
A purchase costs 0.1425 %. Cash earns nothing. At the end everything you own is worth the last close."""
FEE = 0.001425


def load(f):
    return [(int(m), float(o), float(c)) for m, o, c in (l.split(",") for l in open(f).read().split("\n")[1:] if l)]


def run(buy, rows, start=1):
    """value at the end for every 1 paid in: yours, the plain saver's. Days before start are history only"""
    hist, cash, mine, plain, paid = list(rows[:start]), 0.0, 0.0, 0.0, 0
    for i in range(start, len(rows)):
        m, o, c = rows[i]
        if m != rows[i - 1][0]:
            cash += 1
            paid += 1
            plain += (1 - FEE) / o
        if cash > 1e-9:
            x = min(1.0, max(0.0, float(buy(hist, cash))))
            mine += cash * x * (1 - FEE) / o
            cash -= cash * x
        hist.append(rows[i])
    last = rows[-1][2]
    return (mine * last + cash) / paid, plain * last / paid


if __name__ == "__main__":
    from strategy import buy
    a, b = run(buy, load("data.csv"))
    print(f"yours {a:.4f}   plain saver {b:.4f}   difference {100 * (a / b - 1):+.2f} %")
