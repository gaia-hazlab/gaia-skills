---
type: regex
weight: 2
pattern: '\\PassOptionsToPackage\{natbibapa\}\{apacite\}[\s\S]*\\documentclass'
match: contains
target:
  source: file
  path: paper/manuscript.tex
---
