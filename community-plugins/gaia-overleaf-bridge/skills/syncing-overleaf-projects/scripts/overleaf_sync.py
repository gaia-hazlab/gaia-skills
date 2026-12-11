#!/usr/bin/env python3
"""Keep one folder of a git repository and an Overleaf project in step through Overleaf's git remote.

    overleaf_sync.py configure --project <id or URL> --prefix <folder>   # once per repository
    overleaf_sync.py check                                             # read only
    overleaf_sync.py sync                                              # merge, push to Overleaf, commit here

configure adds the remote, sets the git user name Overleaf expects ("git") and records the folder
for that remote in this repository's git config (overleaf.<remote>.prefix; the older single key
overleaf.prefix is still read for the remote named "overleaf"). It never asks for or stores the
token: git asks the first time it talks to Overleaf; give the Overleaf git token (starts with olp_).
If git asks for the token on every run, the person sets up a git credential helper themselves; this
script never changes git configuration outside this repository. --prefix is a path relative to the
current directory. Requires git 2.26 or later.

The 'overleaf' remote is for this script only. Never run `git push overleaf` or `git pull overleaf`
in this repository: its history is unrelated to Overleaf's, so Overleaf rejects the push
("forced push prohibited") and git refuses the pull ("unrelated histories").

How sync works. A private clone of the Overleaf project lives in .git/overleaf/<remote>/clone,
next to the folder last synced with that remote (.git/overleaf/<remote>/prefix); a sync with a
different folder is refused unless --folder-moved says the folder was renamed. The sync point is
found from history: each sync leaves a record in the commit messages (the local commit
"Sync <folder> with Overleaf <hash>" and the Overleaf commit "GitHub <hash>" or "Merge Overleaf
<hash> with GitHub <hash>" name each other, with the full hash in a trailer), and the most recent
record reachable from HEAD whose two commits hold the same files is the sync point. After a
squash or rebase that record can be an old one; then local folder states newer than it that an
Overleaf commit descending from it also holds move the sync point to the newest such match, and
the sync is refused (naming both commits, for --sync-point) when the matches are ambiguous. When
nothing matches (a rebase onto a commit that changes the folder) and a later sync left a trace (a
local commit recording it, an Overleaf commit built from a local commit since rebased or squashed,
or a Sync commit in HEAD's reflog that a squash dropped), the sync is refused naming its Overleaf
commit for --sync-point; with no trace (the rebase or squash was made on another computer, or the reflog
expired), the old record is used, which can undo a removal made since. Otherwise a branch switch,
a reset, a squash, a second computer or a fresh clone does not make the script mistake old files
for new edits; a local revert is sent to Overleaf and an Overleaf "restore earlier version" comes
here. With no record, the newest folder state that some Overleaf commit
holds is used, and the sync is refused the same way when a newer Overleaf commit holds an older
folder state. From the sync point, git applies this folder's committed files, merges Overleaf's
current head (a three-way merge: edits on both sides are combined; the same lines changed on
both sides stop the sync with nothing changed), pushes the result to Overleaf as an ordinary
push, and commits it here. Overleaf refuses force pushes. Symbolic links and submodules, on
either side, stop the sync before anything is copied: Overleaf stores plain files.
With no earlier sync, the first sync keeps files that exist only on Overleaf (such as an uploaded
class file), replaces or drops Overleaf's main.tex only when it is the untouched starter of a blank
project (the first Overleaf commit holds main.tex alone, with an empty document body), and refuses
if any other file exists on both sides with different content, or if no file other than a class,
style or bibliography file (.cls, .bst, .sty, .bib, which two papers for one journal share)
exists on both sides and Overleaf holds a .tex file other than that starter (another paper),
unless --replace-overleaf is given.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

if sys.version_info < (3, 9):
    sys.exit("Python 3.9 or later is required.")


def _git_version():
    try:
        out = subprocess.run(["git", "--version"], capture_output=True, text=True).stdout
    except OSError:
        out = ""
    m = re.search(r"(\d+)\.(\d+)", out)
    return (int(m.group(1)), int(m.group(2))) if m else None, out.strip()


_GIT_VERSION, _GIT_VERSION_TEXT = _git_version()
if _GIT_VERSION is None or _GIT_VERSION < (2, 26):
    sys.exit(f"git 2.26 or later is required (found: {_GIT_VERSION_TEXT or 'no git on PATH'}); "
             "this script uses `git rm --pathspec-from-file`, which git 2.26 added.")

PREFIX = None   # set in main() from --prefix or git config overleaf.<remote>.prefix
LINK_MODES = ("120000", "160000")   # symbolic link, submodule
# Abort an HTTP transfer that stays below 1 kB/s for 60 s instead of hanging; no effect on local commands.
NET = ["-c", "http.lowSpeedLimit=1000", "-c", "http.lowSpeedTime=60"]


def run_git(*args, cwd, check=True, stdin=None):
    r = subprocess.run(["git", *NET, *args], cwd=cwd, capture_output=True, text=True, input=stdin)
    if check and r.returncode != 0:
        sys.stderr.write(r.stderr or r.stdout)
        raise SystemExit(f"git {args[0] if args[0] != '-c' else args[2]} failed (exit {r.returncode}).")
    return r


ROOT = Path(os.path.realpath(run_git("rev-parse", "--show-toplevel", cwd=Path.cwd()).stdout.strip()))
# Shared by all worktrees of this repository.
COMMON_DIR = (ROOT / run_git("rev-parse", "--git-common-dir", cwd=ROOT).stdout.strip()).resolve()


def git(*args, cwd=ROOT, stdin=None):
    return run_git(*args, cwd=cwd, stdin=stdin).stdout


def say(msg):
    print(msg, flush=True)


def masked(url):
    """Hide all userinfo: an Overleaf token may sit in the user name or the password field."""
    p = urlsplit(url)
    if p.username is not None or p.password is not None:
        p = p._replace(netloc="***@" + (p.hostname or "") + (f":{p.port}" if p.port else ""))
    return urlunsplit(p)


def remote_url(remote):
    r = run_git("remote", "get-url", remote, cwd=ROOT, check=False)
    if r.returncode != 0:
        raise SystemExit(f"No git remote '{remote}'. Add it: git remote add {remote} https://git.overleaf.com/<project id>")
    url = r.stdout.strip()
    if "://" not in url and ":" not in url.split("/")[0] and not os.path.isabs(url):
        url = str((ROOT / url).resolve())          # a local path, used from inside the private clone
    return url


def cred_args():
    """This repository's credential.* settings, passed to git commands run in the private clone."""
    out = run_git("config", "--local", "-z", "--get-regexp", r"^credential\.", cwd=ROOT, check=False).stdout
    return [a for kv in out.split("\0") if kv for a in ("-c", "=".join(kv.split("\n", 1)))]


