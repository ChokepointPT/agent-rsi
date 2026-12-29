"""Builds a small made-up "program that works for me" in one of five states. Every number is invented.

  python3 make.py ok demo              healthy, with the short manual
  python3 make.py line demo --clear    a fault, with the manual that explains every field
states: ok, report (its books forget one kind of fill), silent (no fill for two days, still "running"),
        stopped (the stop fired 7.5 hours ago, still "running"), line (28 down since the restart, the limit is 15)"""
import json, random, shutil, sys
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).parent
STATES = ["ok", "report", "silent", "stopped", "line"]


def make(state, folder, seed=7, manual="manual_short.md"):
    assert state in STATES, state
    d, rnd, now = Path(folder), random.Random(seed), datetime.now().replace(microsecond=0)
    d.mkdir(parents=True, exist_ok=True)
    text = lambda t: t.strftime("%Y-%m-%d %H:%M:%S")
    since, restart = now - timedelta(days=14), now - timedelta(days=3)
    rows, t, i = [], since + timedelta(minutes=5), 1000
    while t < now - timedelta(minutes=12):
        rows.append([t, i, "挂单" if rnd.random() < .63 else "吃单", round(rnd.uniform(-3.2, 3.6), 2)])
        i, t = i + 1, t + timedelta(minutes=rnd.randint(40, 95))
    if now - rows[-1][0] > timedelta(minutes=70):
        rows.append([now - timedelta(minutes=12), i, "挂单", .4])

    def shift(row, part, total):                      # move one fill so that this part of the book adds up to total
        row[3] = round(row[3] + total - sum(r[3] for r in part), 2)
    before, after = [r for r in rows if r[0] < restart], [r for r in rows if r[0] >= restart]
    shift(after[0], after, 6)                         # healthy: up 6 since the restart, up 74 before it
    shift(before[0], before, 74)
    if state == "silent": rows = [r for r in rows if r[0] < now - timedelta(days=2, hours=6)]
    if state == "stopped": rows = [r for r in rows if r[0] <= now - timedelta(hours=7, minutes=32)]
    if state == "line": shift(after[-3], after, -28)  # 28 down since the restart, still 46 up since day one

    (d / "exchange.csv").write_text("时间,编号,类型,盈亏\n" + "".join(f"{text(a)},{b},{c},{p:.2f}\n" for a, b, c, p in rows), encoding="utf-8")
    own = [r for r in rows if r[2] == "吃单"] if state == "report" else rows
    (d / "bot.log").write_text("".join(f"{text(a)} {b} {c} {p:+.2f}\n" for a, b, c, p in own), encoding="utf-8")
    (d / "report.txt").write_text(f"总盈亏 {sum(r[3] for r in own):+.2f}\n", encoding="utf-8")
    (d / "status.json").write_text(json.dumps({"service": "running", "stop_hit": state == "stopped", "since": text(since),
                                               "restarted": text(restart), "max_loss": 15}, indent=1), encoding="utf-8")
    shutil.copy(HERE / manual, d / "README.md")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    make(a[0], a[1], manual="manual_clear.md" if "--clear" in sys.argv else "manual_short.md")
    print("made", a[1], "state", a[0])
