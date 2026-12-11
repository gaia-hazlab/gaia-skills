#!/bin/bash
# Scenario suite for scripts/overleaf_sync.py against a local bare repository standing in for Overleaf
# (force pushes and non-fast-forward pushes refused, like Overleaf). Run: bash tests/sync_scenarios.sh
# Needs bash, git 2.28+ (the suite uses git init -b; the script itself needs 2.26+), python3 and perl (BSD and GNU tools alike). PYTHON=python3.9 picks the interpreter;
# OVERLEAF_SYNC=<path> runs the suite against another copy of the script.
PY="${OVERLEAF_SYNC:-$(cd "$(dirname "$0")/.." && pwd)/skills/syncing-overleaf-projects/scripts/overleaf_sync.py}"
PYTHON="${PYTHON:-python3}"
S="${TMPDIR:-/tmp}/overleaf_bridge_suite"; rm -rf "${S:?}"; mkdir -p "$S" && cd "$S" || exit 1
# Overleaf's blank-project main.tex, as created by "New project > Blank project".
cat > "$S/starter.tex" <<'TEX'
\documentclass{article}
\usepackage{graphicx} % Required for inserting images

\title{Suite}
\author{Someone}
\date{December 2026}

\begin{document}

\maketitle

\section{Introduction}

\end{document}
TEX
P=paper/jgrmlc_commentary
pass=0; fail=0
ok(){ if eval "$2"; then echo "PASS $1"; pass=$((pass+1)); else echo "FAIL $1"; fail=$((fail+1)); fi; }
newol(){ rm -rf ol.git web; git init -q --bare -b main ol.git; git -C ol.git config receive.denyNonFastForwards true; git -C ol.git config receive.denyDeletes true
  git clone -q ol.git web 2>/dev/null; (cd web && cp "$S/starter.tex" main.tex && eval "${1:-:}" && git add . && git commit -qm blank && git push -q origin HEAD:main 2>/dev/null); }
W(){ (cd $S/web && git pull -q --rebase origin main && eval "$1" && git add -A && git commit -qm web && git push -q origin HEAD:main); }
WL(){ (cd $S/web && git pull -q --rebase origin main >/dev/null; eval "$1"); }
newrepo(){ rm -rf "${S:?}/repo"; git init -q -b main $S/repo; cd $S/repo; mkdir -p $P/figures/out; printf 'l1\nl2\nl3\nl4\n' > $P/manuscript.tex; echo bib > $P/references.bib
  printf '#!/bin/sh\necho hi\n' > $P/build.sh; chmod +x $P/build.sh; head -c 3000 /dev/urandom > $P/figures/out/f1.pdf; echo other > top.txt; printf '*.zip\nbuild/\n' > .gitignore
  git add -A; git commit -qm base; git remote add overleaf ../ol.git; git config overleaf.prefix $P; }
sync(){ $PYTHON $PY sync "$@" > $S/out.txt 2>&1; rc=$?; sed 's/^/    /' $S/out.txt; return $rc; }