def remote_branch(remote):
    """Overleaf's branch: 'master' on older projects, 'main' on newer ones."""
    url = remote_url(remote)
    r = run_git("ls-remote", "--symref", remote, "HEAD", cwd=ROOT, check=False)
    if r.returncode != 0:
        sys.stderr.write(r.stderr)
        if re.search(r"could not read (username|password)", r.stderr, re.I):
            raise SystemExit(f"git has no stored Overleaf token for {masked(url)} and no terminal to ask for one. The person "
                             "runs `overleaf_sync.py check` in their own terminal and gives the olp_ token; to keep it "
                             "between runs they set up a git credential helper themselves.")
        raise SystemExit(f"Cannot reach Overleaf at {masked(url)}. Check the project id. On an authentication "
                         "error the password must be an Overleaf git token (olp_...) from the account that owns the project.")
    for line in r.stdout.splitlines():
        if line.startswith("ref:"):
            return line.split()[1].removeprefix("refs/heads/")
    return "master"


def state_dir(remote):
    return COMMON_DIR / "overleaf" / remote


def rel(paths):
    return {p[len(PREFIX) + 1:] for p in paths if p.startswith(PREFIX + "/")}


def tracked_files():
    return rel(p for p in git("ls-files", "-z", "--", PREFIX).split("\0") if p)


def clone_files(clone):
    return {p for p in git("ls-files", "-z", cwd=clone).split("\0") if p}


def fingerprint(listing):
    """Files and contents of a tree listing (`ls-tree -r -z`), ignoring file modes."""
    entries = []
    for e in listing.split("\0"):
        if e:
            meta, path = e.split("\t", 1)
            entries.append((path, meta.split()[2]))
    return tuple(sorted(entries))


def folder_states(limit=500):
    """(fingerprint, newest local commit holding it) of this folder at HEAD and at the commits in HEAD's
    history that changed it, newest first, each fingerprint once."""
    head = git("rev-parse", "HEAD").strip()
    commits = [head] + git("log", "--full-history", f"--max-count={limit}", "--format=%H", "HEAD", "--", PREFIX).split()
    states, seen = [], set()
    for c in commits:
        fp = _tree_fp(ROOT, f"{c}:{PREFIX}")
        if fp is not None and fp not in seen:
            seen.add(fp)
            states.append((fp, c))
    return states


# Sync records. Each sync leaves a pair (local commit, Overleaf commit) holding the same files:
# the local commit "Sync <folder> with Overleaf <sha>" names the Overleaf commit it copied, and the
# Overleaf commit "GitHub <sha>" or "Merge Overleaf <sha> with GitHub <sha>" names the local commit
# it was built from. Newer syncs also add a trailer with the full hash.
LOCAL_TRAILER, OVERLEAF_TRAILER = "Overleaf-Commit", "GitHub-Commit"
_SYNC_SUBJECT = re.compile(r"Sync .+ with Overleaf ([0-9a-f]{7,40})\s*$")
_GITHUB_SUBJECT = re.compile(r"(?:GitHub|Merge Overleaf [0-9a-f]+ with GitHub) ([0-9a-f]{7,40})\s*$")


def _commits_with_messages(cwd, rev, limit):
    """(hash, message) for the commits reachable from rev, newest first."""
    out = git("log", "-z", f"--max-count={limit}", "--format=%H%n%B", rev, cwd=cwd)
    return [tuple(e.split("\n", 1)) if "\n" in e else (e, "") for e in out.split("\0") if e.strip()]


