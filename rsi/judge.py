"""Paired judge. Each task (one rollout: a map, a game, an episode) is scored for the candidate and the incumbent on the
same task. A change that should earn more must be selected by PairedInterval; a change that should cut risk must be
selected by NoRegression. Until 0.2.0 WinLoss alone was enough with a margin of 0. That line was too soft: on pure noise it let 86 of 200
useless changes through (examples/check_judge.py). Win and loss counts are still reported, they no longer decide. Uses llm-honing's selectors when installed, a small fallback otherwise.
https://github.com/HectorHHZ/llm-honing"""
import random, statistics

try:
    import typing
    import honing.core as hc
    from honing.release.selectors import NoRegressionSelector, PairedIntervalSelector, WinLossSelector
    HONING = True
except ImportError:
    HONING = False


def to_unit(pnl, scale):
    """Map a rollout result to [0, 1] (0.5 = break even) so every selector's bounds hold."""
    return min(1.0, max(0.0, 0.5 + pnl / (2 * scale)))


def _fallback(cand, inc, max_regression):
    d = [c - i for c, i in zip(cand, inc)]
    wins, losses = sum(x > 0 for x in d), sum(x < 0 for x in d)
    rng = random.Random(0); boots = sorted(statistics.fmean(rng.choices(d, k=len(d))) for _ in range(2000))
    low, high, mean = boots[50], boots[1949], statistics.fmean(d)
    return {"win_loss": {"select": wins > losses, "why": f"{wins} wins, {losses} losses"},
            "no_regression": {"select": -mean <= max_regression, "why": f"mean change {mean:+.4f}"},
            "paired_interval": {"select": low > 0, "why": f"95% interval [{low:+.4f}, {high:+.4f}] (bootstrap fallback)"}}


def judge(cand_by_task, inc_by_task, kind="improve", max_regression=0.01):
    """cand_by_task / inc_by_task: {task_id: score in [0, 1]}. kind: 'improve' or 'cut_risk'. Returns (selected, details)."""
    ids = tuple(sorted(set(cand_by_task) | set(inc_by_task)))
    cand = tuple(cand_by_task.get(t, 0.5) for t in ids); inc = tuple(inc_by_task.get(t, 0.5) for t in ids)
    if HONING:
        ev = hc.EvaluationResult(task_ids=ids, candidate_scores=cand, incumbent_scores=inc, evaluated_variant=typing.get_args(hc.PolicyVariant)[0])
        res = {s.name: s.decide(None, ev) for s in (WinLossSelector(), NoRegressionSelector(max_regression), PairedIntervalSelector())}
        out = {k: {"select": v.outcome == "select", "why": v.reason} for k, v in res.items()}
    else:
        out = _fallback(cand, inc, max_regression)
    selected = out["no_regression"]["select"] if kind == "cut_risk" else out["paired_interval"]["select"]
    return selected, out
