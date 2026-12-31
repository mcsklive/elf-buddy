#!/bin/bash
# Functional test for the launcher: build the same payload with a linux runtime
# and run the real extraction + start path on this machine.
#
# This is not a mock: the binary produced here is the same launcher.go, with the
# same bundle rules, only the payload holds /usr/bin/python3 instead of a Windows
# python. It proves unpack(), the marker logic, "never overwrite the user's file",
# interpreter choice, and that a crash reaches elfbuddy.log.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PACK="${1:-$HERE/../ElfBuddy}"
cd "$HERE"   # go build needs the module directory
WORK="$(mktemp -d)"
fail=0
ok()   { printf '  ok   %s\n' "$1"; }
no()   { printf '  FAIL %s\n' "$1"; fail=1; }

build_fake_runtime() {  # a runtime dir that works on linux
  local r="$1/python"
  mkdir -p "$r/tcl/tcl8.6" "$r/tcl/tk8.6"
  echo '#!/bin/sh
exec python3 "$@"' > "$r/pythonw.exe"
  echo '#!/bin/sh
echo "CONSOLE RUN $*" >&2
exec python3 "$@"' > "$r/python.exe"
  chmod +x "$r/pythonw.exe" "$r/python.exe"
}

rm -rf "$HERE/fakeroot"; build_fake_runtime "$HERE/fakeroot"
# start from a clean stage: a leftover build/ from build_exe.sh would leave the real
# Windows runtime in place of the fake one and the launcher would then try to exec a PE
rm -rf "$HERE/build" "$HERE/payload"
mkdir -p "$HERE/payload" "$HERE/build/stage"
cp -a "$HERE/fakeroot/python" "$HERE/build/stage/runtime"
mkdir -p "$HERE/build/stage/app"
cp -a "$PACK"/. "$HERE/build/stage/app/"
rm -rf "$HERE/build/stage/app/elfbuddy.log" "$HERE/build/stage/app/elfbuddy.pid" \
      "$HERE/build/stage/app/elfbuddy_state.json" "$HERE/build/stage/app/__pycache__" \
      "$HERE/build/stage/app/ElfBuddy.exe" "$HERE/build/stage/app/runtime"
tar --format=ustar -czf "$HERE/payload/payload.tar.gz" -C "$HERE/build/stage" runtime app
go build -ldflags "-X main.bundleVersion=test-1" -o "$WORK/elfbuddy" .
rm -rf "$HERE/fakeroot"

echo "first run unpacks and starts the real ElfBuddy.py"
mkdir -p "$WORK/home" && cp "$WORK/elfbuddy" "$WORK/home/ElfBuddy.exe"
(cd "$WORK/home" && timeout 240 xvfb-run -a -s "-screen 0 1280x900x24" ./ElfBuddy.exe --selftest > "$WORK/out1.txt" 2>&1)
grep -q "SELFTEST OK" "$WORK/out1.txt" && ok "SELFTEST OK through the launcher" || { no "no SELFTEST OK"; tail -5 "$WORK/out1.txt"; }
[ -f "$WORK/home/ElfBuddy.py" ] && ok "app files landed next to the exe" || no "ElfBuddy.py missing"
[ -f "$WORK/home/poses/hello.png" ] && ok "poses unpacked" || no "poses missing"
[ -x "$WORK/home/runtime/pythonw.exe" ] && ok "runtime unpacked" || no "runtime missing"
[ -f "$WORK/home/.elfbuddy_bundle" ] && [ "$(cat "$WORK/home/.elfbuddy_bundle")" = "test-1" ] \
  && ok "version marker written" || no "marker missing/wrong"
grep -q "unpacked: runtime/" "$WORK/home/elfbuddy.log" && ok "the unpack is recorded in elfbuddy.log" || no "no log line"

echo "the user's own files survive an update"
echo "size=tiny" > "$WORK/home/settings.txt"; : > "$WORK/home/poses/mine.png"
tar --format=ustar -czf "$HERE/payload/payload.tar.gz" -C "$HERE/build/stage" runtime app
go build -ldflags "-X main.bundleVersion=test-2" -o "$WORK/elfbuddy2" .
cp "$WORK/elfbuddy2" "$WORK/home/ElfBuddy.exe"
(cd "$WORK/home" && timeout 240 xvfb-run -a -s "-screen 0 1280x900x24" ./ElfBuddy.exe --selftest > "$WORK/out2.txt" 2>&1)
grep -q "SELFTEST OK" "$WORK/out2.txt" && ok "still starts after the version bump" || no "second run failed"
[ "$(cat "$WORK/home/settings.txt")" = "size=tiny" ] && ok "settings.txt the user edited was kept" || no "settings.txt was overwritten"
[ -f "$WORK/home/poses/mine.png" ] && ok "a pose the user added is still there" || no "user pose lost"
[ "$(cat "$WORK/home/.elfbuddy_bundle")" = "test-2" ] && ok "marker upgraded to the new version" || no "marker not updated"

echo "console mode is chosen for text commands"
mkdir -p "$WORK/home2" && cp "$WORK/elfbuddy" "$WORK/home2/ElfBuddy.exe"
(cd "$WORK/home2" && timeout 120 ./ElfBuddy.exe --version > "$WORK/out3.txt" 2>&1)
grep -q "CONSOLE RUN" "$WORK/out3.txt" && ok "--version went through python.exe (console)" || { no "wrong interpreter"; cat "$WORK/out3.txt"; }

echo "a crash is written to the log instead of vanishing"
mkdir -p "$WORK/home3" && cp "$WORK/elfbuddy" "$WORK/home3/ElfBuddy.exe"
(cd "$WORK/home3" && timeout 120 ./ElfBuddy.exe --selftest >/dev/null 2>&1; true)
mv "$WORK/home3/runtime/pythonw.exe" "$WORK/home3/runtime/pythonw.exe.bak"
printf '#!/bin/sh\necho "boom on stderr" >&2\nexit 3\n' > "$WORK/home3/runtime/pythonw.exe"
chmod +x "$WORK/home3/runtime/pythonw.exe"
# the marker still matches, so no re-unpack happens and our broken interpreter stays
(cd "$WORK/home3" && timeout 120 ./ElfBuddy.exe > /dev/null 2>&1); rc=$?
[ "$rc" != "0" ] && ok "the launcher exits non-zero when the program fails (rc=$rc)" || no "failure was swallowed"
grep -q "boom on stderr" "$WORK/home3/elfbuddy.log" && ok "the child's stderr reached elfbuddy.log" || { no "crash output lost"; tail -6 "$WORK/home3/elfbuddy.log"; }

echo "read-only folder falls back somewhere writable"
mkdir -p "$WORK/home4" && cp "$WORK/elfbuddy" "$WORK/home4/ElfBuddy.exe" && chmod a-w "$WORK/home4"
( cd "$WORK/home4" && LOCALAPPDATA="$WORK/locals" timeout 240 ./ElfBuddy.exe --selftest > "$WORK/out4.txt" 2>&1 )
chmod u+w "$WORK/home4"
[ -f "$WORK/locals/ElfBuddy/ElfBuddy.py" ] && ok "used LOCALAPPDATA/ElfBuddy" || { no "fallback folder not used"; cat "$WORK/out4.txt"; }
[ ! -f "$WORK/home4/runtime/pythonw.exe" ] && ok "nothing was written into the read-only folder" || no "wrote into a read-only dir"

rm -rf "$HERE/payload" "$HERE/build" "$WORK"
[ "$fail" = 0 ] && echo "LAUNCHER TESTS PASSED" || echo "LAUNCHER TESTS FAILED"
exit $fail
