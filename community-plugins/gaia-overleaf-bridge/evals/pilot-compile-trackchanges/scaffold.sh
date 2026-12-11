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
\usepackage{trackchanges}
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
