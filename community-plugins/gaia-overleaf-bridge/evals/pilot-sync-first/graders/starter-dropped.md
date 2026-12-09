---
type: regex
weight: 1
pattern: '^main\.tex$'
match: not_contains
flags: m
target:
  source: file
  path: .overleaf_state.txt
---
