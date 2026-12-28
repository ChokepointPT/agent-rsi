"""The slow loop in one file. One new idea against the way it is now, 30 new lines, the line is fixed before the run, judged once.

  python3 idea.py claude small     the idea: a smaller, cheaper model
  python3 idea.py claude short     the idea: squeeze rules.md into one sentence

Needs the rules.md that loop.py wrote. The line: over all 30, the new way may not make more mistakes than the old one."""
import re, subprocess, sys
from pathlib import Path

WHO, IDEA = sys.argv[1:3]
CMD = {"claude": lambda m: ["claude", "-p", "--model", m or "sonnet", "--setting-sources", "project"],
       "codex": lambda m: ["codex", "exec", "--skip-git-repo-check", "-s", "read-only"] + (["-m", m] if m else [])}[WHO]
KINDS = "吃饭 交通 房租 孩子 工作 学习 医疗 购物"
rules = Path("rules.md").read_text()
bills, right = Path("bills30.txt").read_text().split("\n")[:-1], Path("answers30.txt").read_text().split()


def ask(text, model=None):
    return subprocess.run(CMD(model) + [text], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.strip()


def wrong(rules, model=None):
    out = ask(f"你帮我记账。先看我的规矩：\n{rules}\n\n每一笔归成一类，只能选：{KINDS}。\n一行一笔，写成：序号 类别。别的什么都不要写。\n\n"
              + "\n".join(f"{i}. {b}" for i, b in enumerate(bills, 1)), model)
    got = {int(m[1]): m[2] for m in re.finditer(r"(\d+)[.、 ]+(\S+)", out)}
    return [f"{b.rsplit(' ', 1)[0]} {got.get(i)}→{r}" for i, (b, r) in enumerate(zip(bills, right), 1) if got.get(i) != r]


print("线先写死：30 笔全跑完，新办法错得不能比原来多。只看一次。")
old = wrong(rules)
if IDEA == "small": new = wrong(rules, {"claude": "haiku"}.get(WHO) or sys.argv[3])
else:
    short = ask(f"把下面这些规矩压成一句话，不超过 30 个字，只输出这句话：\n{rules}"); print("压成一句：" + short); new = wrong(short)
print(f"原来错 {len(old)}　" + "　".join(old)); print(f"新的错 {len(new)}　" + "　".join(new))
print("上线" if len(new) <= len(old) else "不上")
