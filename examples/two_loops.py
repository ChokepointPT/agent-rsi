"""What happens when the two loops are swapped? A toy world, no real data. python examples/two_loops.py

FAILURES  1,000 jobs, 8 kinds of mistake, each job has a 2 % chance of each kind. A guard stops that kind for good.
IDEAS     40 changes: 30 do nothing, 5 help (+0.3 sd per task), 5 hurt (-0.3 sd). Noise of one paired task: sd 1.
Each number is the mean over 200 worlds."""
import random, statistics as st, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from rsi.loops import FastLoop
W, JOBS, KINDS, P, N = 200, 1000, 8, .02, 100
EFFECTS = [0.0] * 30 + [.3] * 5 + [-.3] * 5


def failures(seed, after):
    rng = random.Random(seed); f = FastLoop(lambda kind, job: (lambda j: kind in j), after); hit = 0
    for _ in range(JOBS):
        job = {k for k in range(KINDS) if rng.random() < P}
        for k in sorted(job):
            if k not in f.guards: hit += 1; f.failed(job, k)
    return hit


def interval_ok(d): return len(d) > 2 and st.fmean(d) - 1.984 * st.stdev(d) / len(d) ** .5 > 0
def peeked(d):
    a = b = 0.0
    for n, x in enumerate(d, 1):
        a += x; b += x * x
        if n >= 10 and a / n - 1.984 * ((b - a * a / n) / (n - 1) / n) ** .5 > 0: return True
    return False
RULES = {"one win is enough": lambda d: d[0] > 0,
         "more wins than losses, 100 tasks": lambda d: sum(x > 0 for x in d) > sum(x < 0 for x in d),
         "95 % interval, looked at after every task": lambda d: peeked(d),
         "95 % interval, looked at once, 100 tasks": interval_ok}


def ideas(seed):
    rng = random.Random(seed); data = [(e, [rng.gauss(e, 1) for _ in range(N)]) for e in EFFECTS]
    return {r: [sum(ok(d) for e, d in data if s(e)) for s in (lambda e: e == 0, lambda e: e > 0, lambda e: e < 0)] for r, ok in RULES.items()}


if __name__ == "__main__":
    print("the same mistakes, how often they happen in 1,000 jobs")
    for a in (1, 3, 10, 10**9): print(f"  guard after {a if a < 10**9 else 'never':>5}: {st.fmean(failures(s, a) for s in range(W)):6.1f}")
    print("40 ideas, how many get in:          useless (30)  good (5)  harmful (5)")
    R = [ideas(s) for s in range(W)]
    for r in RULES: print(f"  {r:42s}" + "".join(f"{st.fmean(x[r][i] for x in R):8.2f}" for i in range(3)))
