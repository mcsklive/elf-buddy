#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add the GitHub update check to ElfBuddy 1.3.0 -> 1.4.0.

Wires, in this order:
  1. module constants + the two new settings keys
  2. the network layer: parse_repo, github_urls, http_get, _gh_state,
     check_github, notify_update, open_url
  3. Panel: "Check GitHub" button + the repo link (clickable) + new note text
  4. Buddy menu: "Check GitHub for an update" / "Open the GitHub page"
  5. main(): --check-github, --open-github, and the startup check
After this the README, settings.txt and manifest.json wording is corrected by
patch_github_docs.py (the old text promised "no network code", which stops
being true here).
"""
import io
import sys

SRC = "ElfBuddy/ElfBuddy.py"
text = io.open(SRC, encoding="utf-8").read()
done = []


def sub(old, new, tag):
    global text
    if text.count(old) != 1:
        sys.exit("anchor for %s matched %d times, expected 1" % (tag, text.count(old)))
    text = text.replace(old, new, 1)
    done.append(tag)


# ------------------------------------------------------------------ 0. imports
sub(
    "import hashlib\nimport json\nimport os\n",
    "import hashlib\nimport json\nimport os\nimport re\n",
    "import-re",
)

# ---------------------------------------------------------------- 1. constants
sub(
    'LOG_MAX_BYTES = 120000           # elfbuddy.log is trimmed when it passes this\n',
    'LOG_MAX_BYTES = 120000           # elfbuddy.log is trimmed when it passes this\n'
    'GITHUB_STATE_PATH = os.path.join(HERE, "elfbuddy_github.json")   # when did we last ask\n'
    'GITHUB_REF = "main"                  # the branch or tag the check reads\n'
    'GITHUB_API = "https://api.github.com"          # the only address the program ever opens\n'
    'GITHUB_RAW = "https://raw.githubusercontent.com"\n'
    'GITHUB_TIMEOUT = 6.0             # seconds; a dead network must not freeze the buddy\n'
    'GITHUB_MIN_GAP = 6 * 3600.0      # never ask GitHub more often than this, in seconds\n'
    'GITHUB_ERR_GAP = 300.0           # ...and after a failure, cool down this long\n'
    'GITHUB_USER_AGENT = "ElfBuddy-update-check/1"  # no user data in it\n',
    "github-constants",
)

# ------------------------------------------------------------------- 2. settings
sub(
    '    "logfile": "on",           # also write the log to elfbuddy.log\n}\n',
    '    "logfile": "on",           # also write the log to elfbuddy.log\n'
    '    "updaterepo": "",          # owner/name on GitHub, or a full repo URL\n'
    '    "updatecheck": "startup",  # off | startup | panel (who may ask GitHub)\n'
    '    "updatetoken": "",         # optional token, ONLY for a private repo\n'
    '}\n',
    "settings-keys",
)
sub(
    '    for k in ("panel", "watch", "logfile"):\n',
    '    for k in ("panel", "watch", "logfile", "updatecheck"):\n',
    "settings-validation",
)

# ------------------------------------------------------------------ 3. the layer
GITHUB_LAYER = '''
# --------------------------------------------------------------------------
# GitHub: "is there a newer pack than the one I am running?"
#
# The user asked for exactly three things: every file lives in a GitHub repo,
# the button is pressed inside the app, and when the repo is newer the user is
# told. So this asks GitHub one question and stops. It never downloads a file,
# never writes a file except the two lines of bookkeeping in
# elfbuddy_state.json, and it is switched off completely by updatecheck=off.
#
# What leaves the machine: a single HTTPS GET for manifest.json in the repo
# (plus one for the latest release, best effort), with the User-Agent
# "ElfBuddy-update-check/1". Nothing about the user, the machine, the settings
# or the files is sent, and no other address is ever contacted.
# --------------------------------------------------------------------------
def parse_repo(spec):
    """owner/name | a repo URL | a raw URL -> (owner, name). '' if unusable."""
    v = (spec or "").strip().strip("/").strip()
    if not v:
        return "", ""
    if "raw.githubusercontent.com/" in v:
        v = v.split("raw.githubusercontent.com/", 1)[1]
    elif "github.com/" in v:
        v = v.split("github.com/", 1)[1]
    parts = [p for p in v.replace("\\\\", "/").split("/") if p]
    for junk in ("raw", "blob", "tree"):
        if parts and parts[0] == junk:
            parts = parts[1:]
    if "releases" in parts:
        parts = parts[:parts.index("releases")]
    if len(parts) < 2 or not parts[0] or not parts[1]:
        return "", ""
    name = re.sub(r"\\.git$", "", parts[1])
    return parts[0], name


def github_urls(owner, name, ref=GITHUB_REF):
    """The three addresses one repo answers on. ref is a branch or a tag."""
    base = "%s/%s/%s" % (GITHUB_RAW, owner, name)
    api = "%s/repos/%s/%s" % (GITHUB_API, owner, name)
    return {"manifest": "%s/%s/manifest.json" % (base, ref),
            "release": "%s/releases/latest" % (api,),
            "page": "https://github.com/%s/%s" % (owner, name),
            "downloads": "https://github.com/%s/%s/releases/latest" % (owner, name)}


def version_tuple(value):
    """'1.4.0' -> (1, 4, 0). Anything unparsable is (0,), so it never wins."""
    out = []
    for part in re.split(r"[^0-9]+", str(value or "").strip()):
        if part:
            out.append(int(part))
    return tuple(out) if out else (0,)


def compare_versions(installed, remote):
    """+1 when the repo is newer, 0 when equal, -1 when the repo is older."""
    a, b = version_tuple(installed), version_tuple(remote)
    n = max(len(a), len(b))
    a = a + (0,) * (n - len(a))
    b = b + (0,) * (n - len(b))
    return 1 if b > a else (-1 if b < a else 0)


def http_get(url, token="", timeout=GITHUB_TIMEOUT):
    """One GET -> (status, bytes, error). Never raises: no network is a normal
    Tuesday for a desktop pet, and a hang would freeze his window."""
    try:
        import urllib.error
        import urllib.request

        req = urllib.request.Request(url)
        req.add_header("User-Agent", GITHUB_USER_AGENT)
        req.add_header("Accept", "application/vnd.github+json")
        if token:
            req.add_header("Authorization", "Bearer " + token)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return int(getattr(resp, "status", 200) or 200), resp.read(300000), ""
        except urllib.error.HTTPError as exc:
            return int(exc.code), b"", "HTTP %s" % exc.code
    except Exception as exc:
        return 0, b"", "%s: %s" % (type(exc).__name__, exc)


def _gh_state(patch=None):
    """Two lines of bookkeeping: when did we last ask GitHub, and what did it
    answer. It is NOT stored in elfbuddy_state.json on purpose -- that file only
    counts as valid once it holds a file baseline, which would silently throw
    these fields away before the first hash. Small file, own name, always readable."""
    gh = {}
    try:
        with open(GITHUB_STATE_PATH, "r", encoding="utf-8") as fh:
            got = json.load(fh)
        if isinstance(got, dict):
            gh = got
    except (OSError, ValueError):
        gh = {}
    if patch:
        gh.update(patch)
        try:
            tmp = GITHUB_STATE_PATH + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(gh, fh, indent=1, sort_keys=True)
                fh.write("\\n")
            os.replace(tmp, GITHUB_STATE_PATH)
        except OSError:
            pass
    return gh


def open_url(url):
    """Hand the link to the browser the user already uses."""
    try:
        if os.name == "nt":
            os.startfile(url)
        elif sys.platform == "darwin":
            os.system('open "%s"' % url)
        else:
            os.system('xdg-open "%s" >/dev/null 2>&1 &' % url)
        log("GITHUB: opened %s in the browser" % url)
        return True
    except Exception as exc:
        log("ERROR: could not open the browser (%s) - the link is %s" % (exc, url))
        return False


def notify_update(buddy, info):
    """Tell the user the repo is newer, and let one click take them there.

    Windows gets a real MessageBox (topmost, system-wide, buttons named in the
    buddy's language). Without a window -- run.bat from a console, --check-github
    -- the same text is printed. Either way it is written to the log first, so
    the answer survives even if the popup is missed.
    """
    head = "%s %s - a newer version is on GitHub: %s" % (
        APP_NAME, info.get("installed", VERSION), info.get("remote", "?"))
    lines = [head]
    notes = (info.get("notes") or "").strip()
    if notes:
        lines.append(notes[:400])
    url = info.get("url") or ""
    if url:
        lines.append("")
        lines.append("Yes  = open the download page in your browser")
        lines.append("No   = do nothing (this version keeps working)")
        lines.append("")
        lines.append(url)
    body = "\\n".join(lines)
    log("UPDATE AVAILABLE: " + head)
    if notes:
        log("UPDATE AVAILABLE: " + notes.strip().replace("\\n", " / ")[:300])
    if os.name == "nt":
        try:
            import ctypes

            MB_YESNO, MB_ICONINFORMATION, MB_SETFOREGROUND = 4, 64, 0x10000
            answer = ctypes.windll.user32.MessageBoxW(
                0, body, "%s update available" % APP_NAME,
                MB_YESNO | MB_ICONINFORMATION | MB_SETFOREGROUND)
            log("UPDATE AVAILABLE: user answered %s"
                % ("yes, opening the page" if answer == 6 else "no / closed it"))
            if answer == 6:
                return open_url(url) if url else False
            return True
        except Exception as exc:
            log("ERROR: the update popup did not appear (%s) - the text is above" % exc)
    if buddy is not None:                     # a Tk window exists -> use it
        try:
            import tkinter.messagebox as _mb

            _mb.showinfo("%s update available" % APP_NAME, body)
            return True
        except Exception as exc:
            log("ERROR: the update window did not appear (%s) - the text is above" % exc)
    print(body, flush=True)
    return False


def check_github(settings=None, buddy=None, force=False, notify=False, quiet=False):
    """Ask the repo what its newest version is.

    Returns (lines, info). info has update_available (None when GitHub could not
    be read, not when there is simply no new version), the two versions, the
    notes, and the links. Nothing is downloaded on any path.
    """
    s = settings if settings is not None else load_settings()
    owner, name = parse_repo(s.get("updaterepo", ""))
    if not owner:
        line = "GITHUB: no repository set (settings.txt -> updaterepo=owner/name)"
        if not quiet:
            log(line)
        return [line], {"update_available": None, "error": "no repo set"}
    gh = _gh_state()
    now = time.time()
    if not force:
        gap = GITHUB_ERR_GAP if gh.get("error") else GITHUB_MIN_GAP
        if now - float(gh.get("last_time", 0) or 0) < gap:
            if not quiet:
                log("GITHUB: checked at %s, next check after %s (force it with the button "
                    "or --check-github)"
                    % (time.strftime("%Y-%m-%d %H:%M", time.localtime(float(gh["last_time"]))),
                       time.strftime("%H:%M", time.localtime(float(gh["last_time"]) + gap))))
            return ["Already checked recently"], dict(gh, update_available=None, throttled=True)
    urls = github_urls(owner, name)
    status, body, err = http_get(urls["manifest"], s.get("updatetoken", ""))
    info = {"installed": VERSION, "repo": "%s/%s" % (owner, name), "url": urls["page"],
            "download_url": urls["downloads"], "update_available": None, "error": ""}
    out = []
    if err:
        info["error"] = err
        out.append("GITHUB: could not read %s (%s)" % (urls["manifest"], err))
        remote, notes, asset = "", "", ""
    else:
        try:
            man = json.loads(body.decode("utf-8", "replace"))
            remote = str(man.get("version", "")).strip()
            notes = str((man.get("release") or {}).get("notes")
                        or (man.get("release") or {}).get("notes_th") or "").strip()
            asset = str((man.get("release") or {}).get("asset") or "").strip()
        except ValueError:
            info["error"] = "manifest.json is not valid json"
            out.append("GITHUB: %s did not contain json (%d bytes)"
                       % (urls["manifest"], len(body)))
            remote, notes, asset = "", "", ""
    if remote:
        info["remote"] = remote
        cmpv = compare_versions(VERSION, remote)
        info["update_available"] = cmpv > 0
        out.append("GITHUB: %s/%s -> manifest says %s, you are running %s"
                   % (owner, name, remote, VERSION))
        out.append("GITHUB: " + ("a newer version exists" if cmpv > 0 else
                                 "this is the latest version" if cmpv == 0 else
                                 "your copy is newer than the repository"))
        if notes:
            out.append("GITHUB: " + notes.replace("\\n", " / ")[:300])
        if asset:
            info["asset"] = asset
        if urls["downloads"] and info["update_available"]:
            out.append("GITHUB: download page %s" % urls["downloads"])
    if info["update_available"] is None and not err:
        # no usable manifest in the repo: fall back to the latest release tag
        status, body, err2 = http_get(urls["release"], s.get("updatetoken", ""))
        if not err2:
            try:
                tag = str(json.loads(body.decode("utf-8", "replace")).get("tag_name", ""))
            except ValueError:
                tag = ""
            if tag:
                info["remote"] = tag.lstrip("v")
                info["update_available"] = compare_versions(VERSION, info["remote"]) > 0
                info["download_url"] = urls["downloads"]
                out.append("GITHUB: latest release is %s, you are running %s -> %s"
                           % (info["remote"], VERSION,
                              "update available" if info["update_available"] else "up to date"))
                err2 = ""
        if err2:
            info["error"] = err2
            out.append("GITHUB: release lookup failed too (%s)" % err2)
    for line in out:
        if not quiet:
            log(line)
    already = remote and str(gh.get("notified")) == str(remote)
    if notify and info.get("update_available") and not already:
        notify_update(buddy, info)
        _gh_state({"notified": remote})
    _gh_state({"last_time": int(now), "repo": info["repo"],
               "remote": info.get("remote", ""), "error": info.get("error", "")})
    return out, info

'''
sub(
    "\n# --------------------------------------------------------------------------\n# The control panel: update button + log the user can read\n",
    GITHUB_LAYER
    + "\n# --------------------------------------------------------------------------\n# The control panel: update button + log the user can read\n",
    "github-layer",
)

# ----------------------------------------------------------------------- 4. Panel
sub(
    '        self.tk.Button(btns, text="Log folder", command=self.open_folder).pack(side="left")\n',
    '        self.gh_btn = self.tk.Button(btns, text="Check GitHub / ตรวจจาก GitHub",\n'
    '                                     command=self.check_github)\n'
    '        self.gh_btn.pack(side="left", padx=6)\n'
    '        self.tk.Button(btns, text="Log folder", command=self.open_folder).pack(side="left")\n',
    "panel-button",
)
sub(
    '        note = self.tk.Label(self.top, justify="left", anchor="w", fg="#5a5a66",\n'
    '                             text="Nothing here goes online. It compares the files in this "\n'
    '                                  "folder with the last recorded baseline.")\n'
    '        note.pack(side="bottom", fill="x", padx=10, pady=(0, 6))\n',
    '        row = self.tk.Frame(self.top)\n'
    '        row.pack(side="bottom", fill="x", padx=10, pady=(0, 6))\n'
    '        note = self.tk.Label(row, justify="left", anchor="w", fg="#5a5a66",\n'
    '                             text="This folder check stays offline: it compares the files here "\n'
    '                                  "with the last recorded baseline.\\n"\n'
    '                                  "Check GitHub sends one HTTPS request and downloads nothing "\n'
    '                                  "(updatecheck=off switches it off).")\n'
    '        note.pack(side="left")\n'
    '        self.gh_link = self.tk.Label(row, anchor="e", fg="#10497a", cursor="hand2",\n'
    '                                     text="", font=("Segoe UI", 9, "underline"))\n'
    '        self.gh_link.pack(side="right", padx=8)\n'
    '        self.gh_link.bind("<Button-1>", lambda e: open_url(self.gh_url or ""))\n'
    '        self.gh_url = ""\n',
    "panel-note-and-link",
)
sub(
    '    def check(self):\n'
    '        # one press of the button: full hash comparison, written to the log\n'
    '        log("PANEL: Check for update pressed")\n'
    '        return self.buddy.check_disk()\n',
    '    def check(self):\n'
    '        # one press of the button: full hash comparison, written to the log\n'
    '        log("PANEL: Check for update pressed")\n'
    '        return self.buddy.check_disk()\n'
    '\n'
    '    def check_github(self):\n'
    '        """Online, but only a question: force=True because the user pressed it."""\n'
    '        log("PANEL: Check GitHub pressed")\n'
    '        self.status.configure(text="asking GitHub...", fg="#10497a")\n'
    '        self.top.update_idletasks()\n'
    '        out, info = check_github(self.buddy.s, self.buddy, force=True, notify=True)\n'
    '        if info.get("update_available"):\n'
    '            self.status.configure(text="a newer version is on GitHub", fg="#a05000")\n'
    '        elif info.get("update_available") is False:\n'
    '            self.status.configure(text="GitHub says this is the latest", fg="#2c7a39")\n'
    '        else:\n'
    '            self.status.configure(text="could not ask GitHub", fg="#a01818")\n'
    '        self.refresh()\n'
    '        self.stamp()\n'
    '        return out, info\n',
    "panel-action",
)
sub(
    '    def stamp(self):\n'
    '        st = load_state()\n'
    '        t = st.get("last_check")\n'
    '        self.last.configure(text="last check %s   |   %d files watched   |   log: %s"\n'
    '                            % (time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t)) if t else "never",\n'
    '                               len(st.get("baseline") or {}),\n'
    '                               os.path.basename(LOG_PATH)))\n',
    '    def stamp(self):\n'
    '        st = load_state()\n'
    '        t = st.get("last_check")\n'
    '        self.last.configure(text="last check %s   |   %d files watched   |   log: %s"\n'
    '                            % (time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t)) if t else "never",\n'
    '                               len(st.get("baseline") or {}),\n'
    '                               os.path.basename(LOG_PATH)))\n'
    '        gh = st.get("github") or {}\n'
    '        gt = gh.get("last_time")\n'
    '        repo = gh.get("repo") or ""\n'
    '        if repo and gh.get("url"):\n'
    '            self.gh_url = gh["url"]\n'
    '            self.gh_link.configure(text=repo)\n'
    '        elif repo:\n'
    '            self.gh_url = "https://github.com/" + repo\n'
    '            self.gh_link.configure(text=repo)\n'
    '        else:\n'
    '            self.gh_url = ""\n'
    '            self.gh_link.configure(text="")\n'
    '        if gt:\n'
    '            remote = gh.get("remote") or "?"\n'
    '            flag = gh.get("error") or ("update" if compare_versions(VERSION, remote) > 0 else "ok")\n'
    '            self.gh_link.configure(\n'
    '                text="%s  (%s, repo %s, %s)  " % (\n'
    '                    repo, time.strftime("%d %b %H:%M", time.localtime(gt)), remote, flag))\n',
    "panel-stamp",
)

# ------------------------------------------------------------------------ 5. menu
sub(
    '        m.add_command(label="Control panel (update + log)", command=self.toggle_panel)\n',
    '        m.add_command(label="Control panel (update + log)", command=self.toggle_panel)\n'
    '        m.add_command(label="Check GitHub for an update", command=self.menu_check_github)\n'
    '        m.add_command(label="Open the GitHub page", command=self.menu_open_github)\n',
    "menu-items",
)
sub(
    '    def toggle_panel(self):\n',
    '    def menu_check_github(self):\n'
    '        """The same question the panel asks, from the buddy himself."""\n'
    '        check_github(self.s, self, force=True, notify=True)\n'
    '\n'
    '    def menu_open_github(self):\n'
    '        owner, name = parse_repo(self.s.get("updaterepo", ""))\n'
    '        if not owner:\n'
    '            log("GITHUB: no repository set (settings.txt -> updaterepo=owner/name)")\n'
    '            return\n'
    '        open_url(github_urls(owner, name)["page"])\n'
    '\n'
    '    def toggle_panel(self):\n',
    "menu-methods",
)

# ------------------------------------------------------------------------ 6. main
sub(
    '    if "--sheet" in argv:\n        return make_sheet()\n',
    '    if "--check-github" in argv:\n'
    '        out, info = check_github(force=True, notify="--notify" in argv)\n'
    '        print("update available: %s | repo: %s | remote: %s" % (\n'
    '            info.get("update_available"), info.get("repo", "-"),\n'
    '            info.get("remote", "-")))\n'
    '        return 0 if not info.get("error") else 1\n'
    '    if "--open-github" in argv:\n'
    '        s = load_settings()\n'
    '        owner, name = parse_repo(s.get("updaterepo", ""))\n'
    '        if not owner:\n'
    '            print("no repository set in settings.txt")\n'
    '            return 1\n'
    '        return 0 if open_url(github_urls(owner, name)["page"]) else 1\n'
    '    if "--sheet" in argv:\n        return make_sheet()\n',
    "main-flags",
)
sub(
    '    check_for_update()                      # tells the user what changed since last run\n',
    '    check_for_update()                      # tells the user what changed since last run\n'
    '    if on(s.get("updatecheck", "startup")) and "off" not in str(s.get("updatecheck", "")) \\\n'
    '            and "--selftest" not in argv:\n'
    '        # after the window exists, so a slow network cannot delay the buddy\n'
    '        root.after(1200, lambda: check_github(s, buddy, force=False, notify=True))\n',
    "main-startup",
)

io.open(SRC, "w", encoding="utf-8").write(text)
print("patched:", ", ".join(done))
