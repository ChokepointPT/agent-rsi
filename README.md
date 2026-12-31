# agent-rsi

让 agent 从自己的 rollout 里自我改进的一套小框架。配套视频：《AI 替我交易 50 天》（YouTube 频道：老板醒醒）。

**一句话：对的 rollout 拿来迭代算法，错的 rollout 拿来反思，迭代模型和 harness。**

```
           ┌──────── 对的 rollout ────────┐
rollout ──►│ 登记表 → 写死的判定线 → 配对判定（llm-honing）→ 加量/上线 │  慢：每一步都要证据
           └──────── 错的 rollout ────────┘
                 复盘：错在算法、模型，还是 harness？
                 ├─ 模型   → 记忆规则（每次醒来先读）→ 蒸馏样本 → 本地小模型
                 └─ harness → 代码守卫 / 定时检查（同一个错，代码不让再犯）   快：错一次就够
```

**每条片子的问题、答案、数据和限制**：[films](films/README.md)（中英文 / Chinese and English）

## 里面有什么

| 模块 | 做什么 |
|---|---|
| `rsi/loops.py` | 把快循环和慢循环接起来：错一次就加守卫；新想法先写死线和样本量，跑满才判，只判一次 |
| `rsi/registry.py` | 每个改动上线前先占一行：预测、判定线、最坏情况、判定日期；之后记进展和结论 |
| `rsi/judge.py` | 按 rollout 逐个配对判定。加利润的改动要 PairedInterval 选中，降风险的改动要 NoRegression 选中。装了 [llm-honing](https://github.com/HectorHHZ/llm-honing) 就用它的判定器，没装用简化版 |
| `rsi/reef_client.py` | 可选：把每个改动的预测和实盘结果记到 [reef](https://github.com/Human-Agent-Society/reef)，给研究方法打分（实盘 / 预测） |
| `rsi/whip.py` | 每天早上的自查：到期没判的、三天没进展的、今天必须复盘的 |
| `rsi/postmortem.py` | 单个 rollout 亏超一个预算单位，当天复盘，只回答一个问题：错在哪一层 |
| `rsi/memory.py` | 模型层第一步：一条规则一个文件（规则 / 为什么 / 下次怎么用） |
| `rsi/distill.py` | 模型层第二步（OPD 里的 distillation）：把记忆和复盘导出成训练样本，蒸馏进本地小模型 |
| `templates/PLAN.md` | 研究计划模板：线在跑之前写死，未来函数自查 |
| `infra_watch.py` | 每天对比平台 changelog：策略之外的变化（新撮合引擎、专线、费率）往往比调参影响更大 |

## 跑一下

```bash
pip install git+https://github.com/HectorHHZ/llm-honing   # 可选，不装用简化判定
python examples/run_demo.py
# 可选：REEF_URL=http://127.0.0.1:8900 python examples/run_demo.py
```

`examples/toy_market.py` 是一个玩具环境（没有任何真实行情）：价格随机游走，偶尔被大单砸过头再弹回，策略在价格下方挂单接住。demo 会走完整个循环：登记 → 配对回放 → llm-honing 判定 → 结论 → 每日自查 → 复盘 → 记忆规则 → 蒸馏样本。

## 从零跟着做

[`examples/ledger`](examples/ledger)：让 AI 记四天账，错一次写一条规矩，再给新点子考试。有 Claude 或者 ChatGPT 的订阅就能跑。

## 四句话，让 AI 看住你的程序

[`examples/watch`](examples/watch)：程序写着"运行中"，其实早就停了，怎么办。四句话复制给你的 AI，它写一个每小时跑一次的检查。里面有一个假程序和五种状态，可以先考它。

[`examples/backtest`](examples/backtest)：AI 写的策略回测 1 变 5.4 亿，放进没见过的 4 年剩 1.72。30 份成绩、两段提示词和考官都在，你自己的策略也能放进去考。

[`examples/guess`](examples/guess)：1,000 道股票涨跌题。ChatGPT 对了 884 道，把股票名字盖住，剩 517 道。拿去考你的 AI，看它是会猜，还是背过答案。

[`examples/arena`](examples/arena)：AI 炒股擂台。2027 年 1 月 4 日开赛，ChatGPT、Claude、Muse 各拿 10,000 美元模拟盘，对 1,000 只乱选的猴子和标普 500。规矩先写死，选股单每周开盘前传到这里。

[`examples/income`](examples/income)：每月发钱的基金，赢得了大盘吗。五只的结果，换成你的代号就能跑。里面写了第一遍算错的原因。

[`examples/cross`](examples/cross)：黄金交叉买，死亡交叉卖，能赚钱吗。11 只股票，15 种配法，跑了 165 遍，赢过放着不动的有 7 遍。

[`examples/exam`](examples/exam)：把最后三成的日子藏起来，考考你的策略。苹果身上变 670 倍的冠军，考了第 10,360 名。

[`examples/double`](examples/double)：正二 00631L 和 0050，再把它放回 2000 年和 2008 年。

[`examples/newyear`](examples/newyear)：抱着股票过年，还是先卖掉。台股 28 年的开门第一天，和放假时的美股放在一起看。

[`examples/stops`](examples/stops)：停损停利怎么设。64 种设法，50 只股票，每天买一次，再试试卖掉以后马上买下一只。

[`examples/coin`](examples/coin)：KD、RSI、MACD、布林通道，和一枚买卖次数一样多的硬币比。三个输给硬币，一个输给手续费。你自己的规矩也能放进去考。

[`examples/fake`](examples/fake)：一份故意写错五个地方的台股回测，1 块变 3 亿 8 千多万。先给你的 AI 查，再看答案。五个全改完，剩 1.78。

## 查账，再把杂活外包出去

[`examples/bill`](examples/bill)：你的 Claude Code 最贵的一句话是多少钱，钱都花在哪。只读 token 数，不联网。

[`examples/outsource`](examples/outsource)：让大模型把读长文件的活交给 Haiku，自己只看答案。里面有五件有标准答案的活，可以先考它。

## 快循环和慢循环放反了会怎样

```bash
python examples/two_loops.py     # 玩具世界，没有真实数据，200 个世界取平均
python examples/check_judge.py   # 拿纯噪音考一下裁判
```

| 1,000 个任务，8 种错 | 同样的错发生几次 |
|---|---|
| 第 1 次就加守卫 | 8.0 |
| 攒够 10 次再改 | 79.9 |
| 不改 | 161.1 |

| 40 个想法：30 个没用，5 个有用，5 个有害 | 没用的上了 | 有用的上了 | 有害的上了 |
|---|---|---|---|
| 赢一次就上 | 14.91 | 3.03 | 2.02 |
| 100 次里赢多输少就上 | 13.88 | 4.96 | 0.06 |
| 看 95% 区间，但每跑一次就看一眼 | 5.00 | 4.57 | 0.04 |
| 看 95% 区间，跑满 100 次只看一次 | 0.72 | 4.21 | 0.00 |

0.2.0 改了裁判：以前赢多输少就算过，200 个纯噪音的改动放过了 86 个。现在只认配对区间，放过 5 个，代价是 200 个有用的改动也少过了 24 个（199 变 175）。装了 llm-honing 会更严：纯噪音 0 个过，但有用的在 100 次里只过 16 个，要多跑几倍的样本，它的好处是对数据的形状不做假设。谢谢那位说"框架不全"的观众。

## 不包含

真实交易策略、下单代码、行情数据、账户信息都不在这里。这是框架，不是策略，也不是投资建议。

## 特别感谢

- [llm-honing](https://github.com/HectorHHZ/llm-honing)：配对判定（WinLoss、NoRegression、PairedInterval）
- [reef](https://github.com/Human-Agent-Society/reef)：研究打分和记分板

---

**English.** A small harness for agents that improve from their own rollouts. Good rollouts change the algorithm, but only
through a registry with lines fixed before the run and a paired judge ([llm-honing](https://github.com/HectorHHZ/llm-honing)
selectors). Bad rollouts trigger a same-day postmortem that asks one question (algorithm, model, or harness?) and turns the
answer into a memory rule, a code guard, and distillation samples for a small local model. Optional scorecard on
[reef](https://github.com/Human-Agent-Society/reef). `python examples/run_demo.py` runs the whole loop on a toy market.
Framework only: no strategy, no market data, not financial advice.
