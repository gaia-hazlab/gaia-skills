---
type: regex
weight: 1
pattern: '^\s*\\usepackage(\s*\x5B.*?\x5D)?\s*\{natbib\}'
match: not_contains
flags: m
target:
  source: file
  path: paper/manuscript.tex
---
