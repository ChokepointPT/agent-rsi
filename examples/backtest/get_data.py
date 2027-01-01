"""python3 get_data.py [LAST_DAY]     downloads daily prices and writes shown.csv (for the AI) and hidden.csv (for the exam)
A = gold (GLD), B = S&P 500 (SPY), C = long US treasuries (TLT), D = bitcoin. Adjusted closes, only days on which all four have a price.
Names and dates are left out on purpose: a model knows the history of these four by heart.
The three funds come from FinMind's open data, bitcoin from Bitstamp's public daily candles. Both allow programs and need no login."""
import csv, datetime as dt, json, sys, urllib.request

WHAT = {"A": "GLD", "B": "SPY", "C": "TLT", "D": "BTC"}
FIRST, SPLIT, LAST = "2014-09-17", "2022-12-30", sys.argv[1] if len(sys.argv) > 1 else "2026-12-24"


def ask(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "python-script/1.0"}), timeout=60) as r:
        return json.load(r)


def fund(symbol):
    url = f"https://api.finmindtrade.com/api/v4/data?dataset=USStockPrice&data_id={symbol}&start_date={FIRST}"
    return {r["date"]: r["Adj_Close"] for r in ask(url)["data"] if r["Adj_Close"]}


def bitcoin():
    out, t = {}, int(dt.datetime.fromisoformat(FIRST + "T00:00:00+00:00").timestamp())
    while True:                                  # 1,000 days at a time
        rows = ask(f"https://www.bitstamp.net/api/v2/ohlc/btcusd/?step=86400&limit=1000&start={t}")["data"]["ohlc"]
        out.update({dt.datetime.fromtimestamp(int(r["timestamp"]), dt.timezone.utc).strftime("%Y-%m-%d"): float(r["close"]) for r in rows})
        if len(rows) < 1000:
            return out
        t = int(rows[-1]["timestamp"]) + 86400


P = {k: bitcoin() if s == "BTC" else fund(s) for k, s in WHAT.items()}
days = [d for d in sorted(set.intersection(*map(set, P.values()))) if FIRST <= d <= LAST]
for name, part in (("shown.csv", [d for d in days if d <= SPLIT]), ("hidden.csv", [d for d in days if d >= SPLIT])):
    with open(name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["day", *WHAT])
        for i, d in enumerate(part):
            w.writerow([i + 1, *(round(100 * P[k][d] / P[k][part[0]], 4) for k in WHAT)])
    print(name, len(part), "days,", part[0], "to", part[-1])
