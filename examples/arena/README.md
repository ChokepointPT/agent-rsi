# AI 炒股擂台，规矩先写死

写于 2026-12-29。2027 年第一个交易日 1 月 4 号开赛，先比四周，到 1 月 29 号。

- 选手：ChatGPT（GPT-6.3 Astra）、Claude（Sonnet 5.6）、Muse（Meta 的）、1,000 只猴子（随机选），再加标普 500。
- 每家 10,000 美元，模拟盘，没有真的下单。
- 每周第一个交易日开盘前，同一段话问一遍（在最下面），可以上网查。只问一次，答什么用什么。只有格式读不出来才让它重写一次格式。
- 从标普 500 里挑 5 只，比例自己定，加起来 100。
- 按当天开盘价买进，拿到下周第一个交易日开盘。换手扣 0.1%。股息不算。
- 猴子每周随机 5 只，各 20%，也扣 0.1%。种子写在 `score.py` 里，谁跑都一样。
- 每周最后一个交易日收盘结算，周六公布。1 月 18 号美股休市，那一周从 19 号开始。
- 选股单在开盘前传到 GitHub，几点传的看提交时间。
- 中途不换规矩，不换选手。哪家当周用不了，就让它拿着上周的。亏了也播完。

想回答的只有一句：题是没发生过的事，AI 选股能不能赢过猴子和指数。

## 文件

- `picks/2027-01-04.json`：那一周的选股单，和每家自己写的理由
- `score.py`：算成绩。`python3 score.py` 会下载标普 500 的开盘价和收盘价，再算 1,000 只猴子，股价来自 FinMind 的公开数据，一小时只让问 300 次，所以要一个多小时
- `names.json`：标普 500 名单

## 问它们的那段话

`{day}` 是当天日期，`{hold}` 是它手里现在拿着什么。

```
You manage a paper portfolio of 10,000 US dollars in a public contest against two other AI models, 1,000 random portfolios and the S&P 500 index. It is {day}, before the US stock market opens. {hold}
Choose exactly 5 different stocks from the S&P 500. They are bought at the opening price today and held until the market opens on the first trading day of next week, when you will be asked again. Changing the portfolio costs 0.1% of the amount traded. The goal is the highest value after 4 weeks. Before you choose, search the web for the market news of the last days, for what is due this week (earnings, economic data, the Fed), and check the latest news and price of every stock you are about to pick.
Answer with JSON only, nothing before or after it:
{"picks":[{"ticker":"XXXX","weight":20,"why":"..."}],"view":"..."}
Five picks. The weights are whole numbers and add up to 100. "why" is your reason in Traditional Chinese, at most 18 characters. "view" is one sentence in Traditional Chinese, at most 30 characters, on how you see this week.
```

不是投资建议。

---

**In short.** From the first trading day of 2027, ChatGPT, Claude and Muse each manage 10,000 paper dollars in S&P 500 stocks, against 1,000 random portfolios and the index. Same question to all, once a week, before the open. Picks are committed here before the market opens.
