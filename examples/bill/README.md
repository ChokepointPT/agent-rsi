# 查账：我的 Claude Code 最贵的一句话，多少钱

```bash
python3 bill.py                            # 最近 14 天
python3 bill.py 30                         # 最近 30 天
python3 bill.py 2026-12-15 2026-12-28      # 从哪天到哪天，两头都算
```

它只读 `~/.claude/projects` 里的 token 数，不读你聊了什么，不打印，不联网，不用装别的东西。

我自己的两周：

```
35,187 answers in 14 days, $4,298.10 at list prices

  writing the memory     $  1,840.85   43%
  rereading the memory   $  1,561.23   36%
  writing the answer     $    892.80   21%
  new input              $      3.22    0%

  claude-opus-5-6        $  2,608.65   18,494 answers   14.11 cents each
  claude-fable-5-2       $    924.90    4,449 answers   20.79 cents each
  claude-opus-5-5        $    737.95    7,506 answers    9.83 cents each
  claude-sonnet-5-5      $     15.43      591 answers    2.61 cents each
  claude-haiku-5-5       $      5.89    3,814 answers    0.15 cents each
  claude-sonnet-5-6      $      5.28      333 answers    1.59 cents each

  Coming back after more than an hour: 291 times, $412.05 on top, because the whole chat had to be written into the memory again

  Your most expensive answer: $13.35 on 2026-12-23 18:43, claude-fable-5-2
  851,556 tokens of chat behind it, 636 tokens written
  136 minutes after the one before

  not counted, no price in prices.json: {'<synthetic>': 108}
```

怎么看：

- **writing the memory**：把聊天记录写进缓存。聊得越长越贵，走开一个多小时再回来，要整个重写一遍。
- **rereading the memory**：每说一句，都把前面的重看一遍。
- **writing the answer**：真正写出来的字。

最贵的一句通常是同一个原因：很长的聊天，走开很久，回来只问一句。走开之前让它把进度写进一个文件，回来开新的，让它读那个文件。

几件要说清楚的事：

- 包月不是这么收钱的。标价只是一把尺子，看的是哪个习惯最费。
- 同一次回答在记录里会写好几行，续开的对话还会再抄一遍，这里只算一次。
- 记录大约留一个月，更早的 Claude Code 会自己删掉。
- 价格在 `prices.json`，2026-12-28 从[官方价格页](https://platform.claude.com/docs/en/about-claude/pricing)抄的，改价了自己改。Haiku 5.5 用的是 10 万 token 以内的价。
- 联网搜索的次数费没有算。

---

**In short.** What your Claude Code sessions would cost at the public API prices, where it goes, and which single answer was the most expensive. Reads only token counts from the local transcripts, no network.
