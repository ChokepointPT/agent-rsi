# Does an indicator know more than a coin?

    python3 coin.py          # TSMC (2330)
    python3 coin.py 2317     # another stock from Taiwan
    python3 coin.py all      # 50 stocks
    python3 coin.py next     # the 50 behind them

Python 3, nothing to install. It takes the prices with `../stops/stops.py`, so keep the folders `coin`, `stops` and `cross` next to each other.

KD, RSI, MACD and Bollinger bands with the settings from the textbook. The signal is read at the close and traded at the next open, with all the money, fee and tax included, from February 12, 2004 to the end of 2026. The 50 stocks had the largest trading value on February 11, 2004. The ones that are gone today count too.

## Question 1: how often is it right, and how often is any day right?

| | higher 20 trading days later |
|---|---|
| KD says buy | 53.1 % |
| RSI says buy | 55.0 % |
| MACD says buy | 51.9 % |
| Bollinger says buy | 52.5 % |
| any day at all | 52.1 % |

An indicator that is right 53 times out of 100 sounds fine until you know that every day is right 52 times.

## Question 2: the coin

Write down for each day whether the indicator holds the stock. Now move this row along the calendar by 60 days, by 61, by 62, and join the end to the front. The trades are as many, the days in the market are as many, the costs are the same. Only the dates are others. Each of these rows is a coin.

| | 1 becomes | typical coin | coins beaten | trades |
|---|---|---|---|---|
| KD | 1.01 | 1.26 | 8 % | 25 |
| RSI | 1.09 | 1.32 | 23 % | 20 |
| Bollinger bands | 0.67 | 1.14 | 1 % | 53 |
| MACD | 0.71 | 0.51 | 93 % | 196 |
| doing nothing | 2.57 | | | |

The numbers are the geometric mean of the 50 stocks. All stocks move by the same number of days, so each coin lives through the same crashes. The program draws 1,000 coins, the table counts all 5,340, so your run may differ by two or three points.

The three that buy what has fallen do worse than chance. MACD buys what is rising and beats the coin, but it trades 196 times. Without fee and tax it would end at 2.23.

## Other settings

45 settings were written down before the first run: other numbers of days, other thresholds, the zero line for MACD, breaking out of the band instead of coming back into it. None of them ended above doing nothing. The more a setting trades, the less is left (rank correlation -0.75). Of the 8 settings with more than 200 trades, 5 leave less than 0.20.

Of the 18 settings that follow the trend 13 beat more than half of the coins, of the 24 that buy low only 5. Split into 2004 to 2015 and 2016 to 2026 the trend settings do better than the coin both times. Buying low was clearly worse in the first part and about even in the second.

In the first part alone, when a typical stock gained almost nothing, 8 of the 45 settings did end above doing nothing. An indicator keeps you out of the market about half of the time. That helps with a stock that falls and costs a lot with one that rises.

## Other stocks

The list is one of many. Here are three others, same rules, share of the coins beaten:

| | KD | RSI | Bollinger | MACD | doing nothing |
|---|---|---|---|---|---|
| the 50 largest on February 11, 2004 (above) | 8 % | 23 % | 1 % | 93 % | 2.57 |
| ranks 51 to 100 on the same day, `python3 coin.py next` | 0 % | 14 % | 2 % | 92 % | 2.66 |
| all 100 | 1 % | 17 % | 0 % | 95 % | 2.61 |
| the 50 largest of the next day | 2 % | 8 % | 0 % | 52 % | 3.45 |

In 4,000 random halves of the 100 the first three never beat half of the coins, and MACD always did (75 % to 99 % of them). None of the 45 settings beats doing nothing on these four lists. In 13 % of the random halves one to four of them do.

## Your own rule

Write a function that takes the rows `[day, open, high, low, close]` and gives back 1 (buy), -1 (sell) or 0 for every day, and add it to `INDICATORS`.

Past results say nothing about the future. Not investment advice.
