"""Optional scorecard on reef (https://github.com/Human-Agent-Society/reef): each change is a record holding its
prediction; once live results come in, a report scores it (live / predicted). Without REEF_URL this is a no-op."""
import json, os, urllib.request

URL, TOKEN, SCENARIO = os.environ.get("REEF_URL"), os.environ.get("REEF_TOKEN", "reef-local"), os.environ.get("REEF_SCENARIO", "agent-rsi")


def _post(path, body):
    if not URL:
        return None
    req = urllib.request.Request(URL.rstrip("/") + path, json.dumps(body).encode(), {"Content-Type": "application/json",
                                 "Authorization": f"Bearer {TOKEN}", "x-reef-scenario": SCENARIO})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def record(rid, prompt, prediction):
    return _post("/reef/records", {"agent_record_id": rid, "request_type": "inference", "payload": {"model": "research",
                 "messages": [{"role": "user", "content": prompt}], "response": {"choices": [{"message": {"role": "assistant", "content": prediction}}]}}})


def report(rid, score, feedback):
    return _post("/reef/report", {"score": score, "feedback": feedback, "references": [rid]})