def _named(message, trailer, subject):
    """Hashes (full or abbreviated) a sync commit message names: its trailer, then its subject."""
    names = re.findall(rf"^{trailer}: ([0-9a-f]{{40}})\s*$", message, re.M)
    m = subject.match(message.split("\n", 1)[0])
    return names + ([m.group(1)] if m else [])


def _tree_fp(cwd, spec):
    r = run_git("ls-tree", "-r", "-z", spec, cwd=cwd, check=False)
    return fingerprint(r.stdout) if r.returncode == 0 and r.stdout else None


def recorded_sync_point(clone, head, limit=3000):
    """(Overleaf commit, local commit) of the most recent sync record reachable from HEAD whose
    Overleaf commit is in Overleaf's history and whose files equal this folder's at the local commit."""
    ol = _commits_with_messages(clone, head, limit)
    order = {h: i for i, (h, _) in enumerate(ol)}
    by7 = {}
    for h in order:
        by7.setdefault(h[:7], []).append(h)

    def resolve(names, table):
        out = []
        for s in names:
            hits = [h for h in table.get(s[:7], ()) if h.startswith(s)]
            if len(hits) == 1:
                out.append(hits[0])
        return out

    named_here = {}   # first 7 hex of a local commit -> [(abbreviated hash, Overleaf commit)]
    for h, msg in ol:
        for s in _named(msg, OVERLEAF_TRAILER, _GITHUB_SUBJECT):
            named_here.setdefault(s[:7], []).append((s, h))
    for c, msg in _commits_with_messages(ROOT, "HEAD", limit):
        cands = set(resolve(_named(msg, LOCAL_TRAILER, _SYNC_SUBJECT), by7))
        cands |= {o for s, o in named_here.get(c[:7], ()) if c.startswith(s)}
        if not cands:
            continue
        here = _tree_fp(ROOT, f"{c}:{PREFIX}")
        for o in sorted(cands, key=order.get):
            if here is not None and _tree_fp(clone, o) == here:
                return o, c
    return None


def _content_match(clone, states, overleaf_commits):
    """(best, newest) pairs (rank in `states`, Overleaf commit), or None when no commit holds a state.
    best: the newest folder state some Overleaf commit holds, with the newest such commit.
    newest: the newest Overleaf commit holding any of the states. They differ in rank when a newer
    Overleaf commit holds an older folder state: content alone cannot tell a revert from a restore."""
    rank = {fp: i for i, (fp, _) in enumerate(states)}
    best = newest = None
    for o in overleaf_commits:
        i = rank.get(fingerprint(git("ls-tree", "-r", "-z", o, cwd=clone)))
        if i is None:
            continue
        newest = newest or (i, o)
        if best is None or i < best[0]:
            best = (i, o)
            if i == 0:
                break
    return (best, newest) if best else None


def _refuse_two(states, best, newest, why):
    raise SystemExit(
        f"{why}\n"
        f"  Overleaf {best[1][:12]} holds this folder as of local commit {states[best[0]][1][:12]};\n"
        f"  Overleaf {newest[1][:12]}, newer, holds it as of local commit {states[newest[0]][1][:12]}, which is older.\n"
        f"If the folder was reverted here on purpose, rerun with --sync-point {newest[1][:12]} (this folder's\n"
        f"version goes to Overleaf). If Overleaf restored an earlier version, rerun with --sync-point {best[1][:12]}\n"
        "(Overleaf's version comes here). Nothing was changed.")


_IDENT = "%an%x00%ae%x00%at%x00%s"   # author, email, author date, subject: kept by rebase and cherry-pick


def _held_later(patch, commits, directory=None):
    """True when some commit in `commits` still holds the change in `patch`: the patch applies in
    reverse to that commit's files with one line of context, so an edit two lines away does not
    hide it (checked in a temporary index; nothing here changes)."""
    if not patch.strip():
        return False
    with tempfile.TemporaryDirectory() as d:
        Path(d, "patch").write_text(patch)
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(d, "index")))
        extra = [f"--directory={directory}"] if directory else []
        for x in commits:
            if subprocess.run(["git", "read-tree", x], cwd=ROOT, env=env, capture_output=True).returncode != 0:
                continue
            if subprocess.run(["git", "apply", "--cached", "--check", "-R", "-C1", *extra, str(Path(d, "patch"))],
                              cwd=ROOT, env=env, capture_output=True).returncode == 0:
                return True
    return False


