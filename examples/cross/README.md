# Buy the golden cross, sell the death cross. Does it make money?

    python3 cross.py                 # TSMC (2330), averages of 5 and 20 days
    python3 cross.py 0050 50 200     # any Taiwan stock or fund, any two averages
    python3 cross.py AAPL 10 20      # US tickers work too
    python3 cross.py all             # 11 names, 15 pairs of averages

Python 3, nothing to install. It downloads the prices itself, a few seconds per name.

When the short average closes above the long one, buy at the next day's open. When it closes below, sell at the next day's open. All in or all out.

TSMC, 2004-01-02 to 2026-12-31:

| | 1 becomes | worst fall |
|---|---|---|
| do nothing | 91.47 | -46 % |
| 5 over 20, no costs | 6.53 | |
| 5 over 20, fee and tax | 2.23 | -66 % |
| 60 over 240, fee and tax | 47.69 | -33 % |

366 trades for 5 over 20. Fee 0.1425 % each way and 0.3 % tax on a sale take two thirds. Of the 20 best days the rule missed 14, and 10 of those came within 10 trading days after one of the 50 worst.

165 runs: 11 names, all 15 pairs of the six usual averages (5, 10, 20, 60, 120 and 240 days). Seven are ahead of doing nothing, and no pair is ahead on more than two names. 10 over 20 wins on Tesla and loses on the other ten.

What the slow pairs do give, a long average of 60 days or more: a smaller worst fall in 128 of 132 runs.

## The mistakes in the first runs

1. The first table had six pairs, picked by the AI that wrote the program. One win in 66. With all 15 pairs it is 7 in 165. Pick the full set before you look.
2. One program counted 366 trades, the other 368. On nine days both averages of TSMC are exactly the same, because prices are round numbers. The computer's rounding decided whether that was a cross. Now equal means nothing has crossed, and both agree. A second model wrote its own version without seeing this one: 366 trades, 2.23.
3. The first data came from Yahoo. For Taiwan it has missing days and wrong adjustments before 2010. This program uses FinMind's open data and the exchange's reference price on every ex day and split. Its TSMC closes were compared with the exchange's own monthly tables from 2010 to 2026: 4,165 days, all the same. Since 2027-01-01 the US prices come from FinMind too, because Yahoo turns away programs that do not pretend to be a browser. The seven wins are the same seven, and it is still 128 of 132.
4. The first table was still wrong for two of the 11 names. When a company pays back part of its capital there are fewer shares and the price jumps, without any gain. FinMind's payout table does not list these days. Chunghwa Telecom had four of them, Hon Hai one. Doing nothing with Chunghwa falls from 16.99 to 10.26, with Hon Hai from 17.12 to 14.11. It is still 7 in 165. A simple check found it: Taiwan stops a stock at 10 % a day (7 % until June 2015), so a bigger step between two adjusted closes means that something is missing. The program now prints such days.

FinMind allows a limited number of calls per hour without a login. Prices are kept in the folder `prices`, so a second run needs no calls.

## What this does not say

TSMC was picked because everybody knows it, and today we know that it won. That is why the other ten names are there. Cash earns nothing here, dividends are not taxed, and the fee is the list price without a discount. Past results say nothing about the future. Not investment advice.
