import sys
from pathlib import Path

sys.dont_write_bytecode = True
SCRIPTS = Path(__file__).resolve().parents[1]
CLEAN_CODE = SCRIPTS.parents[1] / "clean-code" / "scripts"
LIB = "lib"
sys.path[:0] = [str(SCRIPTS / LIB), str(CLEAN_CODE / LIB), str(CLEAN_CODE), str(CLEAN_CODE / "checks" / "project")]

NAME = "clean-database-architecture"
RULES = range(12)
READ_RULES = (5, 10)
TOP = 20
STEP = 0.5
EACH = {1: (0.5, 2), 2: (0.5, 2), 3: (0.5, 2), 4: (0.5, 2), 5: (0.5, 2), 6: (0.25, 1), 7: (1, 3), 8: (1, 3),
        9: (0.5, 2), 10: (0.5, 2), 11: (0.5, 2)}
PHASES = {0: 1, 7: 1, 8: 1, 1: 2, 2: 2, 3: 2, 4: 2, 5: 2, 6: 2, 10: 2, 9: 3, 11: 4}
CAPS = {"secret": 5}
SECRET_PHASE = 1
MIN_POINTS = 0.5
MAX_POINTS = 3
EXTRA_SUFFIXES = {".sql", ".prisma"}
FAILED = 1
MARKER = "<!-- clean-database-architecture plan v1 -->"
MISSING = None if (CLEAN_CODE / "measure.py").is_file() else f"clean-code skill not found at {CLEAN_CODE.parent}"

if not MISSING:
    import runs

    runs.TOOL_PARTS = (".ia", NAME)
