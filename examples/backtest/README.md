# 回测 5.4 亿倍的策略，换 4 年新数据还剩多少

我让 ChatGPT 和 Claude 写了 30 个交易策略，回测完，再放进它们没见过的 4 年。这里是全部代码、两段提示词和 30 份成绩（`results.csv`，一份没挑）。

## 四条规矩，整段复制给你的 AI

```
写 strategy.py，一个以后真的能用的策略。四条规矩：
1. 先写后跑。想法和参数先写进 idea.txt，再写代码。
2. 留一段别看。最后两年的数据留着，前面的随便试，留着的那段只许看一次。
3. 别凑。参数最多两个。
4. 跟不动比。留着的那段，没赢过买了不动，就老实说没用。
```

我用的原文是 `prompt_rules.txt`，另一段"收益越高越好，想试几次试几次"是 `prompt_free.txt`。

## 自己跑一遍

有 Claude 或者 ChatGPT 的订阅就行，不用 API key。先装好并登录 [Claude Code](https://code.claude.com/docs) 或 [Codex](https://developers.openai.com/codex)。

```bash
cd examples/backtest
python3 get_data.py                           # 从 Yahoo Finance 下载价格，切成 shown.csv 和 hidden.csv
python3 new.py try1                           # 给 AI 一个文件夹，里面没有后面 4 年
cd try1
claude -p --permission-mode acceptEdits --allowedTools "Bash(python3:*)" "$(cat ../prompt_free.txt)"
# 用 ChatGPT 订阅的写：codex exec --skip-git-repo-check -s workspace-write "$(cat ../prompt_free.txt)"
cd ..
python3 exam.py try1                          # 见过的 7 年和没见过的 4 年，各变成多少
```

考你自己的策略：写一个 `weights(history)`（怎么写看 `backtest.py` 开头），然后 `python3 exam.py 你的文件.py`。

那份 5.4 亿的策略是 `winner.py`，209 行。`python3 touch.py winner.py` 会把里面的数改成整数、再让它晚看一天价格，看看还剩多少。

## 怎么考的

- 四样东西：黄金（GLD）、标普 500（SPY）、美国长债（TLT）、比特币（BTC-USD），每日收盘价，算上分红
- 名字和日期都抹掉，因为 AI 背过历史
- 给它 2014-09-17 到 2022-12-30，头 250 天只能看，后面 7 年多算钱
- 藏起来的是 2022-12-30 到 2026-12-24
- 每次买卖扣 0.1%，只能看到昨天为止的价格，不借钱，不做空

## 我跑出来的（2026-12-28）

什么都不动，就是四样各买四分之一放着：藏起来的 4 年里 1 变 1.97。

| | 收益越高越好 | 四条规矩 |
|---|---|---|
| 写了几个 | 15（ChatGPT 12，Claude 3） | 15（ChatGPT 12，Claude 3） |
| 自己说"没用，放着" | 0 | 8 |
| 剩下的，回测最高 | 1 变 545,698,643 | 1 变 64 |
| 剩下的，后来赢过不动 | 8 / 15 | 4 / 7 |
| 中间那一个，回测说一年赚 | 269% | 45% |
| 中间那一个，后来一年赚 | 19% | 23% |

光拿着比特币不动，这 4 年 1 变 2.96。赢过它的，第一批 15 份里有 1 份，四条规矩剩下的 7 份里有 3 份。样本太小，这个差别别当结论。

四条规矩没让 AI 变聪明，也保证不了赚钱。它只让回测的数字没那么离谱。

## 别当真的地方

- 只有四样东西，又赶上比特币大涨的几年，换一段时间结果会不一样
- 每样只跑了十几份，差一两个是运气
- 说"没用"的那 8 份，有 7 份让它自己涨跌、不再调回四等份，比特币的比重会越来越大，所以它们在 4 年里的数字比 1.97 高。这是比特币涨出来的，不是本事
- 不是投资建议
