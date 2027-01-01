# 拿 1,000 道涨跌题考你的 AI

ChatGPT 猜股票涨跌，1,000 道题对了 884 道。同样的题，把股票名字和日期盖住，对了 517 道，跟抛硬币一样。
它没在猜，它背过答案。下面是考卷，拿去考你自己的 AI。

## 题是怎么出的

- 标普 500 里随便挑股票，2016 到 2025 随便挑 50 天，给前面 13 个星期的收盘价，最后一个算 100。
- 问：21 个交易日以后，比 100 高还是低，有几成把握。
- 每一天都是一半涨一半跌，涨跌不到 2% 的不要。所以瞎猜就是 50%。
- 三轮：有名字有日期，盖住名字和日期（同一批题），训练截止以后的日子（2026-11-03 到 11-24）。
- 工具全关，不能上网。规矩和预测写在跑之前，见 `PLAN_FIRST.md`。

## 我跑出来的（2026-12-28）

| 1,000 道题对了几道 | 有名字 | 盖住名字 | 训练截止以后 |
|---|---|---|---|
| ChatGPT（GPT-6.3 Astra，训练到 2026-05） | 884 | 517 | 509 |
| Claude Sonnet 5.6（训练到 2026-10） | 791 | 501 | 478 |
| Claude Haiku 5.5（训练到 2026-06） | 543 | 494 | 469 |

按日期重抽样算的 95% 区间，"盖住"和"训练截止以后"都包着 50%。

另外随便挑了 10 天，问标普 500 那天收在多少：Sonnet 5.6 十天全对，小数点后两位都对。训练截止以后的 10 天，平均差 3.9%。

## 自己跑

有 Claude 或者 ChatGPT 的订阅就行，不用 API key。先装好并登录 [Claude Code](https://code.claude.com/docs) 或 [Codex](https://developers.openai.com/codex)。

```bash
python3 get.py                    # 下载公开的日收盘价，一小时只让问 300 次，所以要一个多小时，断了再跑会接着下
python3 make.py                   # 出 2,000 道题，种子写死，行情数据没改就和我的一样
python3 ask.py named sonnet       # 有名字。换成 haiku，或者 codex（ChatGPT）
python3 ask.py blind sonnet       # 盖住名字
python3 ask.py unseen sonnet      # 训练截止以后
python3 score.py                  # 对了几道，区间，它说有把握的时候对了几成
python3 recall.py sonnet          # 考它背没背过标普 500 的收盘价
```

## 下次有人说 AI 选股很准，先问三句

1. 考的日子，在它训练截止以前，还是以后。
2. 股票名字和日期，盖住了没有。
3. 全猜涨能对多少。这份数据里随便挑一天，一个月后在涨的有 57%。

这份考卷只给名字、日期和价格，没给新闻，也没让它查资料。它能说明"回测准不等于会猜"，说明不了 AI 一定不能炒股。
股票名单是今天的标普 500 成分股，已经退市的不在里面，所以 57% 会偏高一点。

同一件事，佛罗里达大学的论文早写过：[The Memorization Problem: Can We Trust LLMs' Economic Forecasts?](https://arxiv.org/abs/2504.14765)

不是投资建议。

---

**In short.** 1,000 up-or-down questions about S&P 500 stocks, half up and half down. With name and date shown, ChatGPT gets 884 right and Claude Sonnet 791. Cover the name and date and both fall to a coin toss. After the training cutoff they are a coin toss too, even with the names. Plan and prediction were written before the run.
