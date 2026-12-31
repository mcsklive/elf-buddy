#!/bin/bash
# Build ElfBuddy.exe: one file that carries the Python runtime, Tk and the pack.
#
#   ./build_exe.sh [path-to-cpython-windows-dir] [path-to-pack-dir]
#
# The runtime dir is the python/ folder of a python-build-standalone
# x86_64-pc-windows-msvc install_only archive, pruned by prune_runtime() below.
# Nothing here needs Windows: Go cross-compiles the launcher, and the payload is
# just a tarball. What this cannot do is run the result -- that is verified by the
# test harness (test_launcher.sh) with a linux payload built the same way.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
RT="${1:-/tmp/rt/python}"
PACK="${2:-$HERE/../ElfBuddy}"
RT="$(cd "$(dirname "$RT")" && pwd)/$(basename "$RT")"
PACK="$(cd "$PACK" && pwd)"
APP_VERSION="$(grep -oE 'VERSION = "[^"]+"' "$PACK/ElfBuddy.py" | head -1 | cut -d'"' -f2)"
BUNDLE="elfbuddy-$APP_VERSION-win64"

[ -f "$RT/pythonw.exe" ] || { echo "no pythonw.exe in $RT"; exit 1; }
[ -f "$RT/DLLs/_tkinter.pyd" ] || { echo "no _tkinter.pyd in $RT/DLLs"; exit 1; }
[ -f "$PACK/ElfBuddy.py" ] || { echo "no ElfBuddy.py in $PACK"; exit 1; }

rm -rf "$HERE/build"; mkdir -p "$HERE/build/payload" "$HERE/build/stage"
cd "$HERE/build/stage"
cp -a "$RT" runtime
prune() { rm -rf "$@"; }
prune runtime/include runtime/libs runtime/Lib/test runtime/Lib/idlelib \
      runtime/Lib/turtledemo runtime/Lib/ensurepip runtime/Lib/lib2to3 \
      runtime/Lib/site-packages/pip runtime/tcl/tix8.4.3 runtime/tcl/nmake
find runtime -name '*.pdb' -delete
find runtime -name '__pycache__' -type d -prune -exec rm -rf {} +
mkdir -p app
for f in "$PACK"/*; do
  b="$(basename "$f")"
  case "$b" in build|dist|runtime|__pycache__|elfbuddy.log|elfbuddy.pid|elfbuddy_state.json|ElfBuddy.exe) continue;; esac
  cp -a "$f" "app/$b"
done
tar --format=ustar -czf "$HERE/build/payload/payload.tar.gz" runtime app
cd "$HERE"
mv build/payload payload_tmp && mkdir -p payload && mv payload_tmp/payload.tar.gz payload/ && rmdir payload_tmp
echo "payload: $(du -h payload/payload.tar.gz | cut -f1), bundle $BUNDLE"
GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath \
  -ldflags "-s -w -X main.bundleVersion=$BUNDLE -H=windowsgui" -o dist/ElfBuddy.exe .
GOOS=linux  GOARCH=amd64 CGO_ENABLED=0 go build -trimpath \
  -ldflags "-s -w -X main.bundleVersion=$BUNDLE" -o dist/ElfBuddy-linux .
ls -la dist/ElfBuddy.exe
