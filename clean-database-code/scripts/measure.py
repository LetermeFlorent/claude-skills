import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))

import wrap

tool = wrap.load("measure")

if __name__ == "__main__":
    from common import guard

    guard(tool.main, "no run folder was written: report this error and stop the audit")
