"""python3 wait.py   no AI: put 1 aside every month and wait until 0050 closed 5, 10, 15, 20 or 30 % under its highest close so far,
then buy everything at the next open. Against buying on the first trading day of every month, and against someone who buys
every fall exactly at its lowest close. 0050 with payouts put back, July 2003 to December 2026, 0.1425 % per purchase, no interest."""
import csv

FEE = 0.001425
R = [r for r in csv.DictReader(open("0050.csv"))]
mon, op, cl = [r["date"][:7] for r in R], [float(r["open"]) for r in R], [float(r["close"]) for r in R]
n = len(R)
first = [i for i in range(1, n) if mon[i] != mon[i - 1]]
high = []
for c in cl:
    high.append(max(c, high[-1]) if high else c)


def value(days_to_buy, price):
    cash = shares = 0.0
    dep = set(first)
    for i in range(first[0], n):
        cash += i in dep
        if cash and i in days_to_buy:
            shares += cash * (1 - FEE) / price[i]
            cash = 0.0
    return (shares * cl[-1] + cash) / len(first)


print(f"first day of every month   {value(set(first), op):.2f}")
for x in (0.05, 0.10, 0.15, 0.20, 0.30):
    down = [cl[i] <= high[i] * (1 - x) for i in range(n)]
    v = value({i for i in range(1, n) if down[i - 1]}, op)
    waited = dearer = 0
    for i in first:
        if down[i - 1]:
            continue
        j = next((k for k in range(i, n - 1) if down[k]), None)
        if j is not None:
            waited += 1
            dearer += op[j + 1] > op[i]
    print(f"wait for a fall of {100 * x:2.0f} %    {v:.2f}   months that had to wait and then bought {waited}, at a higher price {dearer}")
low, i = set(), 0
while i < n:
    if cl[i] < high[i]:
        j = i
        while j < n and cl[j] < high[j]:
            j += 1
        low.add(min(range(i, j), key=lambda k: cl[k]))
        i = j
    else:
        i += 1
print(f"every fall at its lowest   {value(low, cl):.2f}")
