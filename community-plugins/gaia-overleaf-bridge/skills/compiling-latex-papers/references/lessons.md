# Failures met when compiling a journal paper for Overleaf

Each entry: what happened, why, and what the scripts now do. Source: taking a JGR: Machine Learning
and Computation Commentary from a public GitHub repository to Overleaf, December 2026. "Verified" means
the behavior was reproduced in a scratch repository or by compiling, not only read.

## Compile

| What happened | Cause | Fix |
|---|---|---|
| `LaTeX Error: File 'trackchanges.sty' not found` on Overleaf | AGU's template zip ships `trackchanges.sty`; TeX Live does not have it. The manuscript loaded it without using it. | Delete the `\usepackage` line (or upload the file if `\added`, `\deleted`, `\replaced` are used). `compile_check.py` says which. |
| After that: `Undefined control sequence` at every `\citep`/`\citet`; BibTeX "found no \citation commands" | `agujournal2019.cls` loads `apacite`, not natbib; pandoc `--natbib` writes natbib commands. | `\PassOptionsToPackage{natbibapa}{apacite}` on the line before `\documentclass`, in the `.tex` and in the pandoc template. |
| Local compile used a stub class and passed while Overleaf failed | The stub did not load apacite. | Compile with the journal's real class before trusting a local pass. |
| A test copy made with `git archive` lacked the manuscript | `.gitattributes` export-ignore (used to keep the paper out of the Zenodo release) also applies to `git archive`. | Copy tracked files with `git ls-files`, not `git archive`, when testing. |
| Review: a biblatex paper with no resolved citation was reported as compiling | No biber run; biblatex writes `Citation 'key'` with a straight quote, which the log reader missed. | `compile_check.py` runs biber for biblatex, reads both quote styles, and counts "Please (re)run Biber" as undefined citations. Verified by compiling. |
| Review: a .bib with the same key twice compiled with the old entry and was reported as compiling | BibTeX keeps the first entry and only logs `Repeated entry` in the .blg. | `compile_check.py` reports BibTeX errors from the .blg as `bibtex error`; `fetch_bibtex.py --out` refuses a key already in the file unless `--replace`. Verified by compiling. |
| Review: pdflatex on co-authors' text could run shell commands where shell escape is enabled | `\write18` runs when the TeX installation allows it. | Every pdflatex pass runs with `-no-shell-escape`. Verified with `shell_escape=t` in the environment. |

## Bibliography

| What happened | Fix |
|---|---|
| Hand-written entries had wrong or missing fields | Fetch every DOI and arXiv record from its registry (doi.org content negotiation), check title, authors, venue, year against the registry, then against the claim in the text. 32 entries done this way compiled with 0 BibTeX warnings. |
| Review: `--check` missed `\parencite`/`\textcite`, counted `*` from `\nocite{*}` and keys in comments (the key pattern knew only `\cite...` and `\nocite`) | Any `\...cite...` command counts, comments are ignored, `\nocite{*}` prints n/a for unused keys. |
| Crossref BibTeX arrives on one line, with `month=Sept` (invalid), a `dx.doi.org` url, raw Unicode | `fetch_bibtex.py` parses fields, writes `month = sep`, a `https://doi.org/` url, LaTeX accents (`{\c{c}}`, `{\"u}`), `--` page ranges. |
| arXiv `eprint` without a version resolves to the newest version | Pass the version that was read, `arXiv:2306.08754v4`: `fetch_bibtex.py` writes `eprint = {2306.08754v4}` and `archiveprefix = {arXiv}` (the DOI itself has no version). |
| News pages: registry-style corporate author where the page has a byline | Use the byline from the page the person supplied; if there is none, report the entry for the person to fill. |
| Review: registry titles carried `&`, `%` and HTML tags such as `<i>` into the .bib (registries return titles as HTML) | `fetch_bibtex.py` turns the tags into LaTeX (or drops them) and escapes `& % # _ $`. `<scp>ERA5</scp>` becomes plain ERA5: brace it as `{ERA5}` by hand if the style lowercases titles. |
| A cited dataset's DOI resolved to a different host than the text said | Report what the DOI resolves to; correct the text, not the entry. |

## Figures

| What happened | Fix |
|---|---|
| Criterion names printed at 6 pt on a 6.5 in column; large empty areas | Draw at the printed width; smallest text 10 pt, labels 13 to 14 pt; enlarge markers to fill cells; rotate column names that are wider than a column. |
| Every font increase created new label collisions | Keep label positions in the data table (`label_pos`), add positions when needed (for example past the end of a range bar), render and look after each change. |
| A legend band above the plot wasted a tenth of the height | Put the legend in empty plot area for the journal version. |
| Slide and journal versions share code; fixing one broke the other | Render and inspect both after every change. |

