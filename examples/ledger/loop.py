"""The fast loop in one file. A mistake today is a rule tonight, and the rule is read first tomorrow.

  python3 loop.py claude          with a Claude subscription (Claude Code)
  python3 loop.py codex           with a ChatGPT subscription (Codex)
  python3 loop.py claude --off    the same four days, nothing is written down

bills/1.txt to 4.txt are the days, answers/ is what you say it should have been, rules.md is what it learned."""
import re, subprocess, sys
from pathlib import Path

WHO, OFF = (sys.argv + ["claude"])[1], "--off" in sys.argv
CMD = {"claude": ["claude", "-p", "--model", "sonnet", "--setting-sources", "project"], "codex": ["codex", "exec", "--skip-git-repo-check", "-s", "read-only"]}[WHO]
RULES = Path("rules.md")
KINDS = "吃饭 交通 房租 孩子 工作 学习 医疗 购物"


def ask(text):
    return subprocess.run(CMD + [text], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.strip()


RULES.write_text("")
for day in sorted(Path("bills").glob("*.txt")):
    bills, right = day.read_text().split("\n")[:-1], Path("answers", day.name).read_text().split()
    out = ask(f"你帮我记账。先看我的规矩：\n{RULES.read_text() or '（还没有）'}\n\n每一笔归成一类，只能选：{KINDS}。\n"
              "一行一笔，写成：序号 类别。别的什么都不要写。\n\n" + "\n".join(f"{i}. {b}" for i, b in enumerate(bills, 1)))
    got = {int(m[1]): m[2] for m in re.finditer(r"(\d+)[.、 ]+(\S+)", out)}
    wrong = [(b, g, r) for b, g, r in ((b, got.get(i, '没写'), r) for i, (b, r) in enumerate(zip(bills, right), 1)) if g != r]
    print(f"第 {day.stem} 天　错 {len(wrong)}　" + "　".join(f"{b.rsplit(' ', 1)[0]} {g}→{r}" for b, g, r in wrong), flush=True)
    if wrong and not OFF:
        new = ask("这几笔你归错了，左边是账单，右边是我要的类别。每一笔写成一句规矩，一行一句，只说这一种商家，不要推广到别的，别的什么都不要写。\n"
                  + "\n".join(f"{b} → {r}" for b, _, r in wrong))
        RULES.write_text(RULES.read_text() + new + "\n")
