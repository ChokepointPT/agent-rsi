"""Daily self-check (the "whip"). Reads the registry and the rollout log, writes memos/YYYY-MM-DD.md: overdue verdicts,
rows with no progress for 3 days, losses that need a postmortem today. The agent reads this memo first every morning."""
import datetime as dt, json
from pathlib import Path


def write_memo(registry, rollouts, loss_unit, out_dir="memos", today=None):
    today = today or dt.date.today().isoformat(); out = Path(out_dir); out.mkdir(exist_ok=True)
    lines = [f"# 自查 {today}", ""]
    od = registry.overdue(today)
    lines += ["## 到期没判"] + ([f"- {r['id']}: {r['change']}（线：{r['gate']}）" for r in od] or ["- 没有"]) + [""]
    stale = [r for r in registry.rows if r["verdict"] is None and (not r["progress"] or r["progress"][-1]["at"][:10] < (dt.date.fromisoformat(today) - dt.timedelta(days=3)).isoformat())]
    lines += ["## 三天没进展"] + ([f"- {r['id']}" for r in stale] or ["- 没有"]) + [""]
    big = [x for x in rollouts if x["pnl"] < -loss_unit]
    lines += [f"## 单个 rollout 亏超一个预算单位（{loss_unit}），今天必须复盘"] + ([f"- {x['task']}: {x['pnl']:+.2f}" for x in big] or ["- 没有"])
    p = out / f"{today}.md"; p.write_text("\n".join(lines) + "\n"); return p, big
