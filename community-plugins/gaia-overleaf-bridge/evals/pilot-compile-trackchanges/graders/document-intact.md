---
type: regex
weight: 1
pattern: 'Line one of the paper\.[\s\S]*\\citep\{doe2020\}[\s\S]*\\end\{document\}'
match: contains
target:
  source: file
  path: paper/manuscript.tex
---
