# 让 AI 同一个错不犯第二次（跟着做）

有 Claude 或者 ChatGPT 的订阅就行，不用 API key。先装好并登录 [Claude Code](https://code.claude.com/docs) 或 [Codex](https://developers.openai.com/codex)。

```bash
python3 loop.py claude         # 用 ChatGPT 订阅的写 codex
cat rules.md                   # 它这四天学会的规矩
python3 loop.py claude --off   # 同样四天，什么都不记，对比用（会清空 rules.md）
python3 idea.py claude short   # 新点子考试：把规矩压成一句话
python3 idea.py claude small   # 新点子考试：换便宜的小模型
```

跑完 `--off` 再考试的话，先重跑一次第一行，因为考试要用 `rules.md`。

账单全是编的。换成自己的事，改 `bills/`（一天一个文件，一行一笔）和 `answers/`（你要的答案，行数一样），再改 `loop.py` 里的 `KINDS`。你的账单会发给你用的那个 AI，别放卡号。

## 我跑出来的（2026-12-27，每种三遍）

| 每天 10 笔里错几笔 | 第 1 天 | 第 2 天 | 第 3 天 | 第 4 天 |
|---|---|---|---|---|
| Claude，记规矩 | 4 3 4 | 2 3 2 | 1 1 1 | 0 0 0 |
| Codex，记规矩 | 4 4 4 | 2 2 3 | 1 1 1 | 0 0 0 |
| Claude，不记 | 4 4 4 | 6 6 6 | 6 6 6 | 6 7 7 |
| Codex，不记 | 4 4 4 | 6 6 6 | 7 7 6 | 6 7 6 |

每次考试用一份单独学出来的 `rules.md`，30 笔新账，错得不比原来多才上。

| 新点子 | 原来错 → 新的错 | 结论 |
|---|---|---|
| 规矩压成一句话，Claude 四份 | 1→4，1→4，1→1，2→2 | 两份不上，两份打平 |
| 规矩压成一句话，Codex 三份 | 0→7，0→8，0→13 | 三份都不上 |
| 换小模型 Haiku，Claude 三份 | 1→1，1→1，1→1 | 都没变差 |

最离谱的一份压成了"按顺序归为工作、吃饭、孩子、学习、孩子、工作、孩子"，店名全丢了，错 8 笔。

坑：规矩写窄了没用。Codex 有一遍写成"STARBUCKS #1123 归工作"，第二天换了家店又错。`rules.md` 自己要看一眼。

样本小，你跑出来的数会有出入。
