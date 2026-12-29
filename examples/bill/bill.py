#!/usr/bin/env python3
"""What did my Claude Code sessions cost at the public API prices, and which single answer was the most expensive?

    python3 bill.py            the last 14 days
    python3 bill.py 30         the last 30 days (Claude Code deletes old transcripts after about a month)
    python3 bill.py 2026-12-15 2026-12-28      from one day to another, both included

Reads the token numbers in ~/.claude/projects/**/*.jsonl. It never prints or sends what you talked about, and it needs no network.
A subscription is not billed like this. The list price is only a ruler: it shows which habit eats the most.
Prices: prices.json, copied by hand from https://platform.claude.com/docs/en/about-claude/pricing (see the date in the file)."""
import collections, datetime as dt, json, os, sys, time
from pathlib import Path

arg = sys.argv[1:]
if len(arg) == 2: start, stop = dt.datetime.fromisoformat(arg[0]).timestamp(), (dt.datetime.fromisoformat(arg[1]) + dt.timedelta(days=1)).timestamp()
else: start, stop = time.time() - (int(arg[0]) if arg else 14) * 86400, time.time()
DAYS = round((stop - start) / 86400)
ROOT = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")) / "projects"
PRICES = {k: v for k, v in json.loads((Path(__file__).parent / "prices.json").read_text()).items() if k.startswith("claude")}
answers, unknown = {}, collections.Counter()

for f in ROOT.rglob("*.jsonl"):
    if f.stat().st_mtime < start: continue
    for line in open(f, "rb"):
        if b'"usage"' not in line or b'"assistant"' not in line: continue
        try: d = json.loads(line)
        except ValueError: continue
        m = d.get("message") or {}; u = m.get("usage")
        if d.get("type") != "assistant" or not u or not m.get("id"): continue
        t = dt.datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).timestamp()
        if not start <= t < stop: continue
        c = u.get("cache_creation") or {}; hour = c.get("ephemeral_1h_input_tokens") or 0
        n = [u.get("input_tokens") or 0, (u.get("cache_creation_input_tokens") or 0) - hour, hour, u.get("cache_read_input_tokens") or 0, u.get("output_tokens") or 0]
        key = (m["id"], d.get("requestId"))                     # one answer is written several times, resumed sessions copy it again: count it once
        if key in answers: answers[key][3][4] = max(answers[key][3][4], n[4])
        else: answers[key] = [t, m.get("model", "?"), f, n]

total, per_model, worst, last, woken, woken_cost = collections.Counter(), collections.defaultdict(lambda: [0, 0.0]), None, {}, 0, 0.0
for t, model, f, n in sorted(answers.values(), key=lambda a: a[0]):
    name = next((k for k in sorted(PRICES, key=len, reverse=True) if model.startswith(k)), None)
    if not name: unknown[model] += 1; continue
    p = PRICES[name]; part = [x * y / 1e6 for x, y in zip(n, p)]; cost = sum(part)
    for k, v in zip(("new input", "writing the memory", "writing the memory", "rereading the memory", "writing the answer"), part): total[k] += v
    per_model[name][0] += 1; per_model[name][1] += cost
    idle = (t - last.get(f, t)) / 60; last[f] = t; memory = sum(n[:4])
    if idle > 60 and memory > 40000 and n[3] < memory / 2: woken += 1; woken_cost += cost - memory * p[3] / 1e6 - part[4]
    if not worst or cost > worst[0]: worst = (cost, t, name, memory, n[4], idle)

everything = sum(total.values())
if not worst: sys.exit(f"no answers in these {DAYS} days under {ROOT}")
print(f"{sum(v[0] for v in per_model.values()):,} answers in {DAYS} days, ${everything:,.2f} at list prices\n")
for k, v in total.most_common(): print(f"  {k:22s} ${v:10,.2f}  {v / everything:4.0%}")
print()
for k, v in sorted(per_model.items(), key=lambda x: -x[1][1]): print(f"  {k:22s} ${v[1]:10,.2f}  {v[0]:7,} answers  {v[1] / v[0] * 100:6.2f} cents each")
print(f"\n  Coming back after more than an hour: {woken} times, ${woken_cost:,.2f} on top, because the whole chat had to be written into the memory again")
print(f"\n  Your most expensive answer: ${worst[0]:.2f} on {dt.datetime.fromtimestamp(worst[1]):%Y-%m-%d %H:%M}, {worst[2]}")
print(f"  {worst[3]:,} tokens of chat behind it, {worst[4]:,} tokens written")
if worst[5] > 5: print(f"  {worst[5]:.0f} minutes after the one before")
if unknown: print("\n  not counted, no price in prices.json:", dict(unknown))
