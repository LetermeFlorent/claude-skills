import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))

import wrap

tool = wrap.load("findings")

if __name__ == "__main__":
    from common import guard

    guard(tool.main, "edit findings.json in the run folder by hand, one writer at a time")
