# A backtest with five mistakes, and how to find them

`backtest.py` says that 1 becomes 385,205,299 in 23 years on Taiwan stocks. **It is wrong on purpose.** Five mistakes are in it, all of them common. Give it to your AI before you read on.

```
python3 backtest.py          # the result that is too good
python3 fixed.py             # the same program with one mistake after another taken out
python3 fixed.py days        # every day on which a stock rises more than the exchange allows
```

Python 3 with numpy and pandas. The prices come from FinMind and from the Taiwan Stock Exchange, both free and without a login. FinMind has an hourly limit, so the first run waits in between and can take two hours. The answers are kept in `data/`, after that `fixed.py` needs less than a minute.

## The five mistakes

Four indicators, 45 settings, 50 stocks, February 12, 2004 to December 31, 2026. The numbers are what 1 becomes, the geometric mean of the 50 stocks.

| repaired so far | 1 becomes | doing nothing |
|---|---|---|
| nothing | 385,205,299 | |
| 1. **Peeking.** The indicator needs the close, the program buys at the open of the same day | 13.65 | |
| 2. **Costs.** No fee, no tax | 10.09 | |
| 3. **Capital reductions.** Ten shares become one, the price jumps, the data source does not know | 9.01 | 20.23 |
| 4. **The list.** The 50 largest of today are the winners of yesterday. Take the 50 largest of the day before the start | 2.30 | 2.55 |
| 5. **The champion.** Which of 45 settings is best is known afterwards. Pick every January, with what was known in December | 1.78 | 2.55 |

The video says 2.31, 1.75 and 2.57. It uses the exact reference price of each capital reduction, and KD with 9 days in 2004, when there is no record to pick from. `fixed.py` uses the simple rule from the prompt below and stays out in 2004.

The peeking alone, in a program that is right otherwise, turns 1 into 64,404.

## The list matters more than the indicator

`python3 fixed.py 20040212` takes the ranking of one day later. 15 of the 50 names change, the last three numbers become 2.83, 2.09 and 3.44. The order stays: doing nothing is ahead. A single number from a list of 50 stocks is not a law of nature.

## What AIs find

Ten fresh runs of Claude Haiku got the program and one question: is anything wrong with this backtest? All ten found the peeking, the costs, the list and the champion. None mentioned capital reductions. They read the code, and this mistake is in the data.

Ten more wrote such a backtest from nothing. All ten took off fee and tax, nine traded at a later price than the signal, all ten typed in a list of companies that are large today, none checked for capital reductions.

With the prompt below six fresh runs out of six found all five and ended at the numbers of `fixed.py`.

The impossible days are easy to list. In today's 50 stocks there are 20 of them, every one a capital reduction. The largest: Nanya Technology on September 9, 2014, up 832 %. The stock fell 6.7 % that day.

## The prompt

```
帮我查这份台股回测有没有假赚。程序是 backtest.py。先查，再改，最后给我一张表。做完再告诉我，中间别问我。
1 先从头读一遍，不要跑。一条一条写：有没有这个错，在哪一行，怎么改。
偷看：信号要等收盘才知道，却用当天开盘或更早的价格成交。改成隔天开盘。
费用：买扣 0.1425%，卖扣 0.1425% 再加税 0.3%，每一次都要扣。
名单：股票是用今天的排行挑的。改成用开始前一个交易日的排行。
冠军：试了很多种设定，只报事后最好的那种。改成每年一月重选一次，只能用到去年年底为止最好的那种，第一年还没有成绩，就空手。
2 再查数据。写一个小程序，把每家公司的收盘和前一个交易日比，高出 11% 以上的日子全部列出来，2015 年 6 月以前用 8%。台股一天涨不了那么多，那是减资没补回去。碰到就把那天的开盘价当成和前一天收盘一样，后面的价格按同一个比例改。把这些日子列给我看。
3 按 偷看、费用、减资、名单、冠军 的顺序改，一次改一条，每改一条跑一次，前面改过的留着。
4 给我一张表：原来剩多少，每改一条以后剩多少。再加一行，最后那份名单从第一天放着不动剩多少，也扣费用。
```

Past results say nothing about the future. Not investment advice.
