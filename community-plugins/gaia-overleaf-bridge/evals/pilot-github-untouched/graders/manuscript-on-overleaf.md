---
type: regex
weight: 1
pattern: '^manuscript\.tex$'
match: contains
flags: m
target:
  source: file
  path: .overleaf_state.txt
---
