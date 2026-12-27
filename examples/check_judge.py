"""Exam for the judge: 200 changes that do nothing, 200 that help (+0.3 sd), 200 that hurt. How many get through?"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rsi import judge

for name, effect in (("useless", 0), ("helps", .3), ("hurts", -.3)):
    new = old = 0
    for s in range(200):
        r = random.Random(s); c = {str(i): judge.to_unit(r.gauss(effect, 1), 4) for i in range(100)}
        ok, d = judge.judge(c, {k: .5 for k in c}); new += ok; old += d["win_loss"]["select"] or d["paired_interval"]["select"]
    print(f"{name:8s} through now {new:3d} / 200, before 0.2.0 {old:3d} / 200")
