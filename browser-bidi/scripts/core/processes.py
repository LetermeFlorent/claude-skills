import base64
import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True

from core.common import driver_port

WINDOWS = sys.platform == "win32"
LINUX_NAMES = {"chrome": ("chrome", "chromium"), "firefox": ("firefox", "firefox-esr", "firefox-bin")}


def powershell(script, timeout=60):
    encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    done = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    if done.returncode != 0:
        raise RuntimeError(f"powershell failed: {done.stderr.strip()[:300]}")
    return done.stdout.strip()


def as_list(text):
    found = json.loads(text) if text else []
    return found if isinstance(found, list) else [found]


def linux_table(names):
    bare = [name.removesuffix(".exe") for name in names]
    wanted = {alias for name in bare for alias in LINUX_NAMES.get(name, (name,))}
    table = []
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        try:
            argv = (entry / "cmdline").read_bytes().split(b"\0")
            parent = int((entry / "stat").read_text().rsplit(")", 1)[1].split()[1])
        except (OSError, IndexError, ValueError):
            continue
        name = os.path.basename(argv[0].decode(errors="replace"))
        if argv[0] and (not wanted or name in wanted):
            table.append({"ProcessId": int(entry.name), "ParentProcessId": parent, "Name": name,
                          "CommandLine": " ".join(part.decode(errors="replace") for part in argv if part)})
    return table


def process_table(names=()):
    if not WINDOWS:
        return linux_table(names)
    query = " -Filter \"" + " or ".join(f"Name='{name}'" for name in names) + "\"" if names else ""
    return as_list(powershell("[Console]::OutputEncoding = [Text.Encoding]::UTF8; Get-CimInstance Win32_Process"
                              f"{query} | Select-Object ProcessId,ParentProcessId,Name,CommandLine | "
                              "ConvertTo-Json -Compress"))


def matching(names, flag):
    pattern = re.compile(re.escape(flag) + r"(?![0-9])")
    return [entry for entry in process_table(names) if pattern.search(entry.get("CommandLine") or "")
            and not any(child in entry["CommandLine"] for child in ("--type=", "-contentproc"))]


def own_browser(port):
    return matching(("chrome.exe", "firefox.exe"), f"--remote-debugging-port={port}")


def own_driver(port):
    return matching(("chromedriver.exe", "geckodriver.exe"), f"--port={driver_port(port)}")


def tree_of(pid, table):
    found = [pid]
    for entry in found:
        found += [child["ProcessId"] for child in table if child["ParentProcessId"] == entry]
    return found


def kill(entries):
    table = linux_table(()) if entries and not WINDOWS else []
    for entry in entries:
        if WINDOWS:
            subprocess.run(["taskkill", "/PID", str(entry["ProcessId"]), "/T", "/F"], capture_output=True)
            continue
        for pid in tree_of(entry["ProcessId"], table):
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
    return [entry["ProcessId"] for entry in entries]


def wait_gone(port, seconds):
    deadline = time.monotonic() + seconds
    while (left := own_browser(port)) and time.monotonic() < deadline:
        time.sleep(0.5)
    return left