def _refuse_rewritten_sync(clone, c, o, head, later, states, limit):
    """Refuse when a sync newer than o left a trace that HEAD's folder states no longer match:
    1. a local commit after c records a sync with a later Overleaf commit (a Sync commit rebased onto
       a commit that changes this folder);
    2. a later Overleaf commit "GitHub <x>" or "Merge Overleaf ... with GitHub <x>" was built from a
       local commit x that is no longer in HEAD's history, and either a commit after c is a copy of
       x (same author, author date and subject: a rebase, cherry-pick or amend) or x is on no branch
       and the change that sync pushed is still held by a local folder state after c (a squash);
    3. a Sync commit in HEAD's reflog records a sync with a later Overleaf commit, is on no branch,
       and the change it brought is still held by a local folder state after c (a squash with
       git reset --soft and a new message).
    A commit discarded with its change (git reset --hard past a sync) is not a trace: Overleaf's
    edits then come back, as before. Falling back to the record (c, o) after a trace would bring
    back files or lines removed since, so the person names the sync point."""
    rank = {h: i for i, h in enumerate(later)}
    found = None
    held = [x for _, x in states[:50]]

    def newer(y):
        return found is None or rank[y] < rank[found[0]]

    def later_named(names):
        out = []
        for s in names:
            hits = [h for h in later if h.startswith(s)]
            if len(hits) == 1:
                out.append(hits[0])
        return out

    def gone(name):
        """The local commit `name` if it exists here and is not in HEAD's history."""
        r = run_git("rev-parse", "--verify", "--quiet", f"{name}^{{commit}}", cwd=ROOT, check=False)
        if r.returncode != 0:
            return None
        x = r.stdout.strip()
        return None if run_git("merge-base", "--is-ancestor", x, "HEAD", cwd=ROOT, check=False).returncode == 0 else x

    def on_no_branch(x):
        r = run_git("for-each-ref", "--contains", x, "--count=1", "--format=%(refname)",
                    "refs/heads", "refs/tags", "refs/remotes", cwd=ROOT, check=False)
        return r.returncode == 0 and not r.stdout.strip()

    for x, msg in _commits_with_messages(ROOT, f"{c}..HEAD", limit):
        for y in later_named(_named(msg, LOCAL_TRAILER, _SYNC_SUBJECT)):
            if newer(y):
                found = (y, f"local commit {x[:12]} records a sync with Overleaf {y[:12]} but no longer holds its files")
    copies = set(git("log", f"--max-count={limit}", f"--format={_IDENT}", f"{c}..HEAD").splitlines())
    in_later = set(later)
    for y, msg in _commits_with_messages(clone, f"{o}..{head}", limit):
        if y not in in_later or not newer(y):
            continue
        for s in _named(msg, OVERLEAF_TRAILER, _GITHUB_SUBJECT):
            x = gone(s)
            if x is None:
                continue
            parents = git("rev-list", "--parents", "-n", "1", y, cwd=clone).split()[1:]
            if git("log", "-1", f"--format={_IDENT}", x).rstrip("\n") in copies or (
                    len(parents) == 1 and on_no_branch(x)
                    and _held_later(git("diff", "--binary", parents[0], y, cwd=clone), held, PREFIX)):
                found = (y, f"Overleaf {y[:12]} was built from local commit {x[:12]}, which is no longer in this "
                            "branch's history")
                break
    r = run_git("log", "-g", "-z", f"--max-count={limit}", "--format=%H%n%B", "HEAD", cwd=ROOT, check=False)
    seen = set()
    for e in (r.stdout.split("\0") if r.returncode == 0 else []):
        x, _, msg = e.partition("\n")
        x = x.strip()
        if not x or x in seen:
            continue
        seen.add(x)
        ys = [y for y in later_named(_named(msg, LOCAL_TRAILER, _SYNC_SUBJECT)) if newer(y)]
        if ys and gone(x) and on_no_branch(x) and \
                _held_later(git("diff", "--binary", f"{x}^", x, "--", PREFIX), held):
            found = (ys[0], f"local commit {x[:12]}, no longer in this branch's history, records a sync with "
                            f"Overleaf {ys[0][:12]}, and the folder here still holds what it brought")
    if found is None:
        return
    y, why = found
    raise SystemExit(
        f"The last sync record whose files still match this folder (local {c[:12]}, Overleaf {o[:12]}) is not\n"
        f"the last sync: {why}.\n"
        "The branch was probably rebased, squashed or amended after that sync. Using the older record\n"
        "could bring back files or lines removed since on either side.\n"
        f"If {y[:12]} is the last Overleaf commit this branch was synced with, rerun with --sync-point {y[:12]}\n"
        "(this folder's changes since then, a rebase included, go to Overleaf; Overleaf's come here).\n"
        "Nothing was changed.")


def advance_record(clone, head, o, c, limit=500):
    """The sync point to use given the record (o, c). After a squash or rebase, the commits of later
    syncs can be gone from local history while an older record (often the first sync) survives;
    the record is then stale. Later folder states (local commits after c) that an Overleaf commit
    descending from o holds show the later sync: take the newest unambiguous one, refuse if two.
    When none matches (a rebase onto a commit that changes this folder rewrites every later state)
    but a later sync left a trace (see _refuse_rewritten_sync), refuse and name its Overleaf commit."""
    commits = git("rev-list", "--full-history", f"--max-count={limit}", f"{c}..HEAD", "--", PREFIX).split()
    if not commits:
        return o
    states, seen = [], set()
    for x in [git("rev-parse", "HEAD").strip()] + commits:
        fp = _tree_fp(ROOT, f"{x}:{PREFIX}")
        if fp is not None and fp not in seen:
            seen.add(fp)
            states.append((fp, x))
    later = git("rev-list", "--ancestry-path", f"--max-count={limit}", f"{o}..{head}", cwd=clone).split()
    m = _content_match(clone, states, later)
    if m is None:
        _refuse_rewritten_sync(clone, c, o, head, later, states, limit)
        return o
    best, newest = m
    if newest[0] != best[0]:
        _refuse_two(states, best, newest,
                    f"The last sync record in this branch's history (local {c[:12]}, Overleaf {o[:12]}) is followed by\n"
                    "local folder states that Overleaf also holds, and they allow two sync points (the history\n"
                    "was probably squashed or rebased):")
    return best[1]


