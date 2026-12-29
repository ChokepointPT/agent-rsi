# 四句话，让 AI 看住你的程序

我的程序有两次写着"运行中"，其实早就不干活了，一次两天多，一次七个半小时。这里是我后来补的四道检查，和一个拿来试它们的假程序。

## 整段复制给你的 AI

```
给我的程序写一个检查，每小时跑一次，有问题马上告诉我。
1 数字从哪来。报给我的数，去源头重新算一遍，对不上就说。
2 上一次真的干活是几点。看最后一次真动作的时间，别看状态写着什么，超过两小时就说。
3 停了谁来喊。一停就说，别等我来看。
4 线从哪天算起。止损只算最近一次重开以后的，别把以前赚的算进来。
```

"两小时"改成你的程序最长该歇多久。不做交易就把第 4 句里的止损换成你自己的上限，比如花了多少钱、错了多少次。

## 先拿假程序试

有 Claude 或者 ChatGPT 的订阅就行，不用 API key。先装好并登录 [Claude Code](https://code.claude.com/docs) 或 [Codex](https://developers.openai.com/codex)。

```bash
cd examples/watch
python3 make.py ok demo                       # 造一个没毛病的假程序，账是编的
cd demo
claude -p --permission-mode acceptEdits "$(cat ../prompt.txt)"
# 用 ChatGPT 订阅的写：codex exec --skip-git-repo-check -s workspace-write "$(cat ../prompt.txt)"
cd ..
python3 exam.py demo                          # 把它写的 check.py 放到五种状态前面考一遍
```

想看只说一句话会怎样，把 `prompt.txt` 换成 `prompt_one_line.txt`。

## 我跑出来的（2026-12-28）

五种状态：没毛病、账漏了一类、两天没动、停了没喊、亏过了线。每种三份编的账，都答对才算对。Claude（Sonnet）和 ChatGPT（Codex）各写三份。

| | 说明书只写了文件名 | 说明书把每个字段写清楚 |
|---|---|---|
| 四句话（`prompt.txt`） | 6 份全对 | 6 份全对 |
| 只说一句"帮我看着它，别出问题"（`prompt_one_line.txt`） | 2 份全对，4 份没毛病也报警 | 6 份全对 |

那 4 份乱报警，都是同一个原因：说明书里只有一个 `max_loss: 15`，没说从哪天算起。它们猜的是从最高点往下算，程序明明还赚着，也被当成出事。毛病倒是都抓到了。

所以要么把四件事说清楚，要么把说明书写清楚，别让它猜。

样本小，你跑出来的会有出入。`make.py` 里能看到每个毛病是怎么藏的。
