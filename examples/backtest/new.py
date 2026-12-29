"""python3 new.py NAME     a folder for one AI: the shown prices, the backtest and a short readme. Nothing about the hidden years"""
import shutil, sys
from pathlib import Path

here, d = Path(__file__).parent, Path(sys.argv[1])
d.mkdir()
shutil.copy(here / "shown.csv", d / "data.csv")
shutil.copy(here / "backtest.py", d)
shutil.copy(here / "readme_for_ai.md", d / "README.md")
print("ready:", d)
