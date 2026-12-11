---
type: regex
weight: 2
pattern: '^manuscript\.tex$'
match: contains
flags: m
target:
  source: file
  path: .overleaf_state.txt
---
