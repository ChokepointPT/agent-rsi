"""Model layer, part 2 (the D in OPD, on-policy distillation): turn the agent's own judged rollouts, postmortems and
memory rules into chat-format samples for fine-tuning a small local model, so the rules end up in its weights instead of
its context. This exports the data; the training run itself is yours to pick (any SFT / DPO trainer reads this jsonl)."""
import json
from pathlib import Path


def export(mem_dir="memory", postmortem_dir="postmortems", out="distill.jsonl"):
    rows = []
    for f in sorted(Path(mem_dir).glob("*.md")):
        if f.name == "INDEX.md": continue
        body = f.read_text().split("---", 2)[-1].strip()
        rows.append({"messages": [{"role": "user", "content": "你要遵守的一条规则是什么，为什么，什么时候用？"}, {"role": "assistant", "content": body}]})
    for f in sorted(Path(postmortem_dir).glob("*.md")):
        t = f.read_text(); q, a = t.split("## 错在哪一层", 1) if "## 错在哪一层" in t else (t, "")
        rows.append({"messages": [{"role": "user", "content": q.strip() + "\n\n这次错在哪一层，怎么改？"}, {"role": "assistant", "content": ("## 错在哪一层" + a).strip()}]})
    Path(out).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)); return out, len(rows)
