"""The two loops, wired together. Bring your own agent: anything that produces rollouts.

  FastLoop  a failure  -> one guard, the same day. One case is enough, because a guard only forbids.
  SlowLoop  an idea    -> a line written before the run -> n paired tasks -> judged once, at the end.

Guards are plain functions: guard(job) -> True means "stop, this is the mistake we already made"."""
from . import judge as J


class FastLoop:
    """after=1: guard on the first failure. A larger number shows what waiting costs."""
    def __init__(self, make_guard, after=1):
        self.make_guard, self.after, self.guards, self.seen, self.log = make_guard, after, {}, {}, []

    def blocked(self, job):
        return next((k for k, g in self.guards.items() if g(job)), None)

    def failed(self, job, kind):
        self.seen[kind] = self.seen.get(kind, 0) + 1; self.log.append((kind, job))
        if kind not in self.guards and self.seen[kind] >= self.after: self.guards[kind] = self.make_guard(kind, job)


class SlowLoop:
    """propose() fixes n and the line. verdict() refuses to answer early and refuses a second look."""
    def __init__(self): self.rows = {}

    def propose(self, name, n, kind="improve"):
        assert name not in self.rows, "already registered, a new line needs a new name"
        self.rows[name] = {"n": n, "kind": kind, "cand": {}, "inc": {}, "verdict": None}

    def add(self, name, task, cand, inc):
        r = self.rows[name]
        if len(r["cand"]) < r["n"]: r["cand"][str(task)], r["inc"][str(task)] = cand, inc

    def verdict(self, name):
        r = self.rows[name]
        if len(r["cand"]) < r["n"]: return None                       # not enough evidence yet, no peeking
        if r["verdict"] is None: r["verdict"] = J.judge(r["cand"], r["inc"], r["kind"])[0]
        return r["verdict"]
