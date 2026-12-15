"""Model layer, part 1: memory rules the agent reads every time it wakes up. One file per rule, with why and how to
apply, plus an index. These rules are also the training samples for distilling into a small local model (distill.py)."""
from pathlib import Path


def remember(name, rule, why, how, mem_dir="memory"):
    d = Path(mem_dir); d.mkdir(exist_ok=True)
    (d / f"{name}.md").write_text(f"---\nname: {name}\ntype: feedback\n---\n{rule}\n\n**Why:** {why}\n**How to apply:** {how}\n")
    idx = d / "INDEX.md"; lines = idx.read_text().splitlines() if idx.exists() else ["# Memory index"]
    entry = f"- [{name}]({name}.md) {rule[:80]}"
    if not any(l.startswith(f"- [{name}]") for l in lines): lines.append(entry)
    idx.write_text("\n".join(lines) + "\n")