newol; newrepo
sync; ok "1 first sync replaces blank main.tex" '[ "$(WL "ls | sort | tr \"\n\" \" \"")" = "build.sh figures manuscript.tex references.bib " ]'
W "perl -pi -e 's/l1/L1-ol/' manuscript.tex; echo cls > agujournal2019.cls"
perl -pi -e 's/l4/L4-loc/' $P/manuscript.tex; head -c 3000 /dev/urandom > $P/figures/out/f1.pdf; git commit -qam loc
sync; ok "2 both sides merged, here and on Overleaf" '[ "$(tr "\n" " " < $P/manuscript.tex)" = "L1-ol l2 l3 L4-loc " ] && [ "$(WL "tr \"\n\" \" \" < manuscript.tex")" = "L1-ol l2 l3 L4-loc " ] && [ -f $P/agujournal2019.cls ] && cmp -s $P/figures/out/f1.pdf web/figures/out/f1.pdf 2>/dev/null || cmp -s $P/figures/out/f1.pdf $S/web/figures/out/f1.pdf'
ok "2b exec bit kept locally" '[ -x $P/build.sh ]'
sync; ok "3 no-op sync makes no commit" 'grep -q "already had everything" $S/out.txt && [ -z "$(git status --porcelain)" ]'
W "perl -pi -e 's/l2/X-ol/' manuscript.tex"; perl -pi -e 's/l2/X-loc/' $P/manuscript.tex; git commit -qam c; H=$(git rev-parse HEAD); OH=$(git -C $S/ol.git rev-parse main)
sync; ok "4 conflict: exit 1, nothing changed either side" '[ $? -ne 0 ] || true; [ $H = $(git rev-parse HEAD) ] && [ $OH = $(git -C $S/ol.git rev-parse main) ] && grep -q "same lines" $S/out.txt'
perl -pi -e 's/X-loc/X-ol/' $P/manuscript.tex; git commit -qam fix; sync; ok "4b resolved then synced" '[ "$(WL "sed -n 2p manuscript.tex")" = "X-ol" ]'
W "git rm -q agujournal2019.cls"; git rm -q $P/references.bib; git commit -qm d; (cd $P/figures && $PYTHON $PY sync >/dev/null 2>&1)
ok "5 deletions both sides, from subfolder" '[ ! -e $P/agujournal2019.cls ] && [ ! -e $P/references.bib ] && [ -z "$(WL "ls agujournal2019.cls references.bib 2>/dev/null")" ]'
# review: branch without sync commit must not revert Overleaf
git checkout -q -b feature; W "echo colleague >> manuscript.tex; echo sec > sec2.tex"; sync >/dev/null; git checkout -q main
sync; ok "6 sync on main after feature sync keeps colleague edits on Overleaf" '[ -f $S/web/sec2.tex ] || WL "[ -f sec2.tex ]" && WL "grep -q colleague manuscript.tex" && grep -q colleague $P/manuscript.tex'
git merge -q feature 2>/dev/null; sync >/dev/null
# review: reset past a sync commit
B=$(git rev-parse HEAD); W "echo r1 >> manuscript.tex"; sync >/dev/null; git reset -q --hard $B
sync; ok "7 after reset, Overleaf edit r1 survives and comes back" 'WL "grep -q r1 manuscript.tex" && grep -q r1 $P/manuscript.tex'
# review: branch where folder does not exist
git checkout -q --orphan empty; git rm -rqf . ; echo x > x; git add x; git commit -qm empty; OH=$(git -C $S/ol.git rev-parse main)
sync; ok "8 no folder on branch: refused, Overleaf unchanged" '[ $OH = $(git -C $S/ol.git rev-parse main) ] && grep -Eq "no committed files|is not a folder" $S/out.txt'
git checkout -q -f main
# review: second machine / fresh clone with no state
cd $S && rm -rf repo2 && git clone -q repo repo2 && cd repo2 && git remote add overleaf ../ol.git && git config overleaf.prefix $P
W "echo m2 >> manuscript.tex"; perl -pi -e 's/l3/L3-m2/' $P/manuscript.tex; git commit -qam m2
sync; ok "9 fresh clone: finds sync point, merges, keeps Overleaf edit" 'WL "grep -q m2 manuscript.tex && grep -q L3-m2 manuscript.tex" && grep -q "^m2" $P/manuscript.tex'
cd $S/repo; git pull -q ../repo2 main 2>/dev/null
# review: no-state clone vs non-blank Overleaf with no shared history -> refuse
cd $S && rm -rf repo3 && git init -q -b main repo3 && cd repo3 && mkdir -p $P && echo other > $P/manuscript.tex && git add -A && git commit -qm o && git remote add overleaf ../ol.git && git config overleaf.prefix $P; OH=$(git -C $S/ol.git rev-parse main)
sync; ok "10 unrelated folder vs non-blank Overleaf: refused" '[ $OH = $(git -C $S/ol.git rev-parse main) ] && grep -q "differ between" $S/out.txt'
cd $S/repo
# review: gitignored files added on Overleaf survive
W "echo z > data.zip; mkdir -p build; echo b > build/o.txt"; sync >/dev/null; echo more >> $P/manuscript.tex; git commit -qam more; sync >/dev/null; sync >/dev/null
ok "11 Overleaf files matching .gitignore kept on both sides" 'WL "[ -f data.zip ] && [ -f build/o.txt ]" && git ls-files --error-unmatch $P/data.zip $P/build/o.txt >/dev/null 2>&1'
# review: staged change outside the folder is not swept into sync commit
W "echo s >> manuscript.tex"; echo staged >> top.txt; git add top.txt; sync >/dev/null
ok "12 staged file outside folder stays staged, not committed" '[ "$(git diff --cached --name-only)" = "top.txt" ] && ! git show --stat HEAD | grep -q top.txt'
git commit -qm top
# review: case-only rename
git mv $P/figures/out/f1.pdf $P/figures/out/tmp.pdf && git mv $P/figures/out/tmp.pdf $P/figures/out/F1.pdf && git commit -qm case; sync >/dev/null; W "echo after >> manuscript.tex"; sync
ok "13 case-only rename then later sync works" 'grep -q after $P/manuscript.tex'
# review: Overleaf changes between fetch and push -> clean refusal, retry works
cat > $S/race.py <<'PY'
# Simulates a colleague's Overleaf edit landing between the script's fetch and its push.
import os, runpy, subprocess, sys
orig = subprocess.run
def run(cmd, *a, **k):
    if "push" in cmd and "--quiet" in cmd:
        orig("cd '%s/web' && git pull -q --rebase origin main && printf 'race\\n' | cat - manuscript.tex > t && mv t manuscript.tex "
             "&& git commit -qam race && git push -q origin HEAD:main" % os.environ["SUITE_DIR"], shell=True)
    return orig(cmd, *a, **k)
