import json
import sys

sys.dont_write_bytecode = True

from core.common import downloads_dir


def write_prefs(profile, browser):
    if browser == "firefox":
        write_firefox_prefs(profile)
    else:
        write_chrome_prefs(profile)


def write_firefox_prefs(profile):
    downloads = downloads_dir(profile)
    profile.mkdir(parents=True, exist_ok=True)
    downloads.mkdir(parents=True, exist_ok=True)
    prefs = {"marionette.port": 0, "browser.shell.checkDefaultBrowser": False, "browser.aboutwelcome.enabled": False,
             "browser.startup.homepage_override.mstone": "ignore", "startup.homepage_welcome_url": "about:blank",
             "datareporting.policy.dataSubmissionPolicyBypassNotification": True,
             "toolkit.telemetry.reportingpolicy.firstRun": False, "browser.sessionstore.resume_from_crash": False,
             "browser.translations.automaticallyPopup": False, "permissions.default.geo": 2,
             "permissions.default.desktop-notification": 2, "permissions.default.camera": 2,
             "permissions.default.microphone": 2, "network.cookie.cookieBehavior": 1,
             "privacy.donottrackheader.enabled": True, "browser.download.folderList": 2,
             "browser.download.useDownloadDir": True, "browser.download.dir": str(downloads),
             "browser.download.always_ask_before_handling_new_types": False,
             "media.volume_scale": "0.0"}
    lines = [f"user_pref({json.dumps(name)}, {json.dumps(value)});" for name, value in prefs.items()]
    (profile / "user.js").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_chrome_prefs(profile):
    downloads = downloads_dir(profile)
    file = profile / "Default" / "Preferences"
    file.parent.mkdir(parents=True, exist_ok=True)
    downloads.mkdir(parents=True, exist_ok=True)
    prefs = json.loads(file.read_text(encoding="utf-8")) if file.is_file() else {}
    settings = prefs.setdefault("profile", {})
    settings.setdefault("default_content_setting_values", {}).update(
        {"geolocation": 2, "notifications": 2, "media_stream_camera": 2, "media_stream_mic": 2})
    settings["cookie_controls_mode"] = 1
    prefs.setdefault("download", {}).update(
        {"prompt_for_download": False, "directory_upgrade": True, "default_directory": str(downloads)})
    prefs["enable_do_not_track"] = True
    file.write_text(json.dumps(prefs), encoding="utf-8")
