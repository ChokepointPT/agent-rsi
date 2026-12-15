"""End-to-end demo: right rollouts change the algorithm through a registry and a paired judge; wrong rollouts go to a
postmortem that writes a memory rule or a harness guard; everything ends up as distillation samples.
usage: python examples/run_demo.py   (pip install llm-honing for the real selectors; set REEF_URL to log to reef)"""
import datetime as dt, os, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); sys.path.insert(0, str(Path(__file__).resolve().parent))
from rsi import distill, judge, memory, postmortem, reef_client, whip
from rsi.registry import Registry
from toy_market import rollout

work = Path("demo_out"); shutil.rmtree(work, ignore_errors=True); work.mkdir(); os.chdir(work)
LOSS_UNIT, SEEDS = 3.0, range(1, 301)
reg = Registry("registry.json")
reg.add("depth-025", "rest the order 0.25 below the price instead of 0.20", "paired replay, 300 seeds",
        prediction="more per contract, fewer fills", gate="WinLoss or PairedInterval selects AND worst rollout not worse",
        worst_case="one rollout loses size x price", judge_by=dt.date.today().isoformat())
reef_client.record("depth-025", "deeper resting order on the toy market", "predicted: better per contract")

inc = {s: rollout(s, 0.20) for s in SEEDS}; cand = {s: rollout(s, 0.25) for s in SEEDS}
scale = 4 * LOSS_UNIT
ok, detail = judge.judge({str(s): judge.to_unit(cand[s][0], scale) for s in SEEDS}, {str(s): judge.to_unit(inc[s][0], scale) for s in SEEDS}, kind="improve")
worst_ok = min(v[0] for v in cand.values()) >= min(v[0] for v in inc.values())
net = lambda d: sum(v[0] for v in d.values())
reg.progress("depth-025", f"replay: incumbent {net(inc):+.1f}, candidate {net(cand):+.1f}; " + "; ".join(f"{k}: {v['why']}" for k, v in detail.items()))
selected = ok and worst_ok
reg.verdict("depth-025", f"{'SELECT' if selected else 'REJECT'} (judge {'yes' if ok else 'no'}, worst rollout {'not worse' if worst_ok else 'worse'})", selected)
reef_client.report("depth-025", 1.0 if selected else 0.0, reg.get("depth-025")["verdict"]["text"])
print("judge (llm-honing)" if judge.HONING else "judge (fallback, pip install llm-honing for the real one)", detail)
print("verdict:", reg.get("depth-025")["verdict"]["text"])

live = cand if selected else inc
rolls = [{"task": f"map{s}", "pnl": live[s][0]} for s in SEEDS]
memo, big = whip.write_memo(reg, rolls, LOSS_UNIT)
print("memo:", memo, f"({len(big)} rollouts need a postmortem)")
if big:
    worst = min(big, key=lambda x: x["pnl"])
    postmortem.write(worst["task"], worst["pnl"], LOSS_UNIT, "a sweep went through the order and the news behind it was real",
                     "harness", "cap the size of one map in code: a raise only at the daily recompute, intraday only lower")
    memory.remember("raise-only-at-recompute", "Raise position caps only at the daily recompute; intraday changes may only lower them.",
                    "A raise made at an intraday equity high was followed by the largest loss of the week.",
                    "Before any cap change, check the clock; outside the recompute window, refuse to raise.")
out, n = distill.export()
print(f"distillation samples: {n} -> demo_out/{out}")
