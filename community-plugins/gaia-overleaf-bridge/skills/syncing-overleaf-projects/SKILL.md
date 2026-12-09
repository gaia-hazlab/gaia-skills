---
name: syncing-overleaf-projects
description: >-
  Sets up and runs a two-way sync between one folder of a git repository (a paper: .tex or
  pandoc markdown, figures, .bib) and an Overleaf project, over Overleaf's own git remote, with a
  bundled Python script that three-way merges and only ever pushes fast-forwards. Use when the
  user asks to "put the paper on Overleaf", "connect this repo to Overleaf", "bring my
  co-authors' Overleaf edits back", "sync with Overleaf", or reports "forced push prohibited",
  "Authentication failed" or "refusing to merge unrelated histories" from git.overleaf.com.
---

# Syncing Overleaf projects

`$SKILL_DIR` below stands for this skill's folder (the base directory Claude Code shows when the
skill loads). Replace it with that absolute path before running a command, and give the person
the expanded path when they run a command in their own terminal. The script needs git 2.26 or
later (it exits with a message on older git) and Python 3.9 or later, nothing else. Run it from
inside the repository:

```bash
python3 $SKILL_DIR/scripts/overleaf_sync.py <command>
```

| Command | Does |
| --- | --- |
| `configure --project <id or URL> --prefix <folder>` | adds remote `overleaf`, sets git user name `git` for git.overleaf.com, records the folder for that remote in git config `overleaf.<remote>.prefix`. All three are settings of this repository only |
| `check` | read only: remote, credentials accepted, branch (`master` or `main`) and Overleaf head, number of files, document class present, and a warning if the remote was last synced with another folder |
| `sync` | three-way merge of the folder's committed files with Overleaf's edits since the last sync, fast-forward push to Overleaf, then a local commit of the merged files |
| `sync --replace-overleaf` | first sync only: allows replacing Overleaf files that differ from the folder's, or syncing into a project that seems to hold another paper. Ask the person first |
| `sync --folder-moved` | accepts that the folder synced with this remote was renamed. Ask the person first |
| `sync --sync-point <Overleaf commit>` | only when `sync` stops and names a sync point (two possible ones, or the last sync after a rebase or squash); the person picks. Ask the person first |

`--prefix` is relative to the current directory. A second paper in the same repository gets its
own remote: `configure --remote <name> ...`, then `--remote <name>` on `check` and `sync`.
Each remote remembers the folder it last synced and refuses a different one. The environment
variable `OVERLEAF_REMOTE` sets the default for `--remote` (otherwise `overleaf`).

Every file in the synced folder (`.bib`, figures, class) must be a real file, not a symbolic link
or a submodule. `sync` stops before copying anything if it finds one, on either side.

Read [references/lessons.md](references/lessons.md) before the first sync of a session: it lists
every failure met so far and what each error message means.

## The person does these, not the agent

- Create the blank Overleaf project and give you its id or URL.
- Generate the git token (Overleaf Account settings, Git integration; it starts with `olp_`) and
  type it at git's password prompt when they run `check` in their own terminal.
- Decide how git keeps the token. If no credential helper stores it, git has no terminal to ask
  on when the agent runs `sync`, and the script stops with "git has no stored Overleaf token".
  Then the person either runs `sync` themselves each time, or sets up a git credential helper
  themselves. A setting scoped to this repository and host is enough, for example
  `git config credential.https://git.overleaf.com.helper osxkeychain` (Linux: `libsecret` or
  `cache`). Never change git configuration outside this repository, and do not run the helper
  command for them.
- Upload the journal class on Overleaf if it is not in the folder, and set Menu, Main document.

Never ask for, read, print, store or type the token. If authentication fails, name the cause from
the lessons table and stop.

## Workflow

1. Check the folder holds everything Overleaf needs to compile and nothing private. Everything in
   it becomes public if the repository is public, including what co-authors write on Overleaf.
   Say so once.
2. `configure`, then ask the person to run `check` themselves the first time.
3. Commit the folder (`sync` uses committed files only and refuses a dirty folder), then `sync`.
   The first sync keeps files that exist only on Overleaf (an uploaded class file) and brings them
   here. It drops Overleaf's `main.tex`, or replaces it with the folder's `main.tex`, only when
   it is the untouched starter of a blank project (the first Overleaf commit holds `main.tex`
   alone, with an empty document body); any other `main.tex` on Overleaf is kept like any
   Overleaf-only file. It refuses if a file exists on both sides with different content. It also
   refuses when the project seems to hold another paper: the folder and Overleaf share no file
   other than class, style or bibliography files (`.cls`, `.bst`, `.sty`, `.bib`, which two
   papers for one journal share), and Overleaf holds a `.tex` other than the blank starter.
   Before the first sync into a project that already holds files, confirm with the person that it
   is the right project: when they share another file, a `.tex` the folder does not have is
   brought here, not refused.
   A first sync is one with no earlier sync found. On a fresh clone or a second computer, where
   `.git/overleaf/` is empty, the sync point is read from the sync records in the branch's
   history (local `Sync <folder> with Overleaf <hash>` commits and the Overleaf `GitHub <hash>`
   or `Merge Overleaf ... with GitHub <hash>` commits that name local ones), so an earlier sync
   is still found. After a squash or rebase, the newest unambiguous match after the surviving
   record is used; when two remain, `sync` stops and names both for `--sync-point`. When none
   matches (a rebase onto a commit that changes the folder) and a later sync left a trace (a
   rebased `Sync` commit, an Overleaf `GitHub <hash>` commit built from a rebased commit, or a
   `Sync` commit a squash dropped, found in the reflog), `sync` stops and names that Overleaf
   commit for `--sync-point`. Rerunning with the named commit is normally right; tell the person
   which commit was used. With no trace (the rebase or squash was made on another computer, or
   the reflog expired) it falls back to the surviving record, and that can silently undo a
   removal made since on either side while the sync reports success. After a rebase or squash
   made elsewhere, tell the person this before syncing and ask for the last Overleaf commit they
   synced with.
4. Day to day: commit, then `sync`. After the first sync the `.tex` on Overleaf is the master
   copy: do not regenerate it from markdown unless the person says nobody edited it there.

## Rules

- Only `overleaf_sync.py sync` writes to Overleaf. Never run `git push overleaf`,
  `git pull overleaf`, `git subtree` or a force push against that remote: Overleaf refuses
  non-fast-forward pushes, and subtree replaced a whole paper folder with `main.tex` in testing.
- A reported conflict changed nothing on either side. Show the file and lines, let the person
  choose, commit, sync again.
- A push refused because someone edited Overleaf during the run: run `sync` again.
- A sync that removes files from the folder (co-authors deleted them on Overleaf) commits the
  removal: name the removed files to the person (`git show --stat HEAD`).
- Pushing the repository to GitHub is a separate decision; ask.

## Verification

- Note the Overleaf head that `check` reports before the sync.
- After a sync that pushed, `sync` prints `Pushed to Overleaf (<branch> now <hash>)`. Run `check`
  again: the head it reports must match that hash.
- After a no-op sync (`Overleaf already had everything from this folder.`, no hash printed), the
  head `check` reports must equal the one noted before the sync.
- `git log -1 -- <folder>` shows the local `Sync <folder> with Overleaf <hash>` commit when
  Overleaf had edits; its hash matches the Overleaf head.
- Maintainers test script changes with the plugin's sync scenario suite, which runs against a
  local stand-in that refuses force pushes like Overleaf. It is not part of this skill folder.
