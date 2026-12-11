#!/bin/bash
# Offline cases for skills/compiling-latex-papers/scripts/fetch_bibtex.py: --check key extraction,
# BibTeX normalization and escaping, arXiv versions, --out duplicate keys, per-identifier network errors.
# No network: the registry is replaced by fixture files (get() is patched). Run: bash tests/bib_cases.sh
# FB=<path to fetch_bibtex.py> and PYTHON=<interpreter> override the defaults.
FB="${FB:-$(cd "$(dirname "$0")/.." && pwd)/skills/compiling-latex-papers/scripts/fetch_bibtex.py}"
PY="${PYTHON:-python3}"
S="${TMPDIR:-/tmp}/overleaf_bridge_bib"; rm -rf "${S:?}"; mkdir -p "$S/fx"
pass=0; fail=0
ok(){ if eval "$2"; then echo "PASS $1"; pass=$((pass+1)); else echo "FAIL $1"; fail=$((fail+1)); sed 's/^/    /' "$S/out.txt" 2>/dev/null; fi; }

# Driver: imports the script, serves registry answers from $S/fx/<doi with / as _>.{bib,json,err}.
cat > "$S/drive.py" <<'EOF'
import http.client, importlib.util, socket, sys, urllib.error, urllib.parse
from pathlib import Path
fb, fx = sys.argv[1], Path(sys.argv[2])
spec = importlib.util.spec_from_file_location("fetch_bibtex", fb)
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
ERR = {"timeout": lambda: socket.timeout("The read operation timed out"),
       "disconnected": lambda: http.client.RemoteDisconnected("Remote end closed connection without response"),
       "incomplete": lambda: http.client.IncompleteRead(b"partial"),
       "reset": lambda: ConnectionResetError(54, "Connection reset by peer"),
       "urlerror": lambda: urllib.error.URLError("nodename nor servname provided")}
def get(url, accept):
    base = urllib.parse.unquote(url.split("doi.org/", 1)[1]).replace("/", "_")
    err = fx / (base + ".err")
    if err.exists():
        raise ERR[err.read_text().strip()]()
    return (fx / (base + (".bib" if "bibtex" in accept else ".json"))).read_text()
m.get = get
sys.argv = ["fetch_bibtex.py"] + sys.argv[3:]
sys.exit(m.main())
EOF
run(){ "$PY" -I "$S/drive.py" "$FB" "$S/fx" "$@" > "$S/out.txt" 2>&1; }
csl(){ printf '{"author":[{"family":"%s"}],"issued":{"date-parts":[[%s]]},"title":"%s"}' "$2" "$3" "$4" > "$S/fx/$1.json"; }

# Fixtures (synthetic records, not real registry answers)
printf '@article{Wrong_2020, title={Ocean noise from Müller}, volume={1}, DOI={10.1000/plain}, journal={Earth {\\&} Space Science}, author={Müller, Jürgen}, year={2020}, month=Sept, pages={1–9}, url={http://dx.doi.org/10.1000/plain}}' > "$S/fx/10.1000_plain.bib"
csl 10.1000_plain Müller 2020 "Ocean noise"
printf '@article{X, title={A & B: 50%% of <i>P</i>-waves, #1 in CO<sub>2</sub> for <scp>EQT</scp> with snake_case &amp; $\\alpha_1$ cost}, journal={J. Geo & Phys}, DOI={10.1000/special}, url={https://doi.org/10.1000/special}, year={2021}}' > "$S/fx/10.1000_special.bib"
csl 10.1000_special Doe 2021 "special"
printf '@misc{Y, title={One $5 fee}, DOI={10.1000/dollar}, year={2021}}' > "$S/fx/10.1000_dollar.bib"; csl 10.1000_dollar Doe 2021 "dollar"
printf '@misc{https://doi.org/10.48550/arxiv.2306.08754, doi = {10.48550/ARXIV.2306.08754}, url = {https://arxiv.org/abs/2306.08754}, author = {Doe, Jane}, title = {A preprint}, publisher = {arXiv}, year = {2023}}' > "$S/fx/10.48550_arXiv.2306.08754.bib"
csl 10.48550_arXiv.2306.08754 Doe 2023 "A preprint"
for e in timeout disconnected incomplete reset urlerror; do echo $e > "$S/fx/10.1000_$e.err"; done
printf '@article{N, title={New title}, DOI={10.1000/new}, year={2022}}' > "$S/fx/10.1000_new.bib"; csl 10.1000_new Doe 2022 "New title"

# --- --check key extraction
mkdir -p "$S/c1"; printf '@article{smith2020,title={a}}\n@article{doe2021,title={b}}\n@article{lee2019,title={c}}\n@article{kim2018,title={d}}\n@article{wu2017,title={e}}\n@article{li2016,title={f}}\n' > "$S/c1/refs.bib"
printf '\\documentclass{article}\\usepackage{biblatex}\\begin{document}\n\\parencite{smith2020} \\textcite[p.~3]{doe2021} \\autocite{lee2019} \\footcite{kim2018} \\Cite{wu2017} \\citeA{li2016}\n\\end{document}\n' > "$S/c1/main.tex"
run --check "$S/c1/refs.bib"; ok "check: biblatex \\parencite/\\textcite/\\autocite/\\footcite/\\Cite/\\citeA all counted" 'grep -q "^6 cited, 6 in refs.bib" $S/out.txt && grep -q "cited but missing: none" $S/out.txt && grep -q "not cited: none" $S/out.txt'

