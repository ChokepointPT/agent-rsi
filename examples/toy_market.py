"""A toy environment to run the whole loop end to end in a few seconds. No real market data.
Each rollout is one "map": a price that wanders, with rare sweeps that overshoot and come back. The policy rests one buy
order `depth` below the price; if a sweep reaches it, it buys and holds to the end. PnL per rollout is in dollars."""
import random


def rollout(seed, depth, size=10, steps=400):
    rng = random.Random(seed); p = 0.5 + rng.uniform(-0.15, 0.15); pnl, held = 0.0, []
    for _ in range(steps):
        p = min(0.95, max(0.05, p + rng.gauss(0, 0.006)))
        if rng.random() < 0.004:                                   # a sweep: overshoot, then most of it comes back
            low = max(0.01, p - rng.uniform(0.05, 0.45)); bid = p - depth
            if low <= bid and bid > 0.02: held.append(bid)
            p = max(0.02, p - rng.uniform(0.0, 0.08))               # part of the drop is real news and stays
    settle = 1.0 if rng.random() < p else 0.0                       # binary settlement at the final probability
    return sum((settle - b) * size for b in held), len(held) * size