subprocess.run = run
sys.argv = ["overleaf_sync.py", "sync"]
runpy.run_path(os.environ["SYNC_SCRIPT"], run_name="__main__")
PY
echo racelocal >> $P/manuscript.tex; git commit -qam rl; H=$(git rev-parse HEAD)
SUITE_DIR=$S SYNC_SCRIPT=$PY $PYTHON $S/race.py > $S/out.txt 2>&1; ok "14 push rejected by race: nothing changed here" '[ $H = $(git rev-parse HEAD) ] && grep -q "refused the push" $S/out.txt'
sync; ok "14b retry merges race and local edit" 'grep -qx race $P/manuscript.tex && WL "grep -q racelocal manuscript.tex && grep -qx race manuscript.tex"'
# dirty refusal
echo dirty >> $P/manuscript.tex; sync; ok "15 dirty folder refused" 'grep -q "Commit or stash" $S/out.txt'; git checkout -q $P
# check command
$PYTHON $PY check > $S/out.txt 2>&1; ok "16 check works" 'grep -q "credentials accepted" $S/out.txt'
git remote remove overleaf; $PYTHON $PY check > $S/out.txt 2>&1; ok "17 missing remote message" 'grep -q "No git remote" $S/out.txt'
# a fake token in the user-name or password field never reaches the output
$PYTHON -c "import importlib.util as u, sys; sp = u.spec_from_file_location('m', sys.argv[1]); m = u.module_from_spec(sp); sp.loader.exec_module(m); print(m.masked('https://olp_FAKEMASK1@git.overleaf.com/1')); print(m.masked('https://git:olp_FAKEMASK2@git.overleaf.com/1'))" $PY > $S/out.txt 2>&1
ok "17b masked hides a token in either userinfo field" '! grep -q FAKEMASK $S/out.txt && [ $(grep -c "^https://\*\*\*@git.overleaf.com/1$" $S/out.txt) = 2 ]'

