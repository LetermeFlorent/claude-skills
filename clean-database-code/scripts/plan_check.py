import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))

import wrap

tool = wrap.load("plan_check")

if __name__ == "__main__":
    from common import guard

    guard(tool.main, "tick every confirmed id against the plan by hand and check the phase order")
