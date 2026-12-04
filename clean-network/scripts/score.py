import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))

import wrap

tool = wrap.load("score")

if __name__ == "__main__":
    from common import guard

    guard(tool.main, "start from 20, take off the points of SKILL.md for each confirmed finding, keep the lowest cap")
