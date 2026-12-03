import os
import re
import sys
import time
from pathlib import Path

from core.common import WORK_DIR

QUEUE = Path.home() / ".local/share/clm-box-queue"
IN_BOX = Path("/run/.containerenv").exists() and (QUEUE / "bidi").is_dir()


def marker(port):
    return WORK_DIR / f"host-{port}"


def on_host(port):
    return IN_BOX and marker(port).exists()


def host_folder(here, home):
    if here.startswith("/host/"):
        return here.removeprefix("/host")
    return here if here == home or here.startswith((home + "/", "/run/media/", "/mnt/")) else home


def relay(script, arguments, wait=30):
    name = f"{int(time.time())}-{os.getpid()}"
    results, request = QUEUE / "results", QUEUE / "bidi" / f"{name}.req"
    partial = results / f"{name}.tmp"
    parts = [host_folder(os.getcwd(), str(Path.home())), script, *arguments]
    partial.write_bytes(b"".join(part.encode() + b"\0" for part in parts))
    os.replace(partial, request)
    done, started = results / f"{name}.done", time.monotonic()
    while not done.exists():
        if not (results / f"{name}.run").exists() and time.monotonic() - started > wait:
            request.unlink(missing_ok=True)
            raise TimeoutError(f"the host did not answer in {wait} s: clm-bidi.path is not running there, "
                               "run host/install.sh on the host")
        time.sleep(0.2)
    output = (results / f"{name}.log").read_text(errors="replace")
    code = int(done.read_text().strip() or 1)
    for suffix in ("done", "log", "run"):
        (results / f"{name}.{suffix}").unlink(missing_ok=True)
    return code, output


def forward(script, port=None, closing=False):
    code, output = relay(script, sys.argv[1:])
    print(output, end="", flush=True)
    if code:
        sys.exit(code)
    found = re.search(r"port (\d+)", output)
    if closing:
        marker(port).unlink(missing_ok=True)
    elif script == "launch" and found:
        WORK_DIR.mkdir(parents=True, exist_ok=True)
        marker(int(found.group(1))).touch()