mkdir -p "$S/c2"; printf '@article{smith2020,title={a}}\n@article{doe2021,title={b}}\n@article{extra1999,title={c}}\n' > "$S/c2/refs.bib"
printf '\\documentclass{article}\\begin{document}\nText \\cite{%%\n  smith2020,%%\n  doe2021} and 5\\%% more.\n%% \\cite{ghost2000}\n\\nocite{*}\n\\bibliography{refs}\\end{document}\n' > "$S/c2/main.tex"
run --check "$S/c2/refs.bib"; rc=$?
ok "check: %%-split keys read, commented \\cite ignored, \\nocite{*} not a key, exit 0" '[ $rc -eq 0 ] && grep -q "^2 cited" $S/out.txt && grep -q "cited but missing: none" $S/out.txt && ! grep -q "ghost2000" $S/out.txt'
ok "check: \\nocite{*} gives no unused-key list" 'grep -q "not cited: n/a" $S/out.txt && ! grep -q "extra1999" $S/out.txt'

mkdir -p "$S/c3"; printf '@article{smith2020,title={a}}\n@article{doe2021,title={b}}\n@misc{era5,title={c}}\n@misc{unused1,title={d}}\n' > "$S/c3/refs.bib"
printf 'As @smith2020: shown [@era5] and [see @doe2021, p. 3]. Mail jane@uw.edu or @doe2021.\n' > "$S/c3/paper.md"
run --check "$S/c3/refs.bib"
ok "check: pandoc @keys without trailing punctuation or year rule, emails ignored" 'grep -q "^3 cited" $S/out.txt && grep -q "cited but missing: none" $S/out.txt && grep -q "not cited: unused1$" $S/out.txt && ! grep -q "uw.edu" $S/out.txt'

# --- normalization kept (month, pages, url, accents, existing {\&})
run k1=doi:10.1000/plain
ok "normalize: key, month, -- pages, doi.org url, accents, {\\&} untouched" 'grep -q "^@article{k1," $S/out.txt && grep -q "month *= sep" $S/out.txt && grep -q "pages *= {1--9}" $S/out.txt && grep -q "url *= {https://doi.org/10.1000/plain}" $S/out.txt && grep -q "M{\\\\\"u}ller" $S/out.txt && grep -qF "Earth {\\&} Space" $S/out.txt'

# --- special characters and HTML
run k2=10.1000/special
ok "escape: & %% # _ escaped, <i>/<sub> to LaTeX, <scp> stripped, &amp; decoded, math kept" 'grep -qF "title   = {A \\& B: 50\\% of \\textit{P}-waves, \\#1 in CO\\textsubscript{2} for EQT with snake\\_case \\& \$\\alpha_1\$ cost}" $S/out.txt'
ok "escape: journal & escaped" 'grep -qF "journal = {J. Geo \\& Phys}" $S/out.txt'
run k3=10.1000/dollar
ok "escape: lone \$ escaped" 'grep -qF "title = {One \\\$5 fee}" $S/out.txt'

# --- arXiv version
run p1=arXiv:2306.08754v4
ok "arXiv: eprint keeps v4, DOI without version, note printed" 'grep -qF "eprint        = {2306.08754v4}" $S/out.txt && grep -qF "doi           = {10.48550/arXiv.2306.08754}" $S/out.txt && grep -qF "archiveprefix = {arXiv}" $S/out.txt && grep -q "note: version kept as eprint" $S/out.txt'
run p2=2306.08754
ok "arXiv: no version, no eprint" 'grep -q "^@misc{p2," $S/out.txt && ! grep -q "eprint *=" $S/out.txt'

# --- network errors per identifier
rm -f "$S/o.bib"; run a=10.1000/plain b=10.1000/timeout c=10.1000/disconnected d=10.1000/incomplete e=10.1000/reset f=10.1000/urlerror g=10.1000/new --out "$S/o.bib"; rc=$?
ok "network: each failure reported, other entries written, exit 1" '[ $rc -eq 1 ] && [ "$(grep -c "^FAILED" $S/out.txt)" -eq 5 ] && grep -q "^@article{a," $S/o.bib && grep -q "^@article{g," $S/o.bib && ! grep -q Traceback $S/out.txt'

# --- --out with a key already present
printf '@article{smith2020,\n  title = {Old wrong}\n}\n\n@article{keep1,\n  title = {Kept}\n}\n' > "$S/d.bib"; cp "$S/d.bib" "$S/d0.bib"
run smith2020=10.1000/new other=10.1000/plain --out "$S/d.bib"; rc=$?
ok "out: existing key refused with message, other key appended, exit 1" '[ $rc -eq 1 ] && grep -q "refused smith2020: key already in" $S/out.txt && [ "$(grep -c "^@article{smith2020," $S/d.bib)" -eq 1 ] && grep -q "Old wrong" $S/d.bib && grep -q "^@article{other," $S/d.bib'
cp "$S/d0.bib" "$S/d.bib"; run SMITH2020=10.1000/new --out "$S/d.bib"
ok "out: key match is case-insensitive like BibTeX" 'grep -q "refused SMITH2020" $S/out.txt && ! grep -q "New title" $S/d.bib'
cp "$S/d0.bib" "$S/d.bib"; run smith2020=10.1000/new --out "$S/d.bib" --replace; rc=$?
ok "out --replace: old entry replaced once, other entries kept, exit 0" '[ $rc -eq 0 ] && [ "$(grep -c "@article{smith2020," $S/d.bib)" -eq 1 ] && grep -q "New title" $S/d.bib && ! grep -q "Old wrong" $S/d.bib && grep -q "^@article{keep1," $S/d.bib'
cp "$S/d0.bib" "$S/d.bib"; run smith2020=10.1000/timeout --out "$S/d.bib" --replace
ok "out --replace: failed fetch leaves the old entry" 'cmp -s $S/d.bib $S/d0.bib'
echo "== $pass passed, $fail failed"
[ $fail -eq 0 ]
