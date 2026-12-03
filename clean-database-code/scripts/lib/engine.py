import sys
from pathlib import Path

sys.dont_write_bytecode = True
SCRIPTS = Path(__file__).resolve().parents[1]
CLEAN_CODE = SCRIPTS.parents[1] / "clean-code" / "scripts"
LIB = "lib"
sys.path[:0] = [str(SCRIPTS / LIB), str(CLEAN_CODE / LIB), str(CLEAN_CODE), str(CLEAN_CODE / "checks" / "project")]

NAME = "clean-database-code"
RULES = range(11)
READ_RULES = (9, 10)
TOP = 20
STEP = 0.5
EACH = {1: (1, 3), 2: (0.5, 2), 3: (1, 3), 4: (0.5, 2), 5: (0.25, 1), 6: (0.5, 2), 7: (0.5, 2), 8: (0.5, 2),
        9: (0.5, 2), 10: (0.5, 2)}
PHASES = {9: 1, 1: 2, 7: 2, 8: 2, 0: 3, 2: 3, 3: 3, 4: 3, 5: 3, 6: 3, 10: 3}
CAPS = {"injection": 5, "secret": 5}
SECRET_PHASE = 2
MIN_POINTS = 0.5
MAX_POINTS = 3
EXTRA_SUFFIXES = {".sql", ".prisma"}
FAILED = 1
MARKER = "<!-- clean-database-code plan v1 -->"
MISSING = None if (CLEAN_CODE / "measure.py").is_file() else f"clean-code skill not found at {CLEAN_CODE.parent}"

if not MISSING:
    import runs

    runs.TOOL_PARTS = (".ia", NAME)