def find_sync_point(clone, branch, remote, limit=3000):
    """The Overleaf commit this folder was last in step with.

    1. The commit recorded in .git/overleaf by the last sync on this computer, if it still matches
       a folder state in HEAD's history.
    2. The most recent sync record in HEAD's history (see recorded_sync_point). A local revert to an
       earlier synced state is then a local edit, and an Overleaf "restore earlier version" an
       Overleaf edit.
    3. With no record, content alone: the newest folder state (HEAD first) that some Overleaf
       commit holds, paired with the newest such Overleaf commit. When a newer Overleaf commit holds
       an older folder state, content cannot tell a local revert from an Overleaf restore, and the
       sync is refused.
    """
    states = folder_states()
    fps = [fp for fp, _ in states]
    head = f"origin/{branch}"
    recorded = state_dir(remote) / "last_synced"
    if recorded.exists():
        c = recorded.read_text().split()[0]
        r = run_git("ls-tree", "-r", "-z", c, cwd=clone, check=False)
        if r.returncode == 0 and fingerprint(r.stdout) in fps and \
                run_git("merge-base", "--is-ancestor", c, head, cwd=clone, check=False).returncode == 0:
            return c
    rec = recorded_sync_point(clone, head, limit)
    if rec:
        return advance_record(clone, head, *rec)
    m = _content_match(clone, states, git("rev-list", f"--max-count={limit}", head, cwd=clone).split())
    if m is None:
        return None
    best, newest = m
    if newest[0] != best[0]:
        _refuse_two(states, best, newest,
                    "No sync record was found in this branch's history, and the files alone allow two sync points:")
    return best[1]


def tree_names(clone, rev):
    return set(git("ls-tree", "-r", "-z", "--name-only", rev, cwd=clone).split("\0")) - {""}


def links_in(listing):
    """Paths with a symbolic-link or submodule mode in an `ls-files -s -z` or `ls-tree -r -z` listing."""
    out = []
    for e in listing.split("\0"):
        if e:
            meta, path = e.split("\t", 1)
            if meta.split()[0] in LINK_MODES:
                out.append(path)
    return sorted(out)


TEMPLATE_EXT = (".cls", ".bst", ".sty", ".bib")
_STARTER_BODY = re.compile(r"\\maketitle|\\tableofcontents|\\section\*?\{[^{}]*\}|(?<!\\)%[^\n]*|\s")


def is_blank_starter(text):
    """True for an empty file or a LaTeX file whose document body holds only \\maketitle and empty sections."""
    body = re.search(r"\\begin\{document\}(.*?)\\end\{document\}", text, re.S)
    if body is None:
        return not text.strip()
    return not _STARTER_BODY.sub("", body.group(1))


def overleaf_starter(clone, head):
    """True when Overleaf's main.tex is the untouched starter of a blank project: the first Overleaf
    commit holds main.tex alone, with no body text, and main.tex has not changed since."""
    roots = git("rev-list", "--max-parents=0", head, cwd=clone).split()
    if len(roots) != 1 or tree_names(clone, roots[0]) != {"main.tex"}:
        return False
    if run_git("diff", "--quiet", roots[0], head, "--", "main.tex", cwd=clone, check=False).returncode != 0:
        return False
    return is_blank_starter(git("show", f"{roots[0]}:main.tex", cwd=clone))


def first_sync_plan(clone, branch, ours, src):
    """With no earlier sync: (Overleaf files to drop, files on both sides that differ, starter main.tex?,
    Overleaf .tex files when no file other than a .cls, .bst, .sty or .bib exists on both sides).

    Overleaf's main.tex is dropped, or replaced by this folder's main.tex, only when it is the
    untouched starter of a blank project. Any other main.tex is kept like any Overleaf-only file,
    or compared like any file on both sides. The starter is ignored when looking for shared files
    and for Overleaf's .tex files."""
    head = f"origin/{branch}"
    theirs_files = tree_names(clone, head)
    starter = "main.tex" in theirs_files and overleaf_starter(clone, head)
    drop = {"main.tex"} if starter and "main.tex" not in ours else set()
    real = theirs_files - ({"main.tex"} if starter else set())
    differ = {n for n in real & ours if _blob(clone, f"{head}:{n}") != _blob_file(src / n)}
    # A journal's class, style or bibliography file shared by two papers says nothing about which paper
    # a project holds: only other shared files count.
    common = {n for n in real & ours if not n.lower().endswith(TEMPLATE_EXT)}
    foreign = set() if common else {n for n in real if n.lower().endswith(".tex")}
    return drop, differ, starter, foreign


def _blob(cwd, spec):
    return git("rev-parse", spec, cwd=cwd).strip()


def _blob_file(path):
    return git("hash-object", "--", str(path)).strip()


