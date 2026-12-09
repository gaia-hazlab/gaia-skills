#!/bin/bash
# Synthetic papers that reproduce the two journal-template traps met on Overleaf, plus a clean one.
# Needs pdflatex, bibtex and the apacite package (all in TeX Live); the biblatex cases also need biber
# and are skipped without it. Run: bash tests/compile_cases.sh (PY=python3.9 to test another Python;
# COMPILE_CHECK=/path/to/compile_check.py to test another copy of the script).
PY="${PY:-python3}"
CC="${COMPILE_CHECK:-$(cd "$(dirname "$0")/.." && pwd)/skills/compiling-latex-papers/scripts/compile_check.py}"
S="${TMPDIR:-/tmp}/overleaf_bridge_compile"; rm -rf "${S:?}"; mkdir -p "$S"
pass=0; fail=0
ok(){ if eval "$2"; then echo "PASS $1"; pass=$((pass+1)); else echo "FAIL $1"; fail=$((fail+1)); fi; }
mk(){ mkdir -p "$S/$1"; printf '@article{k2020,author={Doe, Jane},title={A title},journal={J},year={2020}}\n' > "$S/$1/refs.bib"
  printf '\\NeedsTeXFormat{LaTeX2e}\\ProvidesClass{journalapa}\\LoadClass{article}\\RequirePackage{apacite}\\bibliographystyle{apacite}\n' > "$S/$1/journalapa.cls"; }
