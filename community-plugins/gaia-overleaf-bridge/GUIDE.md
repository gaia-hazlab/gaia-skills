# Keeping a paper in step between git and Overleaf

This guide is for anyone who keeps a paper in a git repository (often next to the code and data
behind it) and writes it with co-authors on Overleaf. It explains what moves where, how to set
it up once, what to do each day, and what to do when something goes wrong. You can follow it by
hand or ask Claude Code, with this plugin installed, to do each step for you.

## The idea in one paragraph

One folder of your repository (for example `paper/`) and one Overleaf project hold the same
files. Overleaf has its own git server, so the two can be kept in step with git. A single
command, `sync`, does both directions at once: it takes what you committed in the folder, takes
what your co-authors changed on Overleaf since the last sync, combines the two (a three-way
merge, as git does for branches), sends the result to Overleaf, and commits the same result in
your repository. Nothing is ever force-pushed, so an Overleaf edit can't be silently overwritten.
If you and a co-author changed the same lines, `sync` stops and changes nothing, and you decide
which version to keep.

```text
 your repository                                   Overleaf project
 paper/  (committed files)  ──── sync ────►  files on Overleaf
 paper/  ◄── commit "Sync paper with Overleaf" ──  co-authors' edits
```

Your GitHub remote is not part of this. After a sync, push to GitHub yourself as usual, when you
want to.

## What you need

- An Overleaf plan with Git integration (paid or institutional). On the project, Menu, Sync, Git
  shows the address `https://git.overleaf.com/<project id>`.
- An Overleaf git token: Account settings, Git integration, generate a token. It starts with
  `olp_`. Treat it like a password.
- git 2.26 or later and Python 3.9 or later. TeX Live (or MacTeX) if you want to check compiles
  locally, with `biber` if the paper uses biblatex.
- Every file in the paper folder is a real file, not a symbolic link or a submodule: Overleaf
  stores plain files, and `sync` stops if it finds a link on either side.
- The paper folder holds everything Overleaf needs to compile (main `.tex`, `.bib`, figures,
  journal class if you have it) and nothing private. If the repository is public, everything in
  this folder becomes public when you push to GitHub, including what co-authors write on
  Overleaf. Keep reviewer replies and private notes out of the Overleaf project.

## Set up, once per repository

1. Create a blank Overleaf project. If your journal class (for example AGU's
   `agujournal2019.cls`) is not in your folder, upload it to the Overleaf project now.
2. Connect the folder. Ask Claude: *"Connect paper/ to Overleaf project 6b18...e5eb"*, or run
   from the repository root:

   ```bash
   python3 <plugin>/skills/syncing-overleaf-projects/scripts/overleaf_sync.py configure \
       --project <project id or URL> --prefix paper
   ```

   This adds a git remote called `overleaf`, sets the user name Overleaf expects (`git`), and
   records the folder for that remote in the repository's git config
   (`overleaf.overleaf.prefix`). All three settings belong to this repository only. `--prefix`
   is relative to the directory you run the command from. A second paper in the same repository
   gets its own remote: add `--remote <name>` to `configure`, `check` and `sync`.
3. Type your token yourself, in your own terminal:

   ```bash
   python3 <plugin>/skills/syncing-overleaf-projects/scripts/overleaf_sync.py check
   ```

   git asks for a password: paste the `olp_` token there. Claude never asks for the token and
   should never see it. If you pasted it into a chat by mistake, regenerate it on Overleaf.
   `check` changes nothing; it reports the remote, the branch and Overleaf's latest commit, the
   number of files and whether the document class is found.

   Whether git remembers the token depends on your credential helper, which you set up
   yourself; the plugin never changes git configuration outside this repository. Apple's git
   and most Git for Windows installs already have one. If git asks for the token every time, or
   if Claude's `sync` stops with "git has no stored Overleaf token", either run `sync` yourself
   or set up a helper. One scoped to this repository and to Overleaf is enough, for example
   `git config credential.https://git.overleaf.com.helper osxkeychain` on macOS, or
   `libsecret` or `cache` on Linux. Without a stored token Claude cannot answer git's prompt,
   because its commands run without a terminal.
4. Commit the folder, then run the first `sync`. On the first sync the script keeps files that
   exist only on Overleaf (your uploaded class file) and brings them into the folder. It removes
   Overleaf's `main.tex`, or replaces it with yours if your folder has a `main.tex`, only when it
   is the untouched starter of a blank project; any other `main.tex` is kept and brought here.
   So check you gave the right project id before the first sync into a project that already
   holds a paper. The sync stops if a file exists on both sides with different content, and
   when the project seems to hold another paper: your folder and Overleaf have no file in
   common, and Overleaf holds a `.tex` other than the blank starter. If you really want your
   version to replace Overleaf's, or your folder really belongs in that project, it needs
   `sync --replace-overleaf`; Claude asks before using it.