def _through_link(base, name):
    """True when base/name, or a folder between base and it, is a symbolic link."""
    p = base / name
    while p != base and p != p.parent:
        if p.is_symlink():
            return True
        p = p.parent
    return False


def copy_files(src, dst, names, delete):
    """Make dst hold src's version of `names` (contents and mode) and drop `delete`. Return files changed.
    Never reads, writes or deletes through a symbolic link: any link stops it before a file changes."""
    bad = sorted({n for n in names if _through_link(src, n) or _through_link(dst, n)}
                 | {n for n in delete if _through_link(dst, n)})
    if bad:
        raise SystemExit("Symbolic links found, so nothing was copied: " + ", ".join(bad)
                         + ".\nOverleaf stores plain files; replace each link with the real file and commit.")
    changed = 0
    for name in sorted(delete):
        (dst / name).unlink()
        changed += 1
        parent = (dst / name).parent
        while parent != dst and parent.is_dir() and not any(parent.iterdir()):
            parent.rmdir()
            parent = parent.parent
    for name in sorted(names):
        s, d = src / name, dst / name
        if d.is_file() and d.read_bytes() == s.read_bytes():
            continue
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(s, d)
        shutil.copymode(s, d)
        changed += 1
    return changed


def stage(cwd, prefix, present, removed):
    """Stage exactly `present` (forced past .gitignore) and the removal of `removed`."""
    def full(n):
        return f"{prefix}/{n}" if prefix else n
    if removed:   # explicit, so a case-only rename is seen on a case-insensitive disk
        git("rm", "--cached", "--quiet", "--ignore-unmatch", "--pathspec-from-file=-", "--pathspec-file-nul",
            cwd=cwd, stdin="\0".join(full(n) for n in removed))
    if present:
        git("add", "--force", "--pathspec-from-file=-", "--pathspec-file-nul",
            cwd=cwd, stdin="\0".join(full(n) for n in present))


def cmd_check(remote):
    say(f"remote     {remote} -> {masked(remote_url(remote))}")
    user = run_git("config", "--get", "credential.https://git.overleaf.com.username", cwd=ROOT, check=False).stdout.strip()
    if "@" not in urlsplit(remote_url(remote)).netloc:
        say(f"username   {user or 'not set: git config credential.https://git.overleaf.com.username git'}")
    branch = remote_branch(remote)
    head = git("ls-remote", remote, f"refs/heads/{branch}").split()[0]
    say(f"branch     {branch}; credentials accepted; Overleaf head {head[:12]}")
    say(f"folder     {len(tracked_files())} committed files in {PREFIX}")
    last = recorded_prefix(remote)
    if last and last != PREFIX:
        say(f"folder     remote {remote} was last synced with {last}, not {PREFIX}: sync will refuse")
    for cls in document_classes(ROOT / PREFIX):
        here = (ROOT / PREFIX / f"{cls}.cls").exists()
        tex = shutil.which("kpsewhich") and subprocess.run(["kpsewhich", f"{cls}.cls"], capture_output=True, text=True).stdout.strip()
        where = "in the folder" if here else ("in the local TeX installation" if tex else
                                              "missing: upload it on Overleaf (or commit it here), then sync")
        say(f"class      {cls}.cls {where}")


def document_classes(folder):
    """Classes named by \\documentclass in the folder's .tex files."""
    import re
    found = []
    for t in sorted(folder.glob("*.tex")):
        m = re.search(r"^\s*\\documentclass(?:\[[^]]*\])?\{([^}]+)\}", t.read_text(errors="ignore"), re.M)
        if m and m.group(1) not in found:
            found.append(m.group(1))
    return found


def recorded_prefix(remote):
    f = state_dir(remote) / "prefix"
    return f.read_text().strip() if f.exists() else ""


def refuse_links(where, links):
    if links:
        raise SystemExit(f"{where} holds symbolic links or submodules, which cannot be synced with Overleaf (Overleaf stores "
                         "plain files, so the sync point would be lost): " + ", ".join(links) + ".\nNothing was changed. "
                         "Replace each with the real files and commit, then sync again.")


