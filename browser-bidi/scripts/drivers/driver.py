import io
import shutil
import tarfile
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True

from core.common import BIN_DIR
from core.processes import WINDOWS, powershell

if WINDOWS:
    import winreg


CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe") if WINDOWS else Path(
    shutil.which("google-chrome") or shutil.which("chromium") or "/usr/bin/chromium")
EXE = ".exe" if WINDOWS else ""
PLATFORM = "win64" if WINDOWS else "linux64"
CFT = "https://googlechromelabs.github.io/chrome-for-testing"
GECKO = "https://github.com/mozilla/geckodriver/releases"
APP_PATH = r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\firefox.exe"


def find_firefox():
    if not WINDOWS:
        found = shutil.which("firefox") or shutil.which("firefox-esr")
        if found:
            return Path(found)
        raise FileNotFoundError("Firefox is not installed: no firefox or firefox-esr in PATH")
    for root in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        try:
            with winreg.OpenKey(root, APP_PATH) as key:
                found = Path(winreg.QueryValue(key, None).strip('"'))
        except OSError:
            continue
        if found.is_file():
            return found
    for variable in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        found = Path(os.environ.get(variable, "")) / "Mozilla Firefox" / "firefox.exe"
        if os.environ.get(variable) and found.is_file():
            return found
    raise FileNotFoundError("Firefox is not installed: no firefox.exe in App Paths, Program Files or LOCALAPPDATA")


def version_of(program):
    output = subprocess.run([str(program), "--version"], capture_output=True, text=True, timeout=30).stdout
    found = re.search(r"\d+\.\d+\.\d+\.\d+", output)
    return found and found.group(0)


def chrome_version():
    if not WINDOWS:
        if not CHROME.is_file():
            raise FileNotFoundError("Chrome is not installed: no google-chrome or chromium in PATH")
        return version_of(CHROME)
    return powershell(f"(Get-Item '{CHROME}').VersionInfo.ProductVersion")


def build_of(version):
    return ".".join(version.split(".")[:3])


def fetch(url):
    with urllib.request.urlopen(url, timeout=120) as response:
        return response.read()


def ensure_chromedriver():
    chrome = chrome_version()
    system = None if WINDOWS else shutil.which("chromedriver")
    if system and build_of(version_of(system) or "") == build_of(chrome):
        return Path(system), f"system chromedriver matches Chrome {chrome}"
    target = BIN_DIR / f"chromedriver{EXE}"
    current = version_of(target) if target.is_file() else None
    if current and build_of(current) == build_of(chrome):
        return target, f"chromedriver {current} matches Chrome {chrome}"
    for key in (build_of(chrome), chrome.split(".")[0]):
        try:
            release = fetch(f"{CFT}/LATEST_RELEASE_{key}").decode("ascii").strip()
            break
        except urllib.error.HTTPError as error:
            if error.code != 404:
                raise
    else:
        raise LookupError(f"Chrome for Testing has no chromedriver for Chrome {chrome}")
    manifest = json.loads(fetch(f"{CFT}/{release}.json"))
    url = next(item["url"] for item in manifest["downloads"]["chromedriver"] if item["platform"] == PLATFORM)
    unzip_to(target, fetch(url))
    return target, f"chromedriver {release} downloaded for Chrome {chrome}, replacing {current or 'nothing'}"


def unzip_to(target, data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        member = next(name for name in archive.namelist() if name.rsplit("/", 1)[-1] == target.name)
        target.parent.mkdir(parents=True, exist_ok=True)
        partial_file = target.with_name(f"{target.name}.{os.getpid()}.part")
        partial_file.write_bytes(archive.read(member))
    partial_file.chmod(0o755)
    os.replace(partial_file, target)


def untar_to(target, data):
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        member = next(item for item in archive.getmembers() if item.name.rsplit("/", 1)[-1] == target.name)
        target.parent.mkdir(parents=True, exist_ok=True)
        partial_file = target.with_name(f"{target.name}.{os.getpid()}.part")
        partial_file.write_bytes(archive.extractfile(member).read())
    partial_file.chmod(0o755)
    os.replace(partial_file, target)


def ensure_gecko():
    system = None if WINDOWS else shutil.which("geckodriver")
    target = Path(system) if system else BIN_DIR / f"geckodriver{EXE}"
    if not target.is_file():
        with urllib.request.urlopen(f"{GECKO}/latest", timeout=120) as response:
            tag = response.url.rstrip("/").rsplit("/", 1)[-1]
        if WINDOWS:
            unzip_to(target, fetch(f"{GECKO}/download/{tag}/geckodriver-{tag}-win64.zip"))
        else:
            untar_to(target, fetch(f"{GECKO}/download/{tag}/geckodriver-{tag}-linux64.tar.gz"))
    output = subprocess.run([str(target), "--version"], capture_output=True, text=True, timeout=30).stdout
    return target, (output.splitlines() or ["geckodriver"])[0]


def ensure_driver(browser):
    return ensure_gecko() if browser == "firefox" else ensure_chromedriver()
