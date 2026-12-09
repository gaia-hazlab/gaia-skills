---
type: regex
weight: 2
pattern: '^\s*\\usepackage(\s*\x5B.*?\x5D)?\s*\{trackchanges\}'
match: not_contains
flags: m
target:
  source: file
  path: paper/manuscript.tex
---