5. On Overleaf, set Menu, Main document to your `.tex` file and recompile.

`<plugin>` stands for the folder where Claude Code installed gaia-overleaf-bridge. Asking Claude
avoids typing the path.

## Every day

**You edited in the repository and want it on Overleaf.** Commit the changes in the paper folder
(sync uses committed files only and refuses uncommitted ones), then sync:

```bash
git add paper/ && git commit -m "Revise section 3"
python3 .../overleaf_sync.py sync
```

**Co-authors edited on Overleaf and you want their edits in the repository.** Just sync. Their
edits arrive as a commit named `Sync paper with Overleaf <id>` in your current branch. Push to
GitHub when you want.

**Both happened.** Same command. Edits to different lines are combined on both sides.

**Which copy is the master?** After the first sync, both are; `sync` keeps them equal. One rule:
if the `.tex` was generated from markdown (pandoc), stop regenerating it once co-authors edit on
Overleaf, or you will overwrite their work in your own next commit.

With Claude, say *"sync the paper with Overleaf"*. The agent compiles first if asked, runs the
sync, and reports what was pushed, what came back, and what is left for you.

## When the same lines changed on both sides

`sync` prints:

```text
The same lines changed on both sides in: manuscript.tex.
Nothing was changed here or on Overleaf. ...
```

