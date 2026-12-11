---
name: compiling-latex-papers
description: >-
  Checks that a LaTeX paper folder compiles the way Overleaf will compile it (pdflatex, bibtex,
  two more passes on a scratch copy), explains each failure with its fix, and builds or verifies
  the .bib from DOI and arXiv registries through doi.org. Knows the journal-template traps met on
  AGU's agujournal2019 class (apacite versus natbib citations, trackchanges.sty). Use when the
  user asks "does my paper compile", "Overleaf shows an error", "citations print as ?", "build
  the bibliography", "check my references", or before a first push to Overleaf.
---

# Compiling LaTeX papers

`$SKILL_DIR` below stands for this skill's folder (the base directory Claude Code shows when the
skill loads). Replace it with that absolute path before running a command. The scripts use the
Python standard library only (Python 3.9 or later). `compile_check.py` needs TeX Live
(`pdflatex`, and `bibtex` or `biber`, whichever the paper uses, and `kpsewhich` if installed,
to sharpen missing-class and missing-package messages); `fetch_bibtex.py` needs network access to
doi.org. Failures met so far, with causes and fixes:
[references/lessons.md](references/lessons.md).

## 1. Compile a scratch copy

```bash
python3 $SKILL_DIR/scripts/compile_check.py <folder>            # --main <file>.tex if several files have \documentclass
python3 $SKILL_DIR/scripts/compile_check.py <folder> --json     # machine-readable report; --keep keeps the build
```

It runs pdflatex, then bibtex (or biber when the paper loads biblatex or uses
`\addbibresource`; bibtex again for biblatex with `backend=bibtex`), then pdflatex twice, all on
a copy. The folder itself is never written, and shell escape is always off (`-no-shell-escape`),
so a `\write18` in co-authors' text runs nothing. `--main` may name a file in a subfolder
(`paper/main.tex`); LaTeX then runs in that subfolder of the copy. A `--main` outside the folder
stops with "is not inside". Dangling symbolic links in the folder are skipped; valid links are
copied as their targets.

Exit 0 means a PDF with no errors and no undefined citations. 1 means problems, each printed with
its fix; the failing kinds include `bibtex error` (a repeated key or a malformed entry in the
.bib, read from the .blg) and `biber error`, and "Please (re)run Biber" counts as undefined
citations. 2 means a tool is missing: pdflatex, or the bibtex or biber the paper needs ("not
found: the paper needs it for its bibliography"). Apply the fixes and rerun until it prints
`compiles`.

The two journal-template traps it knows:
- `trackchanges.sty` (and similar files) ship only inside a journal's template zip, not in TeX
  Live. Delete the `\usepackage` line if nothing uses `\added`, `\deleted` or `\replaced`;
  otherwise upload the file.
- A class that loads `apacite` (AGU's `agujournal2019`) does not define natbib's `\citep` and
  `\citet`, which pandoc `--natbib` writes. Add `\PassOptionsToPackage{natbibapa}{apacite}` on
  the line before `\documentclass`. If the `.tex` is generated from a pandoc template, fix the
  template too.

A local pass with a stub class proves nothing about Overleaf: compile with the journal's real
class (the first Overleaf sync brings back a class uploaded there).

## 2. Bibliography

```bash
python3 $SKILL_DIR/scripts/fetch_bibtex.py --check <folder>/<refs>.bib       # cited-but-missing and unused keys
python3 $SKILL_DIR/scripts/fetch_bibtex.py key=doi:10.xxxx/yyy key2=arXiv:2401.01234v2 --out <refs>.bib
```

`--check` counts every `\...cite...` command (natbib and biblatex alike) and `\nocite`, ignores
TeX comments, and reads pandoc `@key` citations in `.md` files. With `\nocite{*}` it prints
"n/a" for unused keys.

The second form fetches each record from its registry, sets the key, writes accents as LaTeX,
turns registry HTML in titles into LaTeX and escapes `& % # _ $`, normalizes month and page
ranges, and prints title, first author and year. Compare each with the claim it supports in the
text. Prefer the published version over the preprint. Give the arXiv version that was read
(`arXiv:<id>vN`): the script keeps it as `eprint = {<id>vN}` with `archiveprefix = {arXiv}`,
because the DOI names no version. `\textsubscript` in a title needs a LaTeX kernel from 2015 or
later (older ones need `fixltx2e`).

`--out` refuses a key already in the file ("refused KEY: key already in ...") and still writes
the others, with exit 1. `--replace` (only with `--out`) removes the old entry and writes the new
one at the end of the file; it also collapses runs of blank lines elsewhere in the file, so show
the person `git diff` of the .bib. A failed identifier (network error, unknown DOI) prints
`FAILED key (ident): <error type>: ...`; the other entries are still written, with exit 1.

Web pages and reports without a DOI: write the entry only from a page or PDF the person supplies
in the repository or the conversation (author or organization, title, date, URL, access date).
Otherwise list the key and URL for the person to fill. Never invent a field: an unresolved DOI is
reported to the person, not filled in.

## Verification

Report the page count and any remaining BibTeX or Biber warnings from the final
`compile_check.py` run. Maintainers test script changes with the plugin's compile and
bibliography suites; they are not part of this skill folder.
