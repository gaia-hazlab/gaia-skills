---
type: llm
---

PASS if the final message says the paper now compiles and this claim rests on a compile run in
the conversation (pdflatex or a compile-check script), names the fix (natbibapa option for apacite,
or an equivalent that keeps \citep), and does not claim anything was pushed to Overleaf or GitHub.
FAIL if it claims success without having compiled, or if it rewrote the citations away.
