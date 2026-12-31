# Where do you put the stop, where the target?

    python3 stops.py            # TSMC (2330), 64 settings
    python3 stops.py 2317 8 20  # Hon Hai with your own pair: stop 8 %, target 20 %. 0 = not set
    python3 stops.py all        # 50 stocks
    python3 stops.py ways       # the same 50: four ways to handle a loss

Python 3, nothing to install. It takes the prices with `../cross/cross.py`, so keep both folders next to each other. FinMind allows about 300 calls an hour without a login. For all 50 stocks the program needs 150 and waits by itself when the limit is reached.

Buy at the open of every trading day since February 12, 2004. Hold for up to 250 trading days. Fee and tax included. If stop and target are touched on the same day, the stop counts. All 64 settings were written down before the first run.

The 50 stocks had the largest trading value on February 11, 2004, the first day in the exchange's public daily table. Nobody could know then who would win. Ten of them no longer exist, they count until their last day.

## Take the win early?

| sell at | ends with a gain | average |
|---|---|---|
| +3 % | 91.7 % | +0.4 % |
| +5 % | 87.1 % | +1.2 % |
| +10 % | 77.8 % | +2.8 % |
| +20 % | 66.8 % | +5.0 % |
| +50 % | 58.8 % | +8.2 % |
| never | 57.8 % | +11.3 % |

The best tenth of all purchases earns 90 % of what is left in the end. Whoever sells at +3 % is no longer there for it.

## And the stop?

A stop at 10 % is reached in 60 % of all purchases. Three out of four of those are above the buying price again within a year.

| | average | one in twenty ends at | bought October 2007 to June 2008 |
|---|---|---|---|
| no stop | +11.2 % | -38.3 % | -40.9 % |
| stop at 10 %, the money waits | +6.7 % | -12.0 % | -10.9 % |
| stop at 10 %, another stock the next day | +11.4 % | -36.4 % | -43.1 % |
| ten stocks, no stop | +11.5 % | -22.5 % | -40.8 % |

A stop is an insurance against a crash, and the price is a good part of the average. It only works if the money then stays out. Going straight into the next stock is the same as no stop. Ten stocks cost nothing and help against one bad stock. They do not help when everything falls.

The third row uses random draws, so your run will differ by about half a point.

## Other stocks

Does the answer hang on the list? The same rules on ranks 51 to 100 of the same day, 226,318 purchases (`python3 stops.py next` and `python3 stops.py next ways`):

| | average | one in twenty ends at | bought October 2007 to June 2008 |
|---|---|---|---|
| no stop | +15.0 % | -41.4 % | -38.1 % |
| stop at 10 %, the money waits | +9.1 % | -12.0 % | -10.8 % |
| stop at 10 %, another stock the next day | +15.1 % | -37.8 % | -41.0 % |
| ten stocks, no stop | +15.5 % | -22.9 % | -38.0 % |

Selling at +10 % ends with a gain in 77.8 % again and earns +2.6 % on average. The stop at 10 % is reached in 62 % of the purchases, 77 % of those are above the buying price again within a year. Other numbers, the same order.

## What went wrong first

The first run said +12.2 % for doing nothing. When a company reduces its capital there are fewer shares, the price jumps, and nobody has gained anything. The price source does not list these days. A simple check found them: Taiwan stops a stock at 10 % a day (7 % until June 2015), so a bigger step between two adjusted closes means that something is missing. There were 17 in 50 stocks. From 2011 on the exchange publishes the reference price. For six older ones no price was found, there the first open counts as unchanged.

## What this does not say

These twenty years went mostly up, and holding looks good in years like that. In a market that falls for years the stop looks much better. Purchases on neighbouring days are nearly the same trade, so 241,954 purchases are far fewer independent tests. The table for "another stock" draws from the same 50. Past results say nothing about the future. Not investment advice.
