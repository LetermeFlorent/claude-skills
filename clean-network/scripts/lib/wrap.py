import sys

import engine


def load(tool):
    if engine.MISSING:
        print(f"{engine.NAME}: {engine.MISSING}")
        print("by hand: install the clean-code skill next to this one")
        sys.exit(engine.FAILED)
    module = __import__(tool)
    if tool == "measure":
        module.HERE = engine.SCRIPTS
        module.TEXT_SUFFIXES = module.TEXT_SUFFIXES | engine.EXTRA_SUFFIXES
        module.TEXT_NAMES = module.TEXT_NAMES | engine.EXTRA_NAMES
    elif tool == "findings":
        module.RULES = engine.RULES
        module.CAPS = tuple(engine.CAPS)
        module.MIN_POINTS, module.MAX_POINTS = engine.MIN_POINTS, engine.MAX_POINTS
    elif tool == "score":
        module.TOP, module.STEP, module.EACH = engine.TOP, engine.STEP, engine.EACH
        module.SHARE, module.LONG_FILES, module.READ_RULES = {}, None, engine.READ_RULES
        module.CAPS = engine.CAPS
    elif tool == "plan_check":
        module.PHASES, module.MARKER, module.SECRET_PHASE = engine.PHASES, engine.MARKER, engine.SECRET_PHASE
    return module
