# Let your strategy sit an exam

Pick the best strategy on the old days. Then test it once on days it has never seen.

```
python3 exam.py            # Apple, 10,948 pairs of moving averages, ten seconds
python3 exam.py NVDA .6    # another ticker, another share of days to pick on
python3 exam.py 2330       # Taiwan stocks and funds work too
python3 exam.py all        # 11 names, three ways to cut the days, 33 exams, about five minutes
```

Python 3, nothing to install. It takes its prices from `../cross/cross.py`, so keep both folders next to each other.

## The rule

Own it while the short average (2 to 50 days) is above the long one (10 to 250 days), otherwise hold cash.
The signal is known at the close, the trade happens at the next open. US stocks pay 0.1 % per trade, Taiwan pays its real fee and tax.
Doing nothing means: buy at the first open, pay once, keep it.

## What came out, prices up to December 31, 2026

Apple, picked on 1980 to February 2013:

| | old days | exam |
|---|---|---|
| the best pair, 12 and 42 days | 669.5 times | 4.88 times, place 10,360 of 10,948 |
| doing nothing | 137.4 times | 25.02 times |

Not one of the 10,948 pairs beat doing nothing in the exam.

The same exam for 11 names. The list was fixed before the test:

| picked on the first | winner behind doing nothing | average place of the winner |
|---|---|---|
| 60 % | 11 of 11 | 4,681 |
| 70 % | 11 of 11 | 5,215 |
| 80 % | 10 of 11 | 4,888 |

The middle of 10,948 is 5,474. Picking the winner was about as good as drawing a pair out of a hat: 11 random draws land between 4,500 and 6,400 two times out of three.

The first table here was wrong. Two of the 11 names had paid back part of their capital, their prices jumped, and the price source does not list such days. With the jumps the averages were 5,235, 5,800 and 5,295. See the README of `../cross` for how it was found.

## Limits

The exam years were mostly rising markets and all 11 names are survivors. Doing nothing is hard to beat in years like that, so look at the places more than at the multiples.
The old order is not worthless everywhere. For SPY, Chunghwa Telecom (2412) and Hon Hai (2317) pairs that did well before also did a bit better later. For Apple it was the other way round.
This is one family of rules. It says nothing about others. Give yours the same exam.

Not investment advice.
