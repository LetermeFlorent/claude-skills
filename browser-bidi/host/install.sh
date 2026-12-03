#!/bin/bash
set -euo pipefail
[ ! -e /run/.containerenv ] || { echo "run it on the host, from clm-box: clm-host bash $0" >&2; exit 2; }
skill=$(cd "$(dirname "$0")/.." && pwd)
pkexec /bin/sh -c 'set -e
d=/usr/local/lib/clm-box
rm -rf "$d/browser-bidi.new"
mkdir -p "$d/browser-bidi.new"
cp -r "$1/scripts" "$d/browser-bidi.new/"
mkdir "$d/browser-bidi.new/bin"
cp "$1/bin/geckodriver" "$d/browser-bidi.new/bin/"
find "$d/browser-bidi.new" -name __pycache__ -prune -exec rm -rf {} +
install -m 755 "$1/host/clm-bidi-serve" "$d/clm-bidi-serve"
chown -R root:root "$d/browser-bidi.new"
chmod -R go-w,a+rX "$d/browser-bidi.new"
rm -rf "$d/browser-bidi"
mv "$d/browser-bidi.new" "$d/browser-bidi"' sh "$skill"
units=$HOME/.config/systemd/user
install -m 644 "$skill/host/clm-bidi.path" "$skill/host/clm-bidi.service" "$units/"
mkdir -p "$HOME/.local/share/clm-box-queue/bidi"
systemctl --user daemon-reload
systemctl --user enable --now clm-bidi.path
echo "clm-bidi ready: /usr/local/lib/clm-box/browser-bidi refreshed, clm-bidi.path on"
