"""Registry: every change gets a row before it goes live (prediction, gate, worst case), then progress notes and a verdict.
The daily whip reads only this file, so a row without progress or verdict is visible as overdue."""
import datetime as dt, json
from pathlib import Path


class Registry:
    def __init__(self, path="registry.json"):
        self.path = Path(path)
        self.rows = json.loads(self.path.read_text()) if self.path.exists() else []

    def save(self):
        self.path.write_text(json.dumps(self.rows, indent=1, ensure_ascii=False))

    def get(self, rid):
        return next((r for r in self.rows if r["id"] == rid), None)

    def add(self, rid, change, method, prediction, gate, worst_case, judge_by):
        """judge_by: date (YYYY-MM-DD) the gate must be judged by. Lines are written here, before the run."""
        assert self.get(rid) is None, f"{rid} already registered"
        self.rows.append({"id": rid, "change": change, "method": method, "prediction": prediction, "gate": gate,
                          "worst_case": worst_case, "judge_by": judge_by, "added": dt.date.today().isoformat(),
                          "progress": [], "verdict": None})
        self.save()

    def progress(self, rid, note):
        self.get(rid)["progress"].append({"at": dt.datetime.now().isoformat(timespec="minutes"), "note": note}); self.save()

    def verdict(self, rid, text, selected):
        r = self.get(rid); r["verdict"] = {"at": dt.date.today().isoformat(), "text": text, "selected": bool(selected)}; self.save()

    def overdue(self, today=None):
        today = today or dt.date.today().isoformat()
        return [r for r in self.rows if r["verdict"] is None and r["judge_by"] <= today]