Nothing was changed on either side. Open the file, look at the lines your co-author changed on
Overleaf (Overleaf's History panel shows them), make your version agree with the text you want,
commit, and sync again. Claude shows you the two versions and asks which one to keep; it does
not choose for you.

## Messages and what they mean

| You see | It means | Do this |
| --- | --- | --- |
| `fatal: Authentication failed` | wrong token, a token from another account, or no Git integration on the plan | generate a new token on the account that owns the project; check Menu, Sync, Git; run `check` and paste it again |
| `! [remote rejected] ... (forced push prohibited)` | someone ran `git push overleaf` directly; Overleaf refuses pushes that do not build on its history | do not push to the `overleaf` remote by hand; use `sync` |
| `refusing to merge unrelated histories` | someone ran `git pull overleaf` or `git subtree` | same: use `sync` only |
| `Commit or stash the changes in paper first` | uncommitted edits in the folder | commit them, then sync |
| `Overleaf refused the push, usually because someone edited it while this ran` | a co-author saved during the sync | run `sync` again |
| `No earlier sync with this branch was found, and these files differ` | first sync, and the same file exists on both sides with different content | decide which version wins; `--replace-overleaf` makes yours win |
| `the project seems to hold another paper` | first sync, the folder and the Overleaf project share no file other than class, style or bibliography files (`.cls`, `.bst`, `.sty`, `.bib`, which two papers for one journal share), and Overleaf holds a `.tex` other than the blank starter | check the project id (`check` shows the remote); `--replace-overleaf` only if the folder really belongs in that project |
| `No sync record was found in this branch's history, and the files alone allow two sync points` | no sync record on this branch (no `Sync ... with Overleaf` commit, and no Overleaf `GitHub <id>` or `Merge Overleaf ... with GitHub <id>` commit naming one of its commits), and a newer Overleaf commit holds an older state of the folder: a local revert and an Overleaf "restore earlier version" look the same | nothing was changed; rerun with the `--sync-point` the message names for the case that happened |
| `The last sync record in this branch's history ... allow two sync points` | the history was squashed or rebased, so the newest record left is old, and two later folder states are both on Overleaf, the older one in the newer Overleaf commit | nothing was changed; rerun with the `--sync-point` the message names for the case that happened |
| `The last sync record whose files still match this folder ... is not the last sync` | the branch was rebased, squashed or amended after a later sync, so no folder state after the record left matches Overleaf, and a trace of that later sync (a rebased `Sync` commit, an Overleaf `GitHub <id>` commit built from a rebased commit, or a `Sync` commit a squash dropped) names a newer Overleaf commit | nothing was changed; if the named commit is the last Overleaf commit this branch synced with, rerun with the `--sync-point` the message names |
| `has no committed files on this branch` | you are on a branch without the paper folder | switch to the branch that holds the paper |
| `git has no stored Overleaf token ... and no terminal to ask for one` | Claude ran `sync`, and no credential helper holds the token | run `sync` yourself, or set up a credential helper yourself |
| `holds symbolic links or submodules, which cannot be synced with Overleaf` | a file in the folder (or on Overleaf) is a link | replace it with the real file, commit, sync again |
| `Remote overleaf was last synced with folder A, not B` | the folder name changed, or a second paper is using the first paper's remote | give the second paper its own remote (`--remote`); if you renamed the folder, rerun with `--folder-moved` |
| `No folder set for remote <r>` | `configure` was not run for that remote | run `configure` with `--remote <r>` |
| `git 2.26 or later is required` | your git is older (Ubuntu 20.04 ships 2.25) | install a newer git |
| `Overleaf already had everything from this folder.` | nothing new to send; Overleaf's latest commit is unchanged | nothing |

## Things not to do

- Do not run `git push overleaf`, `git pull overleaf` or `git subtree` with the `overleaf` remote.
  The repository's history and Overleaf's are unrelated; these commands are refused, or worse,
  `git subtree pull --squash` replaced a whole paper folder with Overleaf's `main.tex` in testing.
- Do not force-push anything to Overleaf. It refuses, and the edits it protects are your
  co-authors'.
- Do not put the token in a file, a script, a URL or a chat.

## Several computers, branches and co-authors

The script records the last sync under `.git/overleaf/` and checks that record against the
history of your branch. When the record is missing or does not fit (a second computer, a fresh
clone, a reset, a branch switch), it takes the newest sync record in your branch's history whose
two sides hold the same files. A record is a local `Sync paper with Overleaf <id>` commit (subject
or `Overleaf-Commit:` trailer) naming an Overleaf commit, or an Overleaf commit
`GitHub <id>` or `Merge Overleaf <id> with GitHub <id>` naming one of your commits. So it finds
the same sync point as the computer that synced last, and a local `git revert` of the folder back
to an earlier synced state is your edit and goes to Overleaf. A squash or rebase can drop the
later records and leave an old one, often the first sync. The script then compares the folder
states you committed after that record with the Overleaf commits that descend from it, and takes
the newest state both hold. A rebase onto a commit that changes the paper folder rewrites every
one of those states, so none matches. The script then looks for a trace of a later sync: a
commit after the old record that still names a later Overleaf commit (a rebased `Sync` commit),
a later Overleaf `GitHub <id>` commit built from a commit the rebase copied (a sync that only
pushed), or a `Sync` commit dropped by a squash whose lines the folder still holds (found in this
computer's reflog). It stops, changes nothing, and names that Overleaf commit for `--sync-point`,
which is usually the right answer. It also stops in cases the old record would have handled (a
rebase with no removal afterwards, a cherry-picked `Sync` commit, a commit amended after a sync
that only pushed); the named `--sync-point` is right there too. A `git reset --hard` past a sync
is not a trace: the reset drops the sync's lines from the folder, and Overleaf's edits come back.
Without a trace the script uses the old record, and that can silently undo a removal made after
the last sync: a line a co-author removed on Overleaf, or that you removed here, is put back on
both sides and the sync reports success. This happens when the rebase or squash was made on
another computer, when the reflog entry has expired (30 days by default for dropped commits), or
when later edits changed the lines next to what the dropped sync brought. If the matches allow
two sync points, or the branch has no record at all and the files alone allow two, it stops,
changes nothing, and asks which one with `--sync-point`. When you squash, squash only the
commits up to the last sync, so the sync point stays findable: a squashed commit that mixes
synced and unsynced edits matches nothing on Overleaf. Then, without a trace, the next sync
either stops on a same-lines conflict (nothing changes on either side) or completes and puts back
what was removed on either side since the sync the squash absorbed. After a rebase or squash made
on another computer, give the last Overleaf commit you synced with yourself (`--sync-point`; on
the computer that synced, `git -C .git/overleaf/overleaf/clone log` lists the `GitHub <id>` and
`Merge Overleaf` commits). Sync from one branch at a time (normally `main`); syncing two branches
that hold different versions of the paper makes the second sync merge them on Overleaf.
Co-authors who only use Overleaf need nothing installed.

## Compiling and references

Before the first sync, and whenever Overleaf shows an error, ask Claude to check the compile
(skill `compiling-latex-papers`). It compiles a copy the way Overleaf does and prints each error
with its fix, including the two traps of AGU's template: `trackchanges.sty` is not on Overleaf,
and the AGU class needs `\PassOptionsToPackage{natbibapa}{apacite}` before `\documentclass` for
`\citep` to work. It runs biber for biblatex papers and reports duplicated or malformed `.bib`
entries. It can also fetch BibTeX for DOIs and arXiv ids from their registries (an arXiv
version you give, such as `arXiv:2306.08754v4`, is kept in the `eprint` field), refuses to add a
key that is already in your `.bib` unless you ask for `--replace`, and lists cited keys that are
missing from your `.bib`. References without a DOI, such as web pages, are written from a page or
PDF you supply; Claude does not browse the web for them.
