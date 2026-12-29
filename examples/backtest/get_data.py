"""python3 get_data.py [LAST_DAY]     downloads daily prices from Yahoo Finance and writes shown.csv (for the AI) and hidden.csv (for the exam)
A = gold (GLD), B = S&P 500 (SPY), C = long US treasuries (TLT), D = bitcoin (BTC-USD). Adjusted closes, only days on which all four have a price.
Names and dates are left out on purpose: a model knows the history of these four by heart. The prices are Yahoo's, please do not republish them."""
import csv, datetime as dt, json, sys, urllib.request

WHAT = {"A": "GLD", "B": "SPY", "C": "TLT", "D": "BTC-USD"}
FIRST, SPLIT, LAST = "2014-09-17", "2022-12-30", sys.argv[1] if len(sys.argv) > 1 else "2026-12-24"


def prices(symbol):
    a, b = (int(dt.datetime.fromisoformat(d + "T00:00:00+00:00").timestamp()) for d in (FIRST, LAST))
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?period1={a - 86400}&period2={b + 2 * 86400}&interval=1d&events=div%2Csplit"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
        d = json.load(r)["chart"]["result"][0]
    q = d["indicators"]
    close = q.get("adjclose", [{}])[0].get("adjclose") or q["quote"][0]["close"]
    off = d["meta"].get("gmtoffset", 0)
    return {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).strftime("%Y-%m-%d"): c for t, c in zip(d["timestamp"], close) if c}


P = {k: prices(s) for k, s in WHAT.items()}
days = [d for d in sorted(set.intersection(*map(set, P.values()))) if FIRST <= d <= LAST]
for name, part in (("shown.csv", [d for d in days if d <= SPLIT]), ("hidden.csv", [d for d in days if d >= SPLIT])):
    with open(name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["day", *WHAT])
        for i, d in enumerate(part):
            w.writerow([i + 1, *(round(100 * P[k][d] / P[k][part[0]], 4) for k in WHAT)])
    print(name, len(part), "days,", part[0], "to", part[-1])
