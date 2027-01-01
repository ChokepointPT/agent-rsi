# Does a fund that pays every month beat the plain index?

    python3 income.py                        # the five funds below, about 10 seconds
    python3 income.py SCHD SPY 2013-12-31    # your fund, its index, the first day

Python 3, nothing to install. It puts 10,000 into the fund and into the index on the same day.

Payouts bought back on the day they are paid (ex date), to 2026-12-29:

| fund | index | from | fund | index | fund per year | index per year |
|---|---|---|---|---|---|---|
| QYLD | QQQ | 2013-12-31 | 26,910 | 85,023 | 7.9 % | 17.9 % |
| XYLD | SPY | 2013-12-31 | 25,255 | 49,528 | 7.4 % | 13.1 % |
| JEPI | SPY | 2020-06-01 | 19,468 | 26,440 | 10.7 % | 15.9 % |
| JEPQ | QQQ | 2022-05-04 | 18,177 | 21,072 | 13.7 % | 17.4 % |
| 0056.TW | 0050.TW | 2014-01-02 | 46,994 | 90,466 | 12.7 % | 18.5 % |

Payouts taken as cash: QYLD paid 11,305 and 6,676 is left. Sell the same cash out of QQQ on the same days and 44,927 is left.

## The mistake in the first run

The first run said 0056 beat 0050 by almost two to one. 0050 split 4 for 1 in June 2025. Yahoo divides its prices by 4 from 2014-01-02 on, but not on 2013-12-31, and not the payout of 2014-10-24. One wrong day turned the result around. The program stops when a price moves more than 30 % in a day.

A second one, found on 2026-12-31: Yahoo lists a 0050 payout on 2022-08-02 that is not in the exchange's own list of ex dates (twse.com.tw, 除權除息計算結果表). Without it 0050 goes from 90,646 to 90,466. All other 0050 and 0056 payouts since 2014 match the exchange.

## Where the prices come from

The table was made with Yahoo's prices. Yahoo turns away programs that do not pretend to be a browser, so since 2027-01-01 the program uses FinMind's open data, which needs no login. For US funds it works the payouts out from the adjusted close. Every number per year is still the same, the final values move by up to half a per cent. Three of XYLD's 156 payouts are too small to be seen that way.

## What this does not say

No tax, no trading cost. These years were mostly up. A fund that sells its upside can win when the index goes nowhere. Past results say nothing about the future. Not investment advice.
