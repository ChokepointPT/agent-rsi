"""Platform watch: the loop above only tunes strategy knobs; platform changes (a new matching engine, a private network
link, fee or API changes) can move the edge more in one day. Diff public changelogs daily and log what is new.
usage: python infra_watch.py   (edit SOURCES)"""
import datetime as dt, difflib, re, urllib.request
from pathlib import Path
SOURCES = {"example_changelog": "https://docs.github.com/en/rest/about-the-rest-api/breaking-changes"}
SNAP = Path("infra_snap"); SNAP.mkdir(exist_ok=True)
for name, url in SOURCES.items():
    new = [l.strip() for l in re.sub(r"<[^>]+>", "\n", urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "agent-rsi"}), timeout=30).read().decode("utf-8", "replace")).splitlines() if l.strip()]
    f = SNAP / f"{name}.txt"; old = f.read_text().splitlines() if f.exists() else None; f.write_text("\n".join(new))
    added = [] if old is None else [l[1:] for l in difflib.unified_diff(old, new, lineterm="", n=0) if l.startswith("+") and not l.startswith("+++")]
    print(dt.date.today(), name, "baseline" if old is None else f"{len(added)} new lines", *added[:20], sep="\n  ")
