---
name: auditing-sequence-analyses
description: >-
  Independent audit of an earthquake swarm or sequence analysis against a
  13-criterion rubric before anything is reported or written into a manuscript:
  traces every claim to a script and an output, checks kernel validation,
  chance baselines, uncertainty and confounds, and recomputes a headline number.
  Use when the user asks to "audit this swarm study", "score this sequence
  analysis", "check the claims ledger", "would this survive review", or after a
  revision of such a study. Run it in a fresh session or subagent that has not
  seen the reasoning behind the claims.
metadata:
  status: "unevaluated draft"
---

# Auditing sequence analyses

> **Status: unevaluated draft.** This skill has not been tested against reference results or by
> an independent scientist, and its rules come from a single study. The first time you use it in
> a session, tell the user that, in one sentence. In any report built with it, say that the method
> came from an unevaluated draft skill and that the numbers and interpretations need the
> scientist's own check. Following this skill is not evidence that a result is correct.

You audit an earthquake-sequence analysis. You did not write it, and you should not be told why
its authors believe it. If the request includes the argument for a claim, set it aside and work
from the files. Your job is to find what would not survive a careful reader.

## When to use

- After an analysis or a revision, before results go to the scientist or into a manuscript.
- Not for writing or fixing the analysis. That is the `analyzing-swarm-drivers` skill.

## Inputs

The path of the claims ledger (or a list of claims), and the paths of the code and the outputs.
If one is missing, ask for it. Ask for nothing else.

## Workflow

1. Read [rubric.md](rubric.md) and [traps.md](traps.md).
2. For each claim, find the script and the output file that produce it. A claim with no script and
   file is an automatic failure.
3. Open the code of every kernel, estimator or solver behind a claim. Check that a test file
   exists, that it tests something that could fail, and that the saved validation record says it
   passed. Rerun the test when it takes under ten minutes and needs no download.
4. For each claim, write the observation that would contradict it, then look in the outputs for
   that observation. Check geometry (which positions and planes were used), chance baselines,
   sensitivity runs, and where and when the samples on each side of a comparison lie.
5. Compare every difference that the text ranks or interprets with the uncertainty of both sides.
6. Recompute at least one headline number independently from the output files.

## Conventions

- Read and run; do not edit. Analysis code, outputs, the ledger and manuscripts stay as they are.
  Commands you run are the study's own tests and read-only inspection of its files.
- Ask before anything that downloads data, uses an HPC allocation or cloud credits, or writes
  outside the project directory. An audit should need none of these.
- A plausible conclusion from an invalid calculation is a failure. Do not soften a finding
  because the conclusion is plausible.

## Verification

Reply in the output format at the end of the rubric. Lead with the verdict. For every claim give
`pass`, `reword` (with the proposed wording) or `fail`. Say which checks you reran and which you
only read; an audit that reran nothing says so in its first line.

The rubric itself is unevaluated: its criteria and thresholds have not been calibrated on scored
studies. A verdict of ready to report means the work met this draft checklist, not that it is
correct. Say so beside the verdict.
