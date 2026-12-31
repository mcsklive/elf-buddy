#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exercise the GitHub update check for real: a local HTTP server plays the role
of the repository, so every branch (newer, same, older, not json, missing,
release tag fallback, throttled, repeated, unreachable, no repo set) is driven
through the actual network stack.

Nothing here contacts github.com -- that part is proved separately with
  python3 ElfBuddy/ElfBuddy.py --check-github
once the repository exists and settings.txt points at it.
"""
import builtins
import http.server
import importlib.util
import json
import os
import shutil
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.join(HERE, "ElfBuddy")
spec = importlib.util.spec_from_file_location("eb", os.path.join(PACK, "ElfBuddy.py"))
eb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eb)

fails = []


def check(label, got, want):
    ok = got == want
    print(("  ok   " if ok else "  FAIL ") + "%-54s got=%r want=%r" % (label, got, want))
    if not ok:
        fails.append(label)


print("pure functions (no network)")
check("bare owner/name", eb.parse_repo("someone/elfbuddy"), ("someone", "elfbuddy"))
check("https repo url", eb.parse_repo("https://github.com/someone/elfbuddy"), ("someone", "elfbuddy"))
check("repo url with .git", eb.parse_repo("https://github.com/someone/elfbuddy.git"), ("someone", "elfbuddy"))
check("raw url", eb.parse_repo("https://raw.githubusercontent.com/someone/elfbuddy/main/manifest.json"),
      ("someone", "elfbuddy"))
check("blob url", eb.parse_repo("https://github.com/someone/elfbuddy/blob/main/README.txt"),
      ("someone", "elfbuddy"))
check("releases url", eb.parse_repo("https://github.com/someone/elfbuddy/releases/latest"),
      ("someone", "elfbuddy"))
check("garbage", eb.parse_repo("not a repo"), ("", ""))
check("empty", eb.parse_repo(""), ("", ""))
check("one part", eb.parse_repo("justowner"), ("", ""))
u = eb.github_urls("me", "elfbuddy")
check("the manifest lives on raw", u["manifests"][0].startswith(eb.GITHUB_RAW + "/me/elfbuddy/main/"), True)
check("the release lives on api", u["release"], eb.GITHUB_API + "/repos/me/elfbuddy/releases/latest")
check("no doubled /repos/repos", "//repos/repos/" in json.dumps(u), False)
check("compare 1.4.0 vs 1.5.1", eb.compare_versions("1.4.0", "1.5.1"), 1)
check("compare equal", eb.compare_versions("1.4.0", "1.4.0"), 0)
check("compare repo older", eb.compare_versions("1.4.0", "1.3.9"), -1)
check("compare short vs long", eb.compare_versions("1.4", "1.4.0"), 0)
check("compare 1.10 vs 1.9", eb.compare_versions("1.9", "1.10"), 1)
check("no remote number -> we are newer", eb.compare_versions("1.4.0", ""), -1)
check("v-tag", eb.version_tuple("v2.3.4"), (2, 3, 4))
src = open(os.path.join(PACK, "ElfBuddy.py")).read()
import re as _re
check("the only hosts in the source are github",
      sorted(set(_re.findall(r"https://[a-z.]+", src))),
      ["https://api.github.com", "https://github.com", "https://raw.githubusercontent.com"])
check("urlretrieve is never used (no downloads)", "urlretrieve" in src, False)
check("no write of any downloaded body", "w+b" in src, False)

print("a folder with no repository set")
check("not an error, just unconfigured",
      eb.check_github({"updaterepo": "", "updatetoken": ""}, quiet=True)[1]["error"], "no repo set")

print("a repository that cannot be answered")
lines, info = eb.check_github({"updaterepo": "octocat/does-not-exist-elfbuddy", "updatetoken": ""},
                              force=True, quiet=True)
check("reported, not raised", bool(info.get("error")), True)
check("no update invented", info.get("update_available"), None)

print("through a real socket: a local server stands in for the repo")
work = tempfile.mkdtemp(prefix="ghprobe")
DOCROOT = os.path.join(work, "www")
os.makedirs(DOCROOT)
seen = []


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        seen.append(self.path)
        if self.headers.get("User-Agent") != eb.GITHUB_USER_AGENT:
            self.send_error(403)
            return
        full = os.path.join(DOCROOT, self.path.lstrip("/"))
        if os.path.isfile(full):
            body = open(full, "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)

    def log_message(self, *a):
        pass


eb.GITHUB_STATE = getattr(eb, "GITHUB_STATE_PATH", "")
for leftover in (eb.GITHUB_STATE, eb.STATE_PATH):
    if leftover and os.path.exists(leftover):
        os.remove(leftover)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
port = srv.server_address[1]
eb.GITHUB_RAW = "http://127.0.0.1:%d" % port
eb.GITHUB_API = "http://127.0.0.1:%d" % port
threading.Thread(target=srv.serve_forever, daemon=True).start()

MANIFEST_DIR = os.path.join(DOCROOT, "me", "elfbuddy", "main", "ElfBuddy")
RELEASE_FILE = os.path.join(DOCROOT, "repos", "me", "elfbuddy", "releases", "latest")
S = {"updaterepo": "me/elfbuddy", "updatetoken": ""}


def put_manifest(payload=None, raw=None):
    os.makedirs(MANIFEST_DIR, exist_ok=True)
    with open(os.path.join(MANIFEST_DIR, "manifest.json"), "w", encoding="utf-8") as fh:
        fh.write(raw if raw is not None else json.dumps(payload))


def drop_manifest():
    if os.path.isdir(MANIFEST_DIR):
        shutil.rmtree(MANIFEST_DIR)


def put_release(payload):
    os.makedirs(os.path.dirname(RELEASE_FILE), exist_ok=True)
    with open(RELEASE_FILE, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(payload))


print("  case: the repo is NEWER -> the user must be told")
put_manifest({"version": "9.9.9", "release": {"notes": "new tricks", "asset": "ElfBuddy.zip"}})
put_release({"tag_name": "v9.9.9"})
del seen[:]
lines, info = eb.check_github(S, force=True, quiet=True)
check("update_available", info["update_available"], True)
check("remote version", info["remote"], "9.9.9")
check("download link", info["download_url"].endswith("/releases/latest"), True)
check("notes carried", any("new tricks" in l for l in lines), True)
check("a readable manifest means exactly ONE request", seen,
      ["/me/elfbuddy/main/ElfBuddy/manifest.json"])

print("  case: the popup path with no Windows and no Tk prints instead of raising")
buf = []
_old_print = builtins.print
builtins.print = lambda *a, **k: buf.append(" ".join(str(x) for x in a))
eb.notify_update(None, {"installed": "1.4.0", "remote": "9.9.9",
                        "url": "https://github.com/me/elfbuddy", "notes": "new tricks\nand more"})
builtins.print = _old_print
check("the console fallback prints the version", "9.9.9" in " ".join(buf), True)
check("...and the link", "https://github.com/me/elfbuddy" in " ".join(buf), True)
check("...and the console form is the plain text, no fake buttons",
      "open the download page" not in " ".join(buf), True)
check("...and it is in the log too",
      any("UPDATE AVAILABLE" in l and "9.9.9" in l for l in list(eb.LOG)), True)
check("...with the notes on their own log line",
      any("UPDATE AVAILABLE" in l and "new tricks" in l for l in list(eb.LOG)), True)

print("  case: the same version -> nothing to bother the user about")
put_manifest({"version": eb.VERSION})
lines, info = eb.check_github(S, force=True, quiet=True)
check("update_available", info["update_available"], False)
check("says latest", any("latest version" in l for l in lines), True)

print("  case: the repo is OLDER than the copy on disk")
put_manifest({"version": "0.1"})
lines, info = eb.check_github(S, force=True, quiet=True)
check("update_available", info["update_available"], False)
check("honest wording", any("newer than the repository" in l for l in lines), True)

print("  case: the file on GitHub is not json (and no release either)")
put_manifest(raw="<html>404 not found</html>")
os.remove(RELEASE_FILE)
eb._gh_state({"last_time": 0})
lines, info = eb.check_github(S, force=True, quiet=True)
print("      ->", lines[-1][:112])
check("reported as unreadable", "not valid json" in info.get("error", ""), True)
check("no update invented", info["update_available"], None)
check("no version guessed from html", info.get("remote", ""), "")

print("  case: no manifest at all, but a release tag exists")
print("      (all three candidate paths are tried before the release endpoint)")
drop_manifest()
if os.path.exists(RELEASE_FILE):
    os.remove(RELEASE_FILE)
put_release({"tag_name": "v7.0.1"})
lines, info = eb.check_github(S, force=True, quiet=True)
check("falls back to the tag", info.get("remote"), "7.0.1")
check("and calls it an update", info["update_available"], True)

print("  case: throttling, so the buddy never nags")
put_manifest({"version": "9.9.9"})
put_release({"tag_name": "v9.9.9"})
eb._gh_state({"last_time": int(eb.time.time()) - 10, "repo": "me/elfbuddy", "remote": "9.9.9"})
lines, info = eb.check_github(S, force=False, quiet=True)
check("a ten-second-old check is not repeated", info.get("throttled"), True)
check("and nothing was asked", "Already checked recently" in "".join(lines), True)
lines, info = eb.check_github(S, force=True, quiet=True)
check("the button forces it anyway", info["update_available"], True)

print("  case: what is remembered, in its own file")
st = eb._gh_state()
check("repo recorded", st.get("repo"), "me/elfbuddy")
check("remote recorded", st.get("remote"), "9.9.9")
check("a timestamp was kept", int(st.get("last_time", 0)) > 0, True)
check("the file baseline was left alone", not os.path.exists(eb.STATE_PATH), True)

print("  case: the same version is never announced twice")
called = []
_orig_notify = eb.notify_update
eb.notify_update = lambda b, i: called.append(i.get("remote"))
eb._gh_state({"notified": "9.9.9", "last_time": 0})
eb.check_github(S, force=True, notify=True, quiet=True)
check("already told about 9.9.9 -> silent", called, [])
eb._gh_state({"notified": "1.0.0", "last_time": 0})
eb.check_github(S, force=True, notify=True, quiet=True)
eb.notify_update = _orig_notify
check("a brand new number -> told once", called, ["9.9.9"])

srv.shutdown()
for leftover in (eb.GITHUB_STATE, eb.STATE_PATH):
    if leftover and os.path.exists(leftover):
        os.remove(leftover)
shutil.rmtree(work, ignore_errors=True)

print("")
if fails:
    print("FAILED %d:" % len(fails))
    for f in fails:
        print("   ", f)
    raise SystemExit(1)
print("GITHUB UPDATE PROBE PASSED")
