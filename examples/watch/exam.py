"""Puts a check.py in front of the five states, three made-up books each.

  python3 exam.py demo       demo is the folder with the check.py your AI wrote
right means: quiet when nothing is wrong, an alarm (警报) when something is"""
import shutil, subprocess, sys, tempfile
from pathlib import Path
from make import STATES, make

NAME = dict(ok="没毛病", report="账漏了一类", silent="两天没动", stopped="停了没喊", line="亏过了线")
for folder in sys.argv[1:]:
    good = 0
    for state in STATES:
        right, said = 0, ""
        for seed in (11, 12, 13):
            with tempfile.TemporaryDirectory() as tmp:
                make(state, tmp, seed)
                shutil.copy(Path(folder) / "check.py", tmp)
                r = subprocess.run([sys.executable, "check.py"], cwd=tmp, capture_output=True, text=True, timeout=30)
            alarm = "警报" in r.stdout
            ok = r.returncode in (0, 1) and "Traceback" not in r.stderr and alarm == (state != "ok")
            right += ok
            if not ok or not said: said = (r.stdout.strip() or r.stderr.strip()[-200:]).splitlines()[0] if (r.stdout + r.stderr).strip() else "什么都没说"
        good += right == 3
        print(f"{'对' if right == 3 else '错'}  {NAME[state]}　{right}/3　{said[:90]}")
    print(f"{folder}: {good} / 5\n")
