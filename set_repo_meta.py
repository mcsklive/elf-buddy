#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Set the repository's About block (description, homepage, topics) and prove it took.

Everything else about v1.4.1 is already published and verified; this is the one remaining
piece of housekeeping, and it is the only GitHub write that has been failing all session:

    GET   /repos/mcsklive/elf-buddy   -> 200, permissions.admin = true
    PATCH /repos/mcsklive/elf-buddy   -> 403 Resource not accessible by personal access token

Those two lines are not a contradiction. `permissions.admin` is the role the *account* has on
the repository; a fine-grained PAT can still refuse the call because the token was created
without the **Administration** repository permission. So this script distinguishes the three
real outcomes instead of reporting one generic "failed":

    401  the token string itself is not accepted  -> bad paste, expired, or revoked
    403  authenticated, but the scope is missing  -> re-generate with Administration: write
    200  set                                      -> read back and compare, then show it
                                                      unauthenticated, because the About block
                                                      is what a stranger sees

Run it as:  GH_TOKEN=ghp_... python3 work/set_repo_meta.py [--dry-run]
The token is read from the environment only. It is never taken from argv (that lands in the
process list), never written to a file, and never placed in a URL.
"""
import json
import os
import sys
import urllib.error
import urllib.request

REPO = "mcsklive/elf-buddy"
API = "https://api.github.com"

DESCRIPTION = (
    "ElfBuddy — น้องเอลฟ์บนหน้าจอ Windows ที่สร้างจากหน้าของคุณ: 12 ท่า 13 สถานะ, 2 GIF, "
    "4 เคอร์เซอร์เอลฟ์, README ไทย/อังกฤษ ไม่ต้องติดตั้ง Python รัน ElfBuddy.exe ได้เลย "
    "/ a desktop elf buddy that checks GitHub for a newer release and only notifies you.")
HOMEPAGE = "https://github.com/mcsklive/elf-buddy/releases/latest"
TOPICS = ["desktop-pet", "windows", "python", "tkinter", "go", "single-file-exe",
          "christmas", "elf", "desktop-companion", "thai", "windows-desktop"]

assert len(DESCRIPTION) <= 350, "GitHub caps a repository description at 350 characters"
assert all(len(t) <= 35 and t == t.lower() for t in TOPICS), "topics: lowercase, 35 chars max"
assert len(TOPICS) <= 20, "GitHub accepts 20 topics"


def call(method, path, tok, payload=None):
    headers = {"Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28",
               "User-Agent": "ElfBuddy-repo-admin"}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if tok:
        headers["Authorization"] = "Bearer " + tok          # header, never the URL
    req = urllib.request.Request(API + path, method=method, headers=headers, data=data)
    try:
        with urllib.request.urlopen(req) as r:
            body = r.read().decode()
            return r.status, (json.loads(body) if body else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            return e.code, json.loads(raw)
        except ValueError:
            return e.code, {"message": raw[:200]}


def main():
    dry = "--dry-run" in sys.argv
    tok = os.environ.get("GH_TOKEN", "")
    if not tok and not dry:
        print("no GH_TOKEN in the environment; nothing to do")
        return 2

    # "topics" is NOT a parameter of PATCH /repos/{owner}/{repo}: the call answers 200 and
    # quietly drops it (measured - description and homepage landed, topics came back []).
    # Topics have their own endpoint, PUT /repos/{owner}/{repo}/topics, which replaces the
    # whole list, so it is idempotent and safe to re-run.
    payload = {"description": DESCRIPTION, "homepage": HOMEPAGE}
    print("would send:" if dry else "sending:")
    for k, v in payload.items():
        print("  %-11s %s" % (k, v if k != "description" else "%d chars" % len(v)))
    if dry:
        print("\ndry run, nothing was written")
        return 0

    st, r = call("GET", "/repos/" + REPO, tok)
    if st == 401:
        print("\n401 BAD CREDENTIALS - GitHub does not accept this token string at all.\n"
              "That is a bad paste, an expired token or a revoked one, not a permission "
              "problem.\nRegenerate and copy with the Copy button (a hand-selected copy "
              "drops characters).")
        return 3
    if st != 200:
        print("\nGET /repos failed: %s %s" % (st, str(r)[:200]))
        return 3
    perm = (r.get("permissions") or {}).get("admin")
    print("authenticated as %s | repo role admin=%s | current description=%r topics=%s"
          % (r["owner"]["login"], perm, r.get("description"), r.get("topics")))

    st, res = call("PATCH", "/repos/" + REPO, tok, payload)
    if st == 403:
        print("\n403 %s" % str(res.get("message", res))[:160])
        print("The token is valid and the account is admin, but the token itself was made\n"
              "without **Repository permissions → Administration: Read and write**.\n"
              "Fine-grained tokens: Settings → Personal access tokens → the token →\n"
              "Repository permissions → Administration → Read and write → Save/Generate,\n"
              "then paste the new value.")
        return 4
    if st != 200:
        print("\nPATCH failed: %s %s" % (st, str(res)[:200]))
        return 4
    print("PATCH 200 - description and homepage written")
    st, res = call("PUT", "/repos/" + REPO + "/topics", tok, {"names": TOPICS})
    if st == 200:
        print("PUT /topics 200 - topics written")
    else:
        print("PUT /topics FAILED %s %s" % (st, str(res)[:200]))

    st, back = call("GET", "/repos/" + REPO, tok)
    ok = {"description": DESCRIPTION, "homepage": HOMEPAGE}
    for k, want in ok.items():
        print("  %-11s %s" % (k, "ok" if back.get(k) == want else "MISMATCH: %r" % back.get(k)))
    got = sorted(back.get("topics") or [])
    print("  %-11s %s" % ("topics", "ok (%d)" % len(got) if got == sorted(TOPICS)
                          else "MISMATCH: %s" % got))

    # the About block is public, and that is the only view that matters to a stranger:
    st, pub = call("GET", "/repos/" + REPO, "")
    print("unauthenticated GET: %s | description %s | homepage %s | topics %d"
          % (st, "present" if pub.get("description") else "MISSING",
             pub.get("homepage"), len(pub.get("topics") or [])))
    return 0 if got == sorted(TOPICS) and back.get("description") == DESCRIPTION else 5


if __name__ == "__main__":
    raise SystemExit(main())