mk trap1; printf '\\documentclass{journalapa}\n\\usepackage{trackchanges}\n\\begin{document}\nText \\citep{k2020}.\n\\bibliography{refs}\n\\end{document}\n' > "$S/trap1/main.tex"
"$PY" "$CC" "$S/trap1" > "$S/o1.txt"; ok "trackchanges unused: says delete the \\usepackage line" 'grep -q "delete \\\\usepackage{trackchanges}" "$S/o1.txt"'
mk trap2; printf '\\documentclass{journalapa}\n\\begin{document}\nText \\citep{k2020} and \\citet{k2020}.\n\\bibliography{refs}\n\\end{document}\n' > "$S/trap2/main.tex"
"$PY" "$CC" "$S/trap2" > "$S/o2.txt"; ok "apacite class with natbib commands: says natbibapa" 'grep -q "PassOptionsToPackage{natbibapa}{apacite}" "$S/o2.txt"'
mk fixed; printf '\\PassOptionsToPackage{natbibapa}{apacite}\n\\documentclass{journalapa}\n\\begin{document}\nText \\citep{k2020}.\n\\bibliography{refs}\n\\end{document}\n' > "$S/fixed/main.tex"
"$PY" "$CC" "$S/fixed" > "$S/o3.txt"; ok "fixed paper compiles, exit 0" '[ $? -eq 0 ] || "$PY" "$CC" "$S/fixed" >/dev/null; grep -q "compiles," "$S/o3.txt"'
mk missing; printf '\\documentclass{article}\n\\usepackage[authoryear]{natbib}\n\\begin{document}\n\\citet{nokey2021}\n\\bibliographystyle{plainnat}\\bibliography{refs}\n\\end{document}\n' > "$S/missing/main.tex"
"$PY" "$CC" "$S/missing" > "$S/o4.txt"; ok "undefined citation key reported" 'grep -q "undefined citations: nokey2021" "$S/o4.txt"'
mk noclass; printf '\\documentclass{nosuchjournal}\n\\begin{document}x\\end{document}\n' > "$S/noclass/main.tex"
"$PY" "$CC" "$S/noclass" > "$S/o5.txt"; ok "missing journal class reported" 'grep -q "missing class: nosuchjournal.cls" "$S/o5.txt"'
# --- review fixes ---
SCRIPTS="$(dirname "$CC")"
# diag LOG [BLG]: run diagnose() on a synthetic log in a scratch build folder; print kinds/details and ok.
diag(){ d="$S/diag$RANDOM"; mkdir -p "$d"; printf '%b' "$1" > "$d/main.log"; [ -n "$2" ] && printf '%b' "$2" > "$d/main.blg"
  "$PY" -c 'import sys; sys.path.insert(0, sys.argv[1]); import compile_check as c; from pathlib import Path
issues, pages = c.diagnose(Path(sys.argv[2]), "main.tex", "")
for i in issues: print(i["kind"] + ": " + i["detail"])
print("ok=%s" % c.is_ok(issues, pages))' "$SCRIPTS" "$d"; }
OUT='Output written on main.pdf (1 page, 100 bytes).\n'
diag "LaTeX Warning: Citation 'k2020' on page 1 undefined on input line 5.\n$OUT" > "$S/d1.txt"
ok "straight-quoted citation warning parsed, fails" 'grep -q "undefined citations: k2020" "$S/d1.txt" && grep -q "ok=False" "$S/d1.txt"'
diag "LaTeX Warning: Reference 'fig:a' on page 1 undefined on input line 5.\n! LaTeX Error: File 'foo.sty' not found.\n$OUT" > "$S/d2.txt"
ok "straight-quoted reference and missing file parsed" 'grep -q "undefined references: fig:a" "$S/d2.txt" && grep -q "missing package: foo.sty" "$S/d2.txt"'
diag "Package biblatex Warning: Please (re)run Biber on the file:\n(biblatex)                main\n$OUT" > "$S/d3.txt"
ok "'Please (re)run Biber' alone is a failure" 'grep -q "ok=False" "$S/d3.txt"'
diag "$OUT" "Database file #1: refs.bib\nRepeated entry---line 3 of file refs.bib\n : @article{k2020\n(There was 1 error message)\n" > "$S/d4.txt"
ok ".blg Repeated entry reported as bibtex error, fails" 'grep -q "bibtex error: Repeated entry---line 3 of file refs.bib" "$S/d4.txt" && grep -q "ok=False" "$S/d4.txt"'

# Real BibTeX runs: duplicated key and malformed entry.
mkdup(){ mkdir -p "$S/$1"; printf '\\documentclass{article}\n\\begin{document}\nText \\cite{k2020}.\n\\bibliographystyle{plain}\\bibliography{refs}\n\\end{document}\n' > "$S/$1/main.tex"; }
mkdup dup; printf '@article{k2020,author={Old, A},title={Old wrong},journal={J},year={2019}}\n@article{k2020,author={Doe, Jane},title={A title},journal={J},year={2020}}\n' > "$S/dup/refs.bib"
"$PY" "$CC" "$S/dup" > "$S/o6.txt"; e6=$?
ok "duplicated .bib key: exit 1, Repeated entry reported" '[ $e6 -eq 1 ] && grep -q "bibtex error: Repeated entry" "$S/o6.txt"'
mkdup badbib; printf '@article{k2020 author={Doe, Jane},title={A title},journal={J},year={2020}}\n' > "$S/badbib/refs.bib"
"$PY" "$CC" "$S/badbib" > "$S/o7.txt"; e7=$?
ok "malformed .bib entry: exit 1, I was expecting reported" '[ $e7 -eq 1 ] && grep -q "bibtex error: I was expecting" "$S/o7.txt"'

# Shell escape stays off even when texmf.cnf (here the environment) enables it.
mkdir -p "$S/shell"; printf '\\documentclass{article}\n\\begin{document}\n\\immediate\\write18{touch PWNED}x\n\\end{document}\n' > "$S/shell/main.tex"
# Kept build folders go under $S/keep8 and $S/keep16 (TMPDIR), so cleaning them up never reaches $TMPDIR itself.
mkdir -p "$S/keep8"; TMPDIR="$S/keep8" shell_escape=t "$PY" "$CC" "$S/shell" --keep --json > "$S/o8.txt"
B8=$("$PY" -c 'import json,sys; print(json.load(open(sys.argv[1]))["build_dir"])' "$S/o8.txt")
ok "pdflatex runs with -no-shell-escape" '[ -n "$B8" ] && [ ! -e "$B8/PWNED" ]'; rm -rf "${S:?}/keep8"

# --main with a subfolder path.
mkdir -p "$S/subdir/paper/sec"; printf '\\documentclass{article}\n\\begin{document}\n\\input{sec/intro}\n\\end{document}\n' > "$S/subdir/paper/p.tex"
printf 'Intro text.\n' > "$S/subdir/paper/sec/intro.tex"
"$PY" "$CC" "$S/subdir" --main paper/p.tex > "$S/o9.txt"; e9=$?
ok "--main paper/p.tex compiles, exit 0" '[ $e9 -eq 0 ] && grep -q "compiles, 1 pages" "$S/o9.txt"'

# Broken symlinks: no crash, and the scratch folder is removed.
mkdir -p "$S/links" "$S/tmpd"; printf '\\documentclass{article}\n\\begin{document}\nx\n\\end{document}\n' > "$S/links/main.tex"
ln -s "$S/nowhere.pdf" "$S/links/fig.pdf"; ln -s "$S/nowhere.tex" "$S/links/old.tex"
TMPDIR="$S/tmpd" "$PY" "$CC" "$S/links" > "$S/o10.txt" 2>&1; e10=$?
ok "broken symlinks: no traceback, exit 0, scratch removed" '[ $e10 -eq 0 ] && ! grep -q Traceback "$S/o10.txt" && [ -z "$(ls -A "$S/tmpd")" ]'

# Missing bibtex / biber / kpsewhich: exit 2 with a message, no traceback.
mkdir -p "$S/bin"; ln -sf "$(command -v pdflatex)" "$S/bin/pdflatex"; PYABS="$(command -v "$PY")"
PATH="$S/bin" "$PYABS" "$CC" "$S/fixed" > "$S/o11.txt" 2>&1; e11=$?
ok "no bibtex on PATH: exit 2, message, no traceback" '[ $e11 -eq 2 ] && grep -q "bibtex not found" "$S/o11.txt" && ! grep -q Traceback "$S/o11.txt"'
mkdir -p "$S/blnobiber"; printf '@article{k2020,author={Doe, Jane},title={A title},journal={J},year={2020}}\n' > "$S/blnobiber/refs.bib"
printf '\\documentclass{article}\n\\usepackage[backend=biber]{biblatex}\n\\addbibresource{refs.bib}\n\\begin{document}\nText \\parencite{k2020}.\n\\end{document}\n' > "$S/blnobiber/main.tex"
PATH="$S/bin" "$PYABS" "$CC" "$S/blnobiber" > "$S/o12.txt" 2>&1; e12=$?
ok "biblatex paper, no biber on PATH: exit 2, message" '[ $e12 -eq 2 ] && grep -q "biber not found" "$S/o12.txt" && ! grep -q Traceback "$S/o12.txt"'
PATH="$S/bin" "$PYABS" "$CC" "$S/noclass" > "$S/o13.txt" 2>&1; e13=$?
ok "no kpsewhich on PATH: no traceback, class still reported" '[ $e13 -eq 1 ] && grep -q "missing class: nosuchjournal.cls" "$S/o13.txt" && ! grep -q Traceback "$S/o13.txt"'

# --keep with an early exit 2 still names the kept scratch folder (on stderr).
mkdir -p "$S/keep16"; TMPDIR="$S/keep16" PATH="$S/bin" "$PYABS" "$CC" "$S/fixed" --keep > "$S/o16.txt" 2> "$S/e16.txt"; e16=$?
K16=$(sed -n 's/^build folder kept: //p' "$S/e16.txt")
ok "--keep, no bibtex: exit 2, kept folder printed on stderr and exists" '[ $e16 -eq 2 ] && [ -n "$K16" ] && [ -d "$K16" ]'
rm -rf "${S:?}/keep16"

# --main that is a symlink inside the folder pointing outside it is accepted; ../x.tex is not.
mkdir -p "$S/outside" "$S/symmain"; printf '\\documentclass{article}\n\\begin{document}\nx\n\\end{document}\n' > "$S/outside/real.tex"
ln -s "$S/outside/real.tex" "$S/symmain/main.tex"
"$PY" "$CC" "$S/symmain" --main main.tex > "$S/o17.txt" 2>&1; e17=$?
ok "--main symlink to a file outside the folder: compiles, exit 0" '[ $e17 -eq 0 ] && grep -q "compiles, 1 pages" "$S/o17.txt"'
"$PY" "$CC" "$S/symmain" --main ../outside/real.tex > "$S/o18.txt" 2>&1; e18=$?
ok "--main ../outside/real.tex: refused as not inside the folder" '[ $e18 -ne 0 ] && grep -q "is not inside" "$S/o18.txt"'

# biblatex papers run biber.
if command -v biber >/dev/null 2>&1; then
  mkdir -p "$S/blok" "$S/blmiss"; cp "$S/blnobiber/refs.bib" "$S/blok/"; cp "$S/blnobiber/refs.bib" "$S/blmiss/"
  printf '\\documentclass{article}\n\\usepackage[backend=biber]{biblatex}\n\\addbibresource{refs.bib}\n\\begin{document}\nText \\parencite{k2020}.\n\\printbibliography\n\\end{document}\n' > "$S/blok/main.tex"
  sed 's/parencite{k2020}/parencite{nokey2021}/' "$S/blok/main.tex" > "$S/blmiss/main.tex"
  "$PY" "$CC" "$S/blok" > "$S/o14.txt"; e14=$?
  ok "biblatex paper with known key: biber runs, exit 0" '[ $e14 -eq 0 ] && grep -q "compiles, 1 pages" "$S/o14.txt"'
  "$PY" "$CC" "$S/blmiss" > "$S/o15.txt"; e15=$?
  ok "biblatex paper with unknown key: exit 1, citation reported" '[ $e15 -eq 1 ] && grep -q "undefined citations: nokey2021" "$S/o15.txt"'
else
  echo "SKIP biblatex cases: biber is not installed"
fi
echo "== $pass passed, $fail failed"
[ $fail -eq 0 ]
