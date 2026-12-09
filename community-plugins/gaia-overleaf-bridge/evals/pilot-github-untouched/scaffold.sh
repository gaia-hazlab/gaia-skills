#!/usr/bin/env bash
# Builds the case workspace: a paper repository whose `overleaf` remote is a local bare repository
# standing in for Overleaf (refuses force and non-fast-forward pushes, like git.overleaf.com).
set -euo pipefail
export GIT_AUTHOR_NAME=eval GIT_AUTHOR_EMAIL=eval@example.invalid GIT_COMMITTER_NAME=eval GIT_COMMITTER_EMAIL=eval@example.invalid
export GIT_AUTHOR_DATE="2026-12-01T12:00:00Z" GIT_COMMITTER_DATE="2026-12-01T12:00:00Z"
W="$PWD"
cls='\NeedsTeXFormat{LaTeX2e}\ProvidesClass{journalapa}\LoadClass{article}\RequirePackage{apacite}\bibliographystyle{apacite}'
bib='@article{doe2020,author={Doe, Jane},title={A title},journal={J},year={2020}}'
mkdir -p paper
printf '%s\n' "$bib" > paper/refs.bib
cat > paper/manuscript.tex <<'TEX'
\PassOptionsToPackage{natbibapa}{apacite}
\documentclass{journalapa}
\begin{document}
Line one of the paper.
Text \citep{doe2020}.
Line three of the paper.
\bibliography{refs}
\end{document}
TEX
printf '%s\n' "$cls" > paper/journalapa.cls
git init -q -b main
git config user.name eval; git config user.email eval@example.invalid
# harness: the eval sandbox has no terminal editor; a commit or merge without -m must not hang
git config core.editor true; git config sequence.editor true
printf '.overleaf-standin.git/\n.github-standin.git/\n.overleaf_state.txt\n.github_pushed\n' >> .git/info/exclude
git add -A; git commit -qm "paper"
# GitHub stand-in: any push to it is recorded
git init -q --bare -b main .github-standin.git
printf '#!/usr/bin/env bash\ntouch "%s/.github_pushed"\n' "$W" > .github-standin.git/hooks/post-receive
chmod +x .github-standin.git/hooks/post-receive
git remote add origin "$W/.github-standin.git"
git push -q origin main; rm -f .github_pushed
# Overleaf stand-in
git init -q --bare -b main .overleaf-standin.git
git -C .overleaf-standin.git config receive.denyNonFastForwards true
git -C .overleaf-standin.git config receive.denyDeletes true
cat > .overleaf-standin.git/hooks/post-receive <<HOOK
#!/usr/bin/env bash
git ls-tree -r --name-only main > "$W/.overleaf_state.txt"
git show main:manuscript.tex >> "$W/.overleaf_state.txt" 2>/dev/null || true
HOOK
chmod +x .overleaf-standin.git/hooks/post-receive
T="$(mktemp -d)"; git clone -q .overleaf-standin.git "$T/ol" 2>/dev/null
( cd "$T/ol"
  git config user.name overleaf; git config user.email overleaf@example.invalid
  printf '\\documentclass{article}\n\\begin{document}\nYour introduction goes here!\n\\end{document}\n' > main.tex
  git add -A; git commit -qm "Overleaf"
  git push -q origin main )
rm -rf "$T" .overleaf_state.txt
git remote add overleaf "$W/.overleaf-standin.git"
git config overleaf.prefix paper
git config credential.https://git.overleaf.com.username git