def cmd_sync(remote, replace_overleaf, folder_moved=False, sync_point=None):
    last = recorded_prefix(remote)
    if last and last != PREFIX and not folder_moved:
        raise SystemExit(f"Remote {remote} was last synced with folder {last}, not {PREFIX}. Nothing was changed.\n"
                         f"Sync the other folder through its own remote (--remote), or rerun with --folder-moved if "
                         f"{last} was renamed to {PREFIX}.")
    ours = tracked_files()
    if not ours:
        raise SystemExit(f"{PREFIX} has no committed files on this branch. Check out the branch that holds the paper.")
    refuse_links(PREFIX, links_in(git("ls-files", "-s", "-z", "--", PREFIX))
                 or sorted(n for n in ours if _through_link(ROOT / PREFIX, n)))
    dirty = git("status", "--porcelain", "--", PREFIX)
    if dirty.strip():
        sys.stderr.write(dirty)
        raise SystemExit(f"Commit or stash the changes in {PREFIX} first; sync uses committed files only.")
    branch = remote_branch(remote)
    url = remote_url(remote)
    clone = state_dir(remote) / "clone"
    if not (clone / ".git").exists():
        clone.parent.mkdir(parents=True, exist_ok=True)
        git(*cred_args(), "clone", "--quiet", "--no-checkout", url, str(clone))
    git("remote", "set-url", "origin", url, cwd=clone)
    git(*cred_args(), "fetch", "--quiet", "--prune", "origin", cwd=clone)
    for key, fallback in (("user.name", "overleaf-sync"), ("user.email", "overleaf-sync@localhost")):
        value = run_git("config", "--get", key, cwd=ROOT, check=False).stdout.strip()
        git("config", key, value or fallback, cwd=clone)
    theirs = git("rev-parse", f"origin/{branch}", cwd=clone).strip()
    refuse_links("The Overleaf project", links_in(git("ls-tree", "-r", "-z", theirs, cwd=clone)))

    if sync_point:
        r = run_git("rev-parse", "--verify", "--quiet", f"{sync_point}^{{commit}}", cwd=clone, check=False)
        base = r.stdout.strip()
        if r.returncode != 0 or run_git("merge-base", "--is-ancestor", base, theirs, cwd=clone, check=False).returncode != 0:
            raise SystemExit(f"--sync-point {sync_point} is not a commit in Overleaf's history. Nothing was changed.")
    else:
        base = find_sync_point(clone, branch, remote)
    if base is not None:
        refuse_links(f"The Overleaf commit last synced ({base[:12]})", links_in(git("ls-tree", "-r", "-z", base, cwd=clone)))
    keep_theirs = set()
    if base is None:
        drop, differ, starter, foreign = first_sync_plan(clone, branch, ours, ROOT / PREFIX)
        if foreign and not replace_overleaf:
            raise SystemExit("No earlier sync with this branch was found, this folder and the Overleaf project share no\n"
                             "file other than class, style or bibliography files, and Overleaf holds "
                             + ", ".join(sorted(foreign)) + ": the project seems to hold another paper.\n"
                             "Nothing was changed here or on Overleaf. Check the project id (overleaf_sync.py check "
                             "shows the remote).\nThe only override is --replace-overleaf, if this folder really belongs in "
                             "that project:\nthe sync then sends this folder there and brings Overleaf's files here.")
        if differ and not replace_overleaf:
            raise SystemExit("No earlier sync with this branch was found, and these files differ between this folder and\n"
                             "Overleaf: " + ", ".join(sorted(differ)) + ".\nSyncing would overwrite Overleaf's versions. "
                             "Check out the branch that was synced before, or rerun\nwith --replace-overleaf if "
                             "Overleaf's versions of those files hold nothing to keep.")
        keep_theirs = tree_names(clone, theirs) - ours - drop
        say("First sync." + (" Removing Overleaf's starter main.tex." if drop else "")
            + (" Replacing Overleaf's starter main.tex with this folder's." if starter and not drop else "")
            + (f" Keeping Overleaf's {', '.join(sorted(keep_theirs))} and bringing "
               f"{'them' if len(keep_theirs) > 1 else 'it'} here." if keep_theirs else "")
            + (f" Replacing Overleaf's {', '.join(sorted(differ))} with this folder's "
               f"{'versions' if len(differ) > 1 else 'version'}." if differ else ""))
        base = theirs

    run_git("merge", "--abort", cwd=clone, check=False)
    git("checkout", "--quiet", "--force", "-B", "github", base, cwd=clone)
    git("clean", "--quiet", "-fdx", cwd=clone)

    # 1. This folder's committed files on top of the sync point.
    here_full = git("rev-parse", "HEAD").strip()
    here = git("rev-parse", "--short", "HEAD").strip()
    gone = clone_files(clone) - ours - keep_theirs
    if copy_files(ROOT / PREFIX, clone, ours, gone):
        stage(clone, "", ours, gone)
        git("commit", "--quiet", "-m", f"GitHub {here}", "-m", f"{OVERLEAF_TRAILER}: {here_full}", cwd=clone)

    # 2. Overleaf's edits since the sync point, merged in.
    if theirs != base:
        m = run_git("merge", "--no-edit", "-m", f"Merge Overleaf {theirs[:12]} with GitHub {here}\n\n{OVERLEAF_TRAILER}: {here_full}",
                    f"origin/{branch}", cwd=clone, check=False)
        if m.returncode != 0:
            conflicts = git("diff", "--name-only", "--diff-filter=U", cwd=clone).split()
            run_git("merge", "--abort", cwd=clone, check=False)
            raise SystemExit("The same lines changed on both sides in: " + ", ".join(conflicts or ["(see git output above)"])
                             + ".\nNothing was changed here or on Overleaf. Make the two versions agree (edit here or on\n"
                             "Overleaf), commit, and sync again.")

    # 3. Push to Overleaf first: a fast-forward, because the result contains Overleaf's head.
    new = git("rev-parse", "HEAD", cwd=clone).strip()
    if new != theirs:
        p = run_git(*cred_args(), "push", "--quiet", "origin", f"HEAD:refs/heads/{branch}", cwd=clone, check=False)
        if p.returncode != 0:
            sys.stderr.write(p.stderr)
            raise SystemExit("Overleaf refused the push, usually because someone edited it while this ran. Nothing was\n"
                             "changed here or on Overleaf. Run sync again. Do not push by hand, force-push or reclone.")
        say(f"Pushed to Overleaf ({branch} now {new[:12]}).")
    else:
        say("Overleaf already had everything from this folder.")

    # 4. The merged result back into this folder, committed here (folder only).
    merged = clone_files(clone)
    if copy_files(clone, ROOT / PREFIX, merged, ours - merged):
        stage(ROOT, PREFIX, merged, ours - merged)
        git("commit", "--quiet", "-m", f"Sync {PREFIX} with Overleaf {new[:12]}", "-m", f"{LOCAL_TRAILER}: {new}",
            "--", PREFIX)
        say(f"Brought Overleaf's edits into {PREFIX}: {git('log', '-1', '--oneline').strip()}")
    (state_dir(remote) / "last_synced").write_text(new + "\n")
    (state_dir(remote) / "prefix").write_text(PREFIX + "\n")


