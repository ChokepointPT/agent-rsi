# Keep Taiwan stocks over the Lunar New Year, or sell before?

    python3 newyear.py

Python 3, nothing to install. It uses `../cross/cross.py` for the prices of single stocks, so keep both folders next to each other.

Taiwan's market closes for more than a week every Lunar New Year. New York stays open. The program finds the 28 holidays from 1999 to 2026 (the longest pause between January 10 and March 5) and looks at the first day after each.

| | average | up |
|---|---|---|
| first day after the holiday | +0.48 % | 20 of 28 |
| any day | +0.04 % | 53 % |
| US stocks rose during the holiday, first day in Taiwan | +1.42 % | 18 of 21 |
| US stocks fell during the holiday, first day in Taiwan | -2.32 % | 2 of 7 |

The three worst: -5.75 % (2020), -3.62 % (2003), -3.53 % (2025).

Too late at the open? All 17 holidays with rising US stocks since 0050 exists (2004 to 2026):

| | last close to open | open to close |
|---|---|---|
| 0050 | +1.58 %, up 16 of 17 | -0.02 %, up 8 of 17 |
| TSMC (2330) | +2.95 %, up 17 of 17 | -0.40 %, up 5 of 17 |

Held all the time the index becomes 6.31 times. Sold before every holiday and bought back at the first close, with fee and tax: 4.72 times.

## What this does not say

28 holidays are not many. Draw 28 days at random and about four times in a hundred the average is as good as this one.
The index is the exchange's own, without dividends. US stocks are SPY, from the close of the evening before Taiwan's last day to the close of the evening before its first day.
A first version used Yahoo's index. It misses days around some holidays: 1999 came out as +8.9 %, the exchange says +4.7 %.
Not investment advice.
