#!/bin/sh
set -eu

prefix="${PREFIX:-$HOME/.local}"
root="$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)"

if [ ! -x "$root/build/spotiblood" ]; then
    echo "build/spotiblood is missing; run: blood build -o build/spotiblood" >&2
    exit 1
fi

mkdir -p "$prefix/bin" "$prefix/share/applications" "$prefix/share/icons/hicolor/scalable/apps"
install -m 0755 "$root/build/spotiblood" "$prefix/bin/spotiblood"
install -m 0644 "$root/packaging/linux/spotiblood.desktop" "$prefix/share/applications/spotiblood.desktop"
install -m 0644 "$root/packaging/linux/spotiblood.svg" "$prefix/share/icons/hicolor/scalable/apps/spotiblood.svg"
echo "installed Spotiblood under $prefix"
