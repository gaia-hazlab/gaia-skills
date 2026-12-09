# gaia-overleaf-bridge

Takes a paper kept in a git repository to a compiling Overleaf project and keeps the two in step,
over Overleaf's own git remote, without force pushes and without handling the Overleaf token.
Built while taking a JGR: Machine Learning and Computation Commentary from GitHub to Overleaf;
every failure met then is recorded in the skills' `references/lessons.md`. Maintainer: @mdenolle.

> [!WARNING]
> **Work in development, not evaluated. Treat these skills with caution.** No Repère leaderboard
> row scores them yet; the cases under `evals/` are pilots. Check what is pushed to Overleaf and
> what compiles before you rely on it.

## Skills and agent

| Piece | What it does |
| --- | --- |
| `syncing-overleaf-projects` | Configure, check and run a three-way sync between one repository folder and an Overleaf project; first-sync rules for a project that already holds a class file, and a refusal when it seems to hold another paper |
| `compiling-latex-papers` | Compile a scratch copy like Overleaf does and explain each failure with its fix; fetch and normalize BibTeX from doi.org; list cited-but-missing keys |
| `overleaf-publisher` (agent) | Runs folder, compile, bibliography, sync and figure checks in order and reports what compiled and what was pushed |

## What it may run

Paths are relative to the plugin folder.

| Command | What it runs | Network |
| --- | --- | --- |
| `python3 skills/syncing-overleaf-projects/scripts/overleaf_sync.py configure` | `git remote add`, `git config` in the current repository only: remote `overleaf`, `credential.https://git.overleaf.com.username=git`, `overleaf.<remote>.prefix` | none |
| `python3 .../overleaf_sync.py check` | `git ls-remote`, `git ls-files`, `kpsewhich` (if installed) | git.overleaf.com, the project the person names, read only |
| `python3 .../overleaf_sync.py sync` | `git clone`, `fetch`, `merge`, `push` (fast-forward only) in a private clone under `.git/overleaf/<remote>/`; then copies the merged files into the paper folder (removing files co-authors deleted on Overleaf) and runs `git add`, `git rm --cached`, `git commit` for that folder only | git.overleaf.com, the project the person names |
| `python3 skills/compiling-latex-papers/scripts/compile_check.py <folder>` | `pdflatex -no-shell-escape`, `bibtex` or `biber`, `kpsewhich` (if installed), on a copy under `$TMPDIR` | none |
| `python3 skills/compiling-latex-papers/scripts/fetch_bibtex.py ...` | HTTPS requests only; writes the `.bib` named by `--out` | doi.org content negotiation, for the DOIs and arXiv ids the person gives; doi.org redirects to the registry that holds the DOI (Crossref, DataCite) |
| `git add`, `git commit`, `git show --stat` in the person's repository | | none |
| The repository's own figure scripts (for example `python3 make_figures.py`), to render PNGs for the figure check | whatever those scripts run | none from the plugin; the agent asks before a script downloads more than 1 GB |

Every Overleaf request goes through git, which takes the token from the person's own credential
helper or asks the person at a terminal prompt. The plugin never reads, stores or types the token,
and never changes git configuration outside the repository. If no credential helper stores the
token, the agent's `sync` cannot answer git's prompt and stops with "git has no stored Overleaf
token"; the person then runs `sync` themselves, or sets up a credential helper themselves (a
repository-scoped one is enough). The environment variable `OVERLEAF_REMOTE` sets the default
for `overleaf_sync.py --remote` (otherwise `overleaf`). Nothing else uses the network: the agent
has no web tool, and web references without a DOI are written only from a page or PDF the person
supplies.

### Why the agent has Bash, Write and Edit

`overleaf-publisher` has `tools: Read, Edit, Write, Glob, Grep, Bash`.

- **Bash** runs the commands in the table above: the three scripts, `git add` / `git commit` in
  the person's repository, and the repository's figure scripts. Overleaf is written only through
  `overleaf_sync.py sync`. The agent never runs `git push` or `git pull` against the `overleaf`
  remote, `git subtree`, a force push, or `git config --global`.
- **Edit** applies the fixes `compile_check.py` prints (a `\usepackage` line, the `natbibapa`
  option) and fixes `.bib` entries.
- **Write** writes new `.bib` entries and figure files inside the repository.

The agent asks first before deleting files, writing outside the repository (other than the
scratch compile copy), `sync --replace-overleaf`, `--folder-moved` or `--sync-point`, pushing to
GitHub, and any download over 1 GB.

## Requirements

git 2.26 or later (`overleaf_sync.py` exits with a message on older git), Python 3.9 or later
(standard library only), TeX Live (or MacTeX) for the compile check, with `biber` for biblatex
papers, and an Overleaf plan with Git integration.

## Tests and evaluation

Run from the plugin folder. None of them contacts Overleaf or doi.org.

- `bash tests/sync_scenarios.sh`: 37 sync scenarios (50 checks) against a local bare repository
  that refuses force pushes like Overleaf. Needs perl and git 2.28 or later (the suite creates
  repositories with `git init -b`). `PYTHON=` picks the interpreter, `OVERLEAF_SYNC=` another copy
  of the script. Each suite exits non-zero if any case fails.
- `bash tests/compile_cases.sh`: 22 compile cases; the 2 biblatex cases are skipped without `biber`.
  `PY=` picks the interpreter, `COMPILE_CHECK=` another copy of the script.
- `bash tests/bib_cases.sh`: 15 offline cases for `fetch_bibtex.py`, with the registry replaced by
  fixture records. `PYTHON=` picks the interpreter, `FB=` another copy of the script.
- `evals/`: evaluation plan and the pilot cases for `claude plugin eval`.

## Install

```bash
claude plugin marketplace add gaia-hazlab/gaia-skills
claude plugin install gaia-overleaf-bridge@gaia-skills
```