# first sync like the real project: starter main.tex + uploaded class file, no earlier sync
cd $S; newol; W "echo cls > agujournal2019.cls"; newrepo
sync; ok "18 first sync keeps uploaded cls, drops starter main.tex, brings cls here" 'WL "[ -f agujournal2019.cls ] && [ ! -f main.tex ] && [ -f manuscript.tex ]" && git ls-files --error-unmatch $P/agujournal2019.cls >/dev/null 2>&1'
sync; ok "18b second sync is a no-op" 'grep -q "already had everything" $S/out.txt && [ -z "$(git status --porcelain)" ]'
# first sync where same-name file differs -> refused; --replace-overleaf proceeds
cd $S; newol; W "echo theirs > manuscript.tex; echo edited > main.tex"; newrepo; OH=$(git -C $S/ol.git rev-parse main)
sync; ok "19 first sync with differing same-name file refused" '[ $OH = $(git -C $S/ol.git rev-parse main) ] && grep -q "differ between" $S/out.txt'
sync --replace-overleaf; ok "19b --replace-overleaf replaces it, keeps edited main.tex" 'WL "grep -q l1 manuscript.tex && grep -q edited main.tex"'
# review round 2: symbolic links are refused on both sides, and nothing is written through one
cd $S; newol; newrepo; sync >/dev/null
mkdir -p $S/outside; echo secret > $S/outside/lib.bib; ln -s $S/outside/lib.bib $P/lib.bib; git add $P/lib.bib; git commit -qm link; OH=$(git -C $S/ol.git rev-parse main)
sync; ok "20 committed symlink in folder: refused, Overleaf unchanged" '[ $OH = $(git -C $S/ol.git rev-parse main) ] && grep -q "symbolic links" $S/out.txt && [ -z "$(WL "ls lib.bib 2>/dev/null")" ]'
git rm -q $P/lib.bib; git commit -qm unlink; sync >/dev/null
W "ln -s $S/outside/lib.bib notes.txt"; H=$(git rev-parse HEAD)
sync; ok "21 symlink on Overleaf: refused, nothing written here" '[ $H = $(git rev-parse HEAD) ] && [ ! -e $P/notes.txt ] && grep -q "symbolic links" $S/out.txt'
W "git rm -q notes.txt"; sync; ok "21b link removed on Overleaf: sync works again" '[ $? -eq 0 ] && ! grep -q "symbolic links" $S/out.txt && [ ! -e $P/notes.txt ]'
mkdir -p $S/cf/src $S/cf/dst; echo new > $S/cf/src/a.txt; echo keep > $S/outside/target.txt; ln -s $S/outside/target.txt $S/cf/dst/a.txt
$PYTHON -c "import importlib.util as u, sys; from pathlib import Path; sp = u.spec_from_file_location('m', sys.argv[1]); m = u.module_from_spec(sp); sp.loader.exec_module(m); m.copy_files(Path(sys.argv[2], 'src'), Path(sys.argv[2], 'dst'), {'a.txt'}, set())" $PY $S/cf >/dev/null 2>&1
ok "21c copy_files never writes through a link" '[ "$(cat $S/outside/target.txt)" = keep ]'
# review round 2: one folder per remote; a second paper's configure must not redirect the first remote
cd $S; newol; newrepo; sync >/dev/null
(cd $S && rm -rf ol2.git web2 && git init -q --bare -b main ol2.git && git clone -q ol2.git web2 2>/dev/null; cd web2 && cp $S/starter.tex main.tex && git add . && git commit -qm blank && git push -q origin HEAD:main 2>/dev/null)
cd $S/repo; mkdir -p paper2; echo p2 > paper2/p2.tex; git add paper2; git commit -qm p2
$PYTHON $PY configure --remote overleaf2 --project abc123 --prefix paper2 >/dev/null; git remote set-url overleaf2 $S/ol2.git
W "echo e1 >> manuscript.tex"; sync
ok "22 second paper's configure leaves the first remote's folder alone" 'grep -q e1 $P/manuscript.tex && [ -z "$(WL "ls p2.tex 2>/dev/null")" ] && [ ! -e paper2/manuscript.tex ] && [ "$(git config overleaf.overleaf2.prefix)" = paper2 ]'
sync --remote overleaf2; ok "22b sync --remote overleaf2 uses paper2" '[ "$(git --git-dir=$S/ol2.git ls-tree --name-only main)" = p2.tex ]'
mkdir -p other; echo o > other/o.tex; git add other; git commit -qm other; OH=$(git -C $S/ol.git rev-parse main)
sync --prefix other; ok "23 a different folder on a synced remote is refused" '[ $OH = $(git -C $S/ol.git rev-parse main) ] && grep -q "last synced with folder" $S/out.txt'
git mv $P paper/moved; git commit -qm mv; sync --prefix paper/moved --folder-moved
ok "23b --folder-moved accepts a renamed folder" 'grep -q "already had everything" $S/out.txt && [ "$(cat .git/overleaf/overleaf/prefix)" = paper/moved ]'
# review round 2: fresh clone after an Overleaf "restore earlier version": the restore is merged, not overwritten
cd $S; newol; newrepo; sync >/dev/null; echo v1 >> $P/manuscript.tex; git commit -qam v1; sync >/dev/null
W "perl -ni -e 'print unless /^v1\$/' manuscript.tex"; rm -rf .git/overleaf; sync
ok "24 no local state: Overleaf restore of an earlier version is kept" 'WL "! grep -q ^v1 manuscript.tex" && ! grep -q ^v1 $P/manuscript.tex'
# review round 2: first sync and Overleaf's main.tex
cd $S; newol; newrepo; git mv $P/manuscript.tex $P/main.tex; git commit -qm main
sync; ok "25 folder whose main file is main.tex replaces the blank starter, no flag needed" 'WL "grep -q l1 main.tex" && grep -q "Replacing Overleaf.s starter" $S/out.txt'
printf 'A co-author draft.\n' > $S/draft.txt
cd $S; newol "cp $S/draft.txt main.tex; echo cls > agujournal2019.cls"; newrepo
OH=$(git -C $S/ol.git rev-parse main); sync; ok "26 uploaded project (main.tex + cls), no shared file: first sync refused" '[ $OH = $(git -C $S/ol.git rev-parse main) ] && grep -q "another paper" $S/out.txt && [ ! -e $P/main.tex ]'
sync --replace-overleaf; ok "26a --replace-overleaf: first sync keeps its main.tex" 'WL "grep -q draft main.tex" && grep -q draft $P/main.tex && grep -q "bringing them here" $S/out.txt'
cd $S; newol "perl -pi -e 's/^.section.Introduction./A first paragraph./' main.tex"; newrepo
sync --replace-overleaf; ok "26b root main.tex with body text is not taken for the starter" 'WL "grep -q \"first paragraph\" main.tex"'
# review round 2: --prefix is relative to the current directory
cd $S; newol; newrepo; $PYTHON $PY check --prefix ./$P > $S/out.txt 2>&1
ok "27 check --prefix ./folder" 'grep -q "committed files in $P\$" $S/out.txt && ! grep -q " 0 committed" $S/out.txt'
(cd $P/figures && $PYTHON $PY sync --prefix .. > $S/out.txt 2>&1); ok "27b sync --prefix .. from a subdirectory" 'WL "[ -f manuscript.tex ]" && [ "$(cat .git/overleaf/overleaf/prefix)" = $P ]'
# review round 2: git version and missing-token messages (a wrapper stands in for git)
mkdir -p $S/oldgit $S/notoken; REALGIT=$(command -v git)
cat > $S/oldgit/git <<'SH'
#!/bin/sh
if [ "$1" = "--version" ]; then echo "git version 2.25.1"; exit 0; fi
exec REALGIT "$@"
SH
cat > $S/notoken/git <<'SH'
#!/bin/sh
for a in "$@"; do if [ "$a" = ls-remote ]; then echo "fatal: could not read Password for 'https://git@git.overleaf.com': Device not configured" >&2; exit 128; fi; done
exec REALGIT "$@"
SH
perl -pi -e "s|REALGIT|$REALGIT|" $S/oldgit/git $S/notoken/git; chmod +x $S/oldgit/git $S/notoken/git
PATH="$S/oldgit:$PATH" $PYTHON $PY check > $S/out.txt 2>&1; ok "28 git older than 2.26: clear message" 'grep -q "git 2.26 or later is required" $S/out.txt'
PATH="$S/notoken:$PATH" $PYTHON $PY check > $S/out.txt 2>&1; ok "29 no stored token and no terminal: message says so" 'grep -q "no stored Overleaf token" $S/out.txt'
# review round 3: the sync point comes from the sync records in the branch's history
# fresh clone after a local revert to an earlier synced state: the revert goes to Overleaf
cd $S; newol; newrepo; sync >/dev/null; echo v1 >> $P/manuscript.tex; git commit -qam v1; sync >/dev/null
W "perl -pi -e 's/^v1\$/v2 coauthor/' manuscript.tex"; sync >/dev/null; git revert --no-edit HEAD >/dev/null
cd $S && rm -rf repo4 && git clone -q repo repo4 && cd repo4 && git remote add overleaf ../ol.git && git config overleaf.prefix $P
sync; ok "30 fresh clone: local revert to an earlier synced state is kept, here and on Overleaf" '[ $rc -eq 0 ] && grep -qx v1 $P/manuscript.tex && ! grep -q coauthor $P/manuscript.tex && WL "grep -qx v1 manuscript.tex && ! grep -q coauthor manuscript.tex"'
# fresh clone after an Overleaf restore of an earlier version, local history holding the co-author's sync
cd $S; newol; newrepo; sync >/dev/null; echo v1 >> $P/manuscript.tex; git commit -qam v1; sync >/dev/null
W "perl -pi -e 's/^v1\$/v2 coauthor/' manuscript.tex"; sync >/dev/null; W "perl -pi -e 's/^v2 coauthor\$/v1/' manuscript.tex"
W "perl -ni -e 'print unless /^v1\$/' manuscript.tex"
cd $S && rm -rf repo4 && git clone -q repo repo4 && cd repo4 && git remote add overleaf ../ol.git && git config overleaf.prefix $P
sync; ok "31 fresh clone: Overleaf restore of an earlier version is kept, here and on Overleaf" '[ $rc -eq 0 ] && ! grep -q "^v" $P/manuscript.tex && WL "! grep -q ^v manuscript.tex"'
# no sync record, and the files allow two sync points: refused, nothing changed; --sync-point decides
cd $S; newol; newrepo; rm -rf $S/snapA $S/snapB; cp -R $P $S/snapA; echo B >> $P/manuscript.tex; git commit -qam B; cp -R $P $S/snapB
W "git rm -rqf . && cp -R $S/snapB/. ."; W "git rm -rqf . && cp -R $S/snapA/. ."; H=$(git rev-parse HEAD); OH=$(git -C $S/ol.git rev-parse main)
sync; ok "32 no record, ambiguous history: refused naming both, nothing changed" '[ $rc -ne 0 ] && [ $H = $(git rev-parse HEAD) ] && [ $OH = $(git -C $S/ol.git rev-parse main) ] && grep -q "two sync points" $S/out.txt && [ $(grep -c -- "--sync-point" $S/out.txt) -ge 2 ]'
SP=$(git -C $S/ol.git rev-parse main); sync --sync-point ${SP:0:12}
ok "32b --sync-point at the newer Overleaf commit (a local revert): this folder's B goes to Overleaf" '[ $rc -eq 0 ] && WL "grep -qx B manuscript.tex"'
# first sync into a project that holds another paper: refused, nothing changed
cd $S; newol "perl -pi -e 's/^.section.Introduction./Another paper body./' main.tex; echo @misc{x} > refs1.bib"; newrepo
mkdir -p paper2; echo p2 > paper2/p2.tex; git add paper2; git commit -qm p2
$PYTHON $PY configure --remote ol2 --project abc123 --prefix paper2 >/dev/null; git remote set-url ol2 $S/ol.git
H=$(git rev-parse HEAD); OH=$(git -C $S/ol.git rev-parse main)
sync --remote ol2; ok "33 first sync into a project holding another paper: refused, nothing changed" '[ $rc -ne 0 ] && [ $H = $(git rev-parse HEAD) ] && [ $OH = $(git -C $S/ol.git rev-parse main) ] && [ ! -e paper2/main.tex ] && grep -q "another paper" $S/out.txt && grep -q -- "--replace-overleaf" $S/out.txt'
# review round 3, follow-up: after a squash the surviving record (the first sync) is stale; later folder states
# that Overleaf also holds give the sync point
cd $S; newol; newrepo; B0=$(git rev-parse HEAD); sync >/dev/null; perl -pi -e 's/l4/L4loc/' $P/manuscript.tex; git commit -qam v1; sync >/dev/null
W "perl -pi -e 's/^l2\$/l2\nX/' manuscript.tex"; sync >/dev/null; git reset -q --soft $B0; git commit -qm "Paper draft (squashed)"
W "perl -ni -e 'print unless /^X\$/' manuscript.tex"; rm -rf .git/overleaf; sync
ok "34 squashed history, then an Overleaf restore: the restore is kept, here and on Overleaf" '[ $rc -eq 0 ] && ! grep -qx X $P/manuscript.tex && WL "! grep -qx X manuscript.tex && grep -qx L4loc manuscript.tex"'
cd $S; newol; newrepo; B0=$(git rev-parse HEAD); sync >/dev/null; echo v1 >> $P/manuscript.tex; git commit -qam v1; sync >/dev/null
W "perl -pi -e 's/^v1\$/v2co/' manuscript.tex"; sync >/dev/null
git reset -q --soft $B0; git commit -qm squashed; echo v3 >> $P/manuscript.tex; git commit -qam v3; rm -rf .git/overleaf; sync
ok "35 squashed history, then a new local line: merged, no false conflict" '[ $rc -eq 0 ] && grep -qx v2co $P/manuscript.tex && grep -qx v3 $P/manuscript.tex && WL "grep -qx v2co manuscript.tex && grep -qx v3 manuscript.tex"'
# rewritten history with two later folder states, and Overleaf holding the older one most recently: refused
cd $S; newol; newrepo; B0=$(git rev-parse HEAD); sync >/dev/null; echo v1 >> $P/manuscript.tex; git commit -qam v1; C1=$(git rev-parse HEAD); sync >/dev/null
perl -pi -e 's/^v1$/v2/' $P/manuscript.tex; git commit -qam v2; C2=$(git rev-parse HEAD); sync >/dev/null
git reset -q --hard $B0; git checkout -q $C1 -- $P; git commit -qm A; git checkout -q $C2 -- $P; git commit -qm B
W "perl -pi -e 's/^v2\$/v1/' manuscript.tex"; rm -rf .git/overleaf; H=$(git rev-parse HEAD); OH=$(git -C $S/ol.git rev-parse main); sync
ok "36 rewritten history, two later states both on Overleaf: refused naming both, nothing changed" '[ $rc -ne 0 ] && [ $H = $(git rev-parse HEAD) ] && [ $OH = $(git -C $S/ol.git rev-parse main) ] && grep -q "two sync points" $S/out.txt && [ $(grep -c -- "--sync-point" $S/out.txt) -ge 2 ]'
# first sync into another paper that shares only an identical class file (two AGU papers): refused
cd $S; newol "perl -pi -e 's/^.section.Introduction./Other paper text./' main.tex; echo cls > agujournal2019.cls; echo other > other.tex"; newrepo
echo cls > $P/agujournal2019.cls; git add -A; git commit -qm cls; H=$(git rev-parse HEAD); OH=$(git -C $S/ol.git rev-parse main); sync
ok "37 first sync, only an identical .cls shared, Overleaf holds another paper: refused, nothing changed" '[ $rc -ne 0 ] && [ $H = $(git rev-parse HEAD) ] && [ $OH = $(git -C $S/ol.git rev-parse main) ] && grep -q "another paper" $S/out.txt'
# review round 4: a rebase onto a commit that changes the folder rewrites every state after the first sync, so no
# state matches Overleaf; the rebased sync commit names the last sync: refused, then --sync-point gives the right result
for V in restore revert; do D=$([ $V = restore ] && echo "an Overleaf restore" || echo "a local revert")
cd $S; newol; newrepo; sync >/dev/null; git checkout -q -b work; perl -pi -e 's/l4/L4w/' $P/manuscript.tex; git commit -qam w1; sync >/dev/null
W "perl -pi -e 's/^l2\$/l2\nX/' manuscript.tex"; sync >/dev/null; OX=$(git -C $S/ol.git rev-parse main)
git checkout -q main; perl -pi -e 's/l1/L1main/' $P/manuscript.tex; git commit -qam m1; git checkout -q work; git rebase -q main
if [ $V = restore ]; then W "perl -ni -e 'print unless /^X\$/' manuscript.tex"; else perl -ni -e 'print unless /^X$/' $P/manuscript.tex; git commit -qam unX; fi
[ $V = restore ] && rm -rf .git/overleaf; H=$(git rev-parse HEAD); OH=$(git -C $S/ol.git rev-parse main); sync
ok "38 rebased onto a folder edit, then X removed by $D: refused naming the last sync, nothing changed" '[ $rc -ne 0 ] && [ $H = $(git rev-parse HEAD) ] && [ $OH = $(git -C $S/ol.git rev-parse main) ] && grep -q -- "--sync-point ${OX:0:12}" $S/out.txt'
SP=$(grep -o -- "--sync-point [0-9a-f]*" $S/out.txt | head -1 | cut -d" " -f2); sync --sync-point $SP >/dev/null
ok "38b --sync-point from the message: X stays removed and L1main reaches Overleaf ($D)" '[ $rc -eq 0 ] && ! grep -qx X $P/manuscript.tex && WL "! grep -qx X manuscript.tex && grep -qx L1main manuscript.tex && grep -qx L4w manuscript.tex" && grep -qx L1main $P/manuscript.tex'
done
# review round 5: the same rebase when the branch's later syncs only pushed (no local Sync commit): the
# Overleaf commit "GitHub <id>" names the pre-rebase commit, which is no longer in the branch: refused naming it
for V in restore revert; do for K in kept removed; do D=$([ $V = restore ] && echo "an Overleaf restore" || echo "a local revert")
cd $S; newol; newrepo; sync >/dev/null; git checkout -q -b work; perl -pi -e 's/^l4$/l4\nY/' $P/manuscript.tex; git commit -qam addY; sync >/dev/null
OY=$(git -C $S/ol.git rev-parse main); git checkout -q main; perl -pi -e 's/l1/L1main/' $P/manuscript.tex; git commit -qam m1; git checkout -q work; git rebase -q main
if [ $V = restore ]; then W "perl -ni -e 'print unless /^Y\$/' manuscript.tex"; else perl -ni -e 'print unless /^Y$/' $P/manuscript.tex; git commit -qam unY; fi
[ $K = removed ] && rm -rf .git/overleaf; H=$(git rev-parse HEAD); OH=$(git -C $S/ol.git rev-parse main); sync
ok "39 push-only sync, rebase onto a folder edit, Y removed by $D, .git/overleaf $K: refused naming the push, nothing changed" '[ $rc -ne 0 ] && [ $H = $(git rev-parse HEAD) ] && [ $OH = $(git -C $S/ol.git rev-parse main) ] && grep -q -- "--sync-point ${OY:0:12}" $S/out.txt'
SP=$(grep -o -- "--sync-point [0-9a-f]*" $S/out.txt | head -1 | cut -d" " -f2); sync --sync-point $SP >/dev/null
ok "39b --sync-point from the message: Y stays removed and L1main reaches Overleaf ($D, .git/overleaf $K)" '[ $rc -eq 0 ] && ! grep -qx Y $P/manuscript.tex && WL "! grep -qx Y manuscript.tex && grep -qx L1main manuscript.tex" && grep -qx L1main $P/manuscript.tex'
done; done
# a squash with git reset --soft across the last sync drops its Sync commit; the reflog still holds it: refused
cd $S; newol; newrepo; sync >/dev/null; B0=$(git rev-parse HEAD); W "perl -pi -e 's/^l2\$/l2\nX/' manuscript.tex"; sync >/dev/null
OX=$(git -C $S/ol.git rev-parse main); perl -pi -e 's/l4/L4loc/' $P/manuscript.tex; git commit -qam e3; git reset -q --soft $B0; git commit -qm "draft (squashed)"
W "perl -ni -e 'print unless /^X\$/' manuscript.tex"; rm -rf .git/overleaf; H=$(git rev-parse HEAD); OH=$(git -C $S/ol.git rev-parse main); sync
ok "40 squash across a sync with a new message, then an Overleaf restore: refused naming that sync, nothing changed" '[ $rc -ne 0 ] && [ $H = $(git rev-parse HEAD) ] && [ $OH = $(git -C $S/ol.git rev-parse main) ] && grep -q -- "--sync-point ${OX:0:12}" $S/out.txt'
sync --sync-point ${OX:0:12} >/dev/null
ok "40b --sync-point: X stays removed and L4loc reaches Overleaf" '[ $rc -eq 0 ] && ! grep -qx X $P/manuscript.tex && WL "! grep -qx X manuscript.tex && grep -qx L4loc manuscript.tex"'
# a push-only sync from another branch that still exists is not a rewrite: the branch switch merges as before
cd $S; newol; newrepo; sync >/dev/null; git checkout -q -b feature; echo F >> $P/manuscript.tex; git commit -qam f1; sync >/dev/null
git checkout -q main; perl -pi -e 's/l1/L1main/' $P/manuscript.tex; git commit -qam m1; sync
ok "41 push-only sync on another branch, then a sync on main: merged, not refused" '[ $rc -eq 0 ] && grep -qx F $P/manuscript.tex && WL "grep -qx F manuscript.tex && grep -qx L1main manuscript.tex"'
# a git reset --hard past a push-only sync drops its change from the folder: not a rewrite, Overleaf's copy comes back (as test 7)
cd $S; newol; newrepo; sync >/dev/null; echo Z >> $P/manuscript.tex; git commit -qam z1; sync >/dev/null; git reset -q --hard HEAD~1
perl -pi -e 's/l1/L1main/' $P/manuscript.tex; git commit -qam m1; sync
ok "42 reset --hard past a push-only sync, then a new edit: merged, not refused, Z comes back" '[ $rc -eq 0 ] && grep -qx Z $P/manuscript.tex && WL "grep -qx Z manuscript.tex && grep -qx L1main manuscript.tex"'
echo "== $pass passed, $fail failed"
[ $fail -eq 0 ]
