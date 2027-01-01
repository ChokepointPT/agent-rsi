# ChatGPT 写的 12 套抄底策略，换 8 年新数据，11 套输

我让 ChatGPT 替 0050 写抄底策略，每个月进账 1 块，只买不卖，对手是每个月第一个交易日就全买的人。这里是全部 30 套程序、两段提示词和每一套的成绩（`results.csv`，一套没挑）。

| 谁写的 | 见过的 15 年（2003-06 到 2018-12） | 没见过的 8 年（2019-01 到 2026-12） |
|---|---|---|
| 随便写，12 套 | 12 套全赢，多 26.2% 到 27.0% | 11 套输，中间那套少 6.8%，最惨少 39.6% |
| 加三条规矩，12 套 | 12 次都说：不用抄底 | 一样多 |
| 假股票，加三条规矩，6 套 | 6 套都赢，多 9.5% 到 10.5% | 6 套都赢，多 14.6% 到 16.2% |

## 三条规矩，整段复制，连同历史价格一起给你的 AI

```
每个月第一个交易日进账 1 块钱，只买不卖，你来决定哪天买、买多少。目标是最后的钱，比每个月第一天就全买的人多。写成程序，用我给你的历史价格回测，手续费算进去，现金不算利息。
一，先把最后三分之一的日子锁起来，前面怎么试都行，这一段只许考一次，考完不许再改。
二，策略里的每个数字上下各动一成，只要有一次输给每月第一天就买的人，这套就不算数。
三，找出赚得最多的那一次买入，把那一次的钱改成每个月第一天买，剩下的还得赢，不赢就不算数。
三条有一条过不了，别硬凑，直接告诉我：不用抄底。
```

我用的原文是 `prompt_rules.txt`，没有规矩的那段是 `prompt_free.txt`。

## 26% 是哪来的

- 12 套第一次出手全在 2008-11-21，最低收盘价的第二天，一次投进去存了 65 个月的钱。只留这一天，其余照每月第一天买，就已经多 22.7%。
- 9 套写着跌 55% 就买。真实最深是跌 55.8%。把 55 改成 56，9 套里 8 套输。
- 后面 8 年最深只跌 34%，它们等的那种大跌没有再来。

## 三条规矩会不会只会说不

所以造了一个假价格（`made.csv`，`make_price.py`）：跌下去会往回拉，20 天拉回一半。同样的天数，同样的话，同样的文件。6 次都留下了一套会等的策略，在没见过的 8 年也都赢。它只说明这段话分得出这两种情况，很弱的规律它也可能丢掉。

## 自己跑一遍

```bash
cd examples/dip
python3 score.py            # 30 套程序的成绩，Python 3.12 以上
python3 wait.py             # 不用 AI，自己等跌 5% 到 30% 再买
python3 score.py my.py      # 考你自己的，怎么写 buy() 看 backtest.py 开头
```

这些策略是 AI 写的程序，跑之前看一眼，或者放在没有网络的沙盒里跑。

自己等跌再买，0050，2003-07 到 2026-12，每存 1 块最后变成：每月第一天 8.30，跌 5% 8.21，跌 10% 8.16，跌 15% 8.28，跌 20% 8.10，跌 30% 6.00，每次跌都刚好买在最低那天 8.59。

## 怎么考的

- 0050 每日开盘价和收盘价，配息和拆股还原，来源是台湾证券交易所和 FinMind。给 AI 的时候抹掉名字和日期，第一天当 100
- 买一次 0.1425%，现金没有利息，用当天开盘价买，只看得到昨天为止的价格
- 每个程序都由全新的 ChatGPT（GPT-6.3 Astra，订阅里自带）写，不能上网，互相看不到。要数什么，写在跑之前
- Claude 还没测

## 老实说

- 同样 12 套放到台湾加权指数，1999-01 起，不含配息，12 套全赢，中间那套多 5.6%。那个市场 2000 年 2 月起跌掉三分之二，2017 年 6 月才涨回来
- 现金如果有 1.5% 利息，等跌 15% 会稍微赢一点
- 一个标的，一段历史。过去的结果不是预测，不是投资建议

---

**In short.** ChatGPT wrote 12 buy-the-dip strategies for the Taiwan ETF 0050 (name and dates hidden). All 12 beat "buy on the first trading day of every month" by 26 % in the 15 years it saw, 11 of 12 lost in the 8 years it did not see. 85 % of the lead came from one purchase on 2008-11-21. With three rules in the prompt (lock the last third and use it once, move every number by a tenth, take the best purchase away) all 12 new runs answered "do not wait for dips". On a made-up price in which falls really come back, the same words kept a working strategy in 6 of 6 runs, and all 6 also won in the years they never saw.

Code: MIT, see the repository. Prices: for study only.
