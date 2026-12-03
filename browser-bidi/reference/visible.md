# Visible window, sign-in, clm-box

## Sign-in a human has to type

Google and Microsoft refuse a driven browser: `launch.py --port <p> --login --visible --url <page>`, no
remote control. User signs in and closes window; start again on same port without `--login`, profile keeps
session.

## Window placement

Never call `viewport` or `mobile` in visible mode.

Windows: browser opens maximized on virtual desktop of host window when `VirtualDesktop` PowerShell module is
there and that desktop can be found, else on desktop shown now. Nothing to ask. `--desktop <n>` forces one.

Linux (GNOME): window opens on workspace shown now. `--desktop <n>` (0 = first) runs Firefox through XWayland
and moves its window to workspace n; view stays on user's workspace. Use it when user names a workspace or
wants window out of his way.

## clm-box: visible goes to host screen

Inside `clm-box` (file `/run/.containerenv` and folder `~/.local/share/clm-box-queue/bidi` present), headless
runs in box as everywhere else. `launch.py --visible` (with `--desktop`, `--login` too) is handed to host:
Firefox opens on user's screen, own profile, never his. Every later `bidi.py` call on that port, `close`
included, goes to host by itself (marker `<temp>/claude-skills/host-<port>`).

- Paths given to `shot`, `pdf`, `upload` etc. are read on host: paths under home or relative to a folder under
  home, never `/tmp`.
- `the host did not answer` = host service missing: run `clm-host bash <skill dir>/host/install.sh` from home
  (password window on user's screen).
- Host runs its own root-owned copy in `/usr/local/lib/clm-box/browser-bidi` box cannot change. After any
  change to `scripts/` or `bin/geckodriver`, run `host/install.sh` again on host, else host keeps old code.
- Host accepts only `bidi.py` actions and `launch.py --visible`, capped at 3 GB and 2 cores.
- `the host did not answer` after a burst of calls, with `start-limit-hit` in `systemctl --user status
  clm-bidi.path`: host units predate `StartLimitIntervalSec=0`. Copy `host/clm-bidi.path` and
  `host/clm-bidi.service` to `~/.config/systemd/user/`, then `daemon-reload`, `reset-failed` and `restart
  clm-bidi.path`, all through `clm-host`.