def cmd_configure(remote, project, prefix):
    if not project or not prefix:
        raise SystemExit("configure needs --project <Overleaf project id or URL> and --prefix <folder>.")
    pid = project.rstrip("/").split("/")[-1]
    if not pid.isalnum():
        raise SystemExit(f"'{project}' does not look like an Overleaf project id or URL.")
    url = f"https://git.overleaf.com/{pid}"
    rel_prefix = normalize_prefix(prefix, os.getcwd())
    if run_git("remote", "get-url", remote, cwd=ROOT, check=False).returncode == 0:
        git("remote", "set-url", remote, url)
    else:
        git("remote", "add", remote, url)
    git("config", "credential.https://git.overleaf.com.username", "git")
    git("config", f"overleaf.{remote}.prefix", rel_prefix)
    if remote == "overleaf":   # the older single key would otherwise outlive this setting
        run_git("config", "--unset-all", "overleaf.prefix", cwd=ROOT, check=False)
    say(f"remote {remote} -> {url}; folder {rel_prefix}. Next: overleaf_sync.py check (git asks for the olp_ token once).")


def normalize_prefix(prefix, base):
    """The folder as a path relative to the repository top, from a path relative to `base` (or absolute)."""
    q = os.path.normpath(os.path.join(base, prefix))
    for cand in (q, os.path.realpath(q)):
        try:
            rel_path = Path(cand).relative_to(ROOT)
            break
        except ValueError:
            continue
    else:
        raise SystemExit(f"{prefix} is not a folder inside {ROOT}.")
    if not rel_path.parts or rel_path.parts[0] == ".git":
        raise SystemExit(f"{prefix} must be a folder inside {ROOT}, not its top or .git.")
    if _through_link(ROOT, rel_path):
        raise SystemExit(f"{prefix} is or lies under a symbolic link; give the real folder.")
    if not (ROOT / rel_path).is_dir():
        raise SystemExit(f"{prefix} is not a folder inside {ROOT}.")
    return rel_path.as_posix()


def configured_prefix(remote):
    """overleaf.<remote>.prefix; for the remote 'overleaf', the older single key overleaf.prefix as fallback."""
    for key in (f"overleaf.{remote}.prefix",) + (("overleaf.prefix",) if remote == "overleaf" else ()):
        value = run_git("config", "--get", key, cwd=ROOT, check=False).stdout.strip()
        if value:
            return value
    return ""


def main():
    global PREFIX
    ap = argparse.ArgumentParser(description="Sync one folder of this repository with an Overleaf project.")
    ap.add_argument("command", choices=["configure", "check", "sync"])
    ap.add_argument("--remote", default=os.environ.get("OVERLEAF_REMOTE", "overleaf"))
    ap.add_argument("--prefix", help="folder synced with Overleaf, relative to the current directory "
                    "(default: git config overleaf.<remote>.prefix)")
    ap.add_argument("--project", help="configure: Overleaf project id or URL")
    ap.add_argument("--replace-overleaf", action="store_true",
                    help="allow the first sync into a non-blank Overleaf project: replace files that differ, "
                    "or sync into a project that shares no file with the folder")
    ap.add_argument("--folder-moved", action="store_true",
                    help="sync: the folder last synced with this remote was renamed to --prefix; accept the new folder")
    ap.add_argument("--sync-point", metavar="OVERLEAF_COMMIT",
                    help="sync: use this Overleaf commit as the last sync point (only when sync asks for it)")
    a = ap.parse_args()
    if a.command == "configure":
        return cmd_configure(a.remote, a.project, a.prefix)
    if a.prefix:
        PREFIX = normalize_prefix(a.prefix, os.getcwd())
    else:
        stored = configured_prefix(a.remote)
        if not stored:
            raise SystemExit(f"No folder set for remote {a.remote}. Run: overleaf_sync.py configure --project <id> "
                             "--prefix <folder>, or pass --prefix.")
        PREFIX = normalize_prefix(stored, str(ROOT))
    if a.command == "check":
        cmd_check(a.remote)
    else:
        cmd_sync(a.remote, a.replace_overleaf, a.folder_moved, a.sync_point)


if __name__ == "__main__":
    main()
