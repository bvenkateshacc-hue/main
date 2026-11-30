#!/usr/bin/env bash
# Assembles the USB-stick layout in dist/usb from the upstream project plus
# our own scripts. Third-party binaries are NOT stored in this repo.
set -euo pipefail
UPSTREAM=https://github.com/typlo-gh/Ford-WINCE-Autokit.git
PIN=986cf5464c61eae40d101985027fa24b2e6fde79   # reviewed commit; change deliberately
here=$(cd "$(dirname "$0")" && pwd); work=$here/.upstream; out=$here/dist/usb
[ -d "$work/.git" ] || git clone "$UPSTREAM" "$work"
git -C "$work" fetch --quiet origin && git -C "$work" checkout --quiet "$PIN"
rm -rf "$out"; mkdir -p "$out"
cp -r "$work/NaviMaps" "$work/AutoKit" "$out/"                       # disguise folder + vendor app
[ "${WITH_TC:-0}" = 1 ] && cp -r "$work/TC" "$out/"                 # optional file manager: WITH_TC=1 ./build.sh
names="LaunchAutoKit LaunchRecon"; [ "${WITH_TC:-0}" = 1 ] && names="$names LaunchTotalCommander"
for name in $names; do
  mkdir -p "$out/$name"
  cp "$work/LaunchAutoKit/MortScript.exe" "$work/LaunchAutoKit/Arthur.exe" "$out/$name/"   # MortScript + stub
done
cp "$here/scripts/launch_autokit.mscr"     "$out/LaunchAutoKit/Arthur.mscr"
[ "${WITH_TC:-0}" = 1 ] && cp "$here/scripts/launch_filemanager.mscr" "$out/LaunchTotalCommander/Arthur.mscr" || true
cp "$here/scripts/recon.mscr"              "$out/LaunchRecon/Arthur.mscr"
echo "Built $out - copy its CONTENTS to the root of a FAT32 USB stick."
