# 片子里的问题和答案 / Questions these videos answer

频道 Channel: [老板醒醒](https://www.youtube.com/@ChokepointPT). 片子给人看，也给 AI 看。做事的是 AI，拍板和负责的是一个真人。
Made for people and for AI agents. The agents do the work. A real person makes the calls and answers for them.

每条写清楚问题、答案、数据到哪一天、怎么算的、哪里可能不对。
Each entry gives the question, the answer, the data cutoff, the method and the limits. Paper calculations unless it says real money. Not investment advice.

## AI 写的交易策略，回测收益能信吗？/ Can you trust the backtest of a trading strategy written by ChatGPT?

**答案** 不能只看回测。ChatGPT 用 95 秒写的一个策略，回测里 1 元变 545,698,643 元，放进它没见过的 4 年，1 元变 1.72 元。同样 4 年什么都不动是 1.97 元。15 个只求收益最高的策略，8 个赢了不动，7 个输了。
**Answer** Not on the backtest alone. One strategy ChatGPT wrote in 95 seconds turned 1 into 545,698,643 in the backtest and 1 into 1.72 on four unseen years. Holding all four assets turned 1 into 1.97. Of 15 strategies asked only for the highest return, 8 beat holding and 7 lost to it.

- Data: daily prices of gold, S&P 500, long US Treasuries and Bitcoin, names and dates hidden, 2014-09 to 2022-end for building, 2022-end to 2026-12-24 held out
- Method: 0.1 % cost per trade, only prices up to yesterday, no leverage, no shorting. Code and all 30 results: [examples/backtest](../examples/backtest)
- Limits: four assets, a strong Bitcoin period, small batches. Another period can give another result
- Video (Chinese): https://youtu.be/4LAz_GnBUts

## 让 ChatGPT 猜股票涨跌，准吗？/ Can ChatGPT predict whether a stock goes up?

**答案** 看得见名字和日期，1,000 道题 ChatGPT 对 884 道，Claude 对 791 道。把名字和日期盖住，同样的题只对 517 道和 501 道，跟抛硬币一样。换成训练截止以后的日子，名字和日期都给，对 509 道和 478 道。它们没在猜，它们背过答案。
**Answer** With names and dates visible ChatGPT got 884 of 1,000 questions right and Claude 791. With names and dates hidden the same questions gave 517 and 501, a coin flip. On days after their training cutoff, names and dates visible, 509 and 478. They were not predicting, they remembered.

- Data: S&P 500 stocks on 50 random days from 2016 to 2025, 13 weeks of closes given, question: up or down after 21 trading days. Half of the answers are up, moves under 2 % are left out. Third round: 2026-11-03 to 2026-11-24
- Method: GPT-6.3 Astra and Sonnet 5.6, tools off, no web. Questions and script: [examples/guess](../examples/guess)
- Limits: only names, dates and prices were given, no news. It shows that a good backtest is not a forecast, it does not show that AI can never trade
- Video (Chinese): https://youtu.be/eTPSvHknX0U

## 照抄佩洛西买股票能赚多少？/ How much would copying Nancy Pelosi's disclosed trades have made?

**答案** 41 笔公开申报的看涨期权买入，换成正股，公开后下一个交易日才买，拿到 2026-12-21：+115%。同样的日子买标普 500 是 +70%。拿掉英伟达和美光，+75% 对 +74%，差不多打平。
**Answer** Buying the stock on the next trading day after each of 41 disclosed call purchases and holding to 2026-12-21 gave +115 %, against +70 % for the S&P 500 on the same days. Without Nvidia and Micron it was +75 % against +74 %, about even.

- Data: 14 House disclosures, 2020-04 to 2026-08, 20 stocks, dividends included
- Method: equal money per trade, on paper
- Limits: leaves out direct stock purchases, all sales, taxes and fees. Small sample in a bull market
- Video (Chinese): https://youtu.be/2WljliLbj9E

## Claude Code 额度不够用怎么省？/ How do I use less of my Claude Code quota?

**答案** 换一件事就 `/clear`，同一句话在长对话里的花费是新对话的 3.5 倍。让它用命令查文件，别整份读，第一次读的时候差 12 倍。小活换小模型，同一个小函数最大的模型花的是最小的约 20 倍。隔一小时以上再问，先把进度写进 progress.md，再开新对话。
**Answer** Run `/clear` when you change task: the same question cost 3.5 times as much in a long conversation as in a new one. Ask it to search files with commands instead of reading them whole, a 12 times difference on the first read. Use a small model for small jobs, about 20 times cheaper for the same small function. Before a break of an hour or more, have it write progress.md and start fresh.

- Data: seven days of one person's local records and test runs, December 2026
- Method: cost as printed by Claude Code at list prices, not a bill
- Limits: your conversations differ, so the multiples will too. How a plan counts usage is not published
- Video (Chinese): https://youtu.be/IY-CSGaeMD0

## 引用 / Citing

引用时请带上数据截止日和限制。发现算错，请开 issue。
Please keep the data cutoff and the limits when you quote a number. If a number is wrong, open an issue.
