"""Wrong rollouts. Every rollout that loses more than one budget unit gets a same-day postmortem with one question:
was it the algorithm, the model, or the harness? The answer decides where the fix goes:
  algorithm -> a new registry row (needs evidence, slow)
  model     -> a memory rule now, and a distillation sample for the local model later
  harness   -> a code guard or a scheduled check, so the same mistake cannot happen again (fast)"""
import datetime as dt, json
from pathlib import Path

TEMPLATE = """# 复盘 {task}（{date}）
结果：{pnl:+.2f}，超过一个预算单位 {unit}

## 发生了什么
{facts}

## 错在哪一层（只选一个）
- [{a}] 算法：参数、品种、仓位
- [{m}] 模型：判断或习惯错了 -> 写一条记忆规则（规则 / 为什么 / 下次怎么用），并进蒸馏样本
- [{h}] harness：缺一个守卫或检查 -> 写进代码或定时任务

## 改法
{fix}
"""


def write(task, pnl, unit, facts, layer, fix, out_dir="postmortems"):
    assert layer in ("algorithm", "model", "harness")
    out = Path(out_dir); out.mkdir(exist_ok=True)
    p = out / f"{dt.date.today().isoformat()}_{task}.md"
    p.write_text(TEMPLATE.format(task=task, date=dt.date.today().isoformat(), pnl=pnl, unit=unit, facts=facts, fix=fix,
                                 a="x" if layer == "algorithm" else " ", m="x" if layer == "model" else " ", h="x" if layer == "harness" else " "))
    return p
