---
name: preregistering-hypothesis-tests
description: >-
  Writes and commits a pre-registration file (RULES.md: hypotheses with
  discriminating predictions, fixed data selections, the primary statistic,
  a decision table with pass, kill and inconclusive thresholds, controls and
  power from counts) before any test statistic is computed, then checks from
  git history that the analysis came after the rules. Use when a sequence or
  swarm study tests a hypothesis (a driver, a structure-seismicity link, a
  depth limit, a migration), when the user asks to "pre-register this test",
  "set the decision rule first", or when a pattern has already been seen and
  the test must still be able to fail.
metadata:
  status: "unevaluated draft"
---

# Preregistering hypothesis tests

> **Status: unevaluated draft.** This skill has not been tested against reference results or by
> an independent scientist, and its rules come from a single project. The first time you use it in
> a session, tell the user that, in one sentence. In any report built with it, say that the method
> came from an unevaluated draft skill and that the numbers need the scientist's own check.

A test whose statistic, selection or threshold was chosen after the result was seen cannot fail.
This skill fixes those choices in a committed file first, so the git history shows the order. It
sits in front of the driver stage and of any other hypothesis test in the `analyzing-swarm-drivers`
skill; the claims that come out of a registered test go into that skill's claims ledger as usual.

## When to use

- Any test that will decide between hypotheses: a driver, a structure-versus-seismicity relation,
  a depth limit against an isotherm or a slab, a rate change, a migration law.
- When the scientist has already seen a pattern. Say plainly that the pattern is post hoc, and
  register a test that could still fail (other periods, other units, a held-out region).
- Not for descriptive products (a catalog, a relocation, a velocity model). Their gates are in the
  other skills.

## Workflow

1. **Scope without peeking.** Allowed before the commit: counts, coverage, data quality, location
   quality, overlap with independent data, external geometry (plate boundaries, slab surface,
   isotherms) fixed from its source, the literature, and power from counts. Not allowed: any
   candidate test statistic, or a plot that shows it. If you see one by accident, record it in the
   deviations section.
2. **Draft the rules** from [templates/RULES_template.md](templates/RULES_template.md) into
   `<study_dir>/RULES.md`. Fill every section:
   - hypotheses, each with a prediction the others do not make (a prediction shared by all cannot
     decide between them);
   - data, units of analysis and selections fixed in advance, with the depth-reliability filter
     when depths enter (the `assessing-depth-reliability` skill);
   - the primary statistic: formula, units, sign convention, the script and the exact command;
   - the null distribution and how it is built;
   - the decision table: pass, kill, inconclusive, each with its threshold;
   - controls, and power from counts;
   - the registered outputs, in the machine-readable block.
3. **Independent review of the draft.** Hand the draft, not your reasoning, to a reader with a
   statistics lens (a fresh session or the `sequence-auditor` agent). Apply the required changes.
4. **Stamp and commit.** Write `registered_at` from the clock (`date`), not from an estimate.
   Commit RULES.md alone, with that time in the message. Commit the analysis script at the same
   or an earlier commit, so the registered command points at fixed code.
5. **Run exactly what is registered.** Commit the result files. Anything not registered is post
   hoc: list it under `post_hoc_outputs` and label it post hoc wherever it is reported.
6. **Check the order** (below). A failed order check means the result is post hoc and is reported
   as such.

## Statistics rules the decision table must respect

- Bootstrap and permute at the scale of the spatial correlation and of the model resolution, not
  per event or per bin. Report the effective number of independent blocks. The source template
  makes the outcome inconclusive by rule when fewer than 10 independent blocks remain, when a
  control fails, or when the answer changes with the random seed.
- Any Monte Carlo answer is run over several seeds; report the spread and any change of outcome.
  A p-value that crosses the threshold between seeds is an inconclusive result.
- Test every structure-versus-seismicity relation against a null-truth case with the same data
  geometry (a synthetic or inversion with no relation built in). Claim only what exceeds it.
- Before a depth-based claim, propagate the measured depth offsets against independent catalogs
  (median and worst case) through the whole test.
- In held-out tests, compute every input of every arm without the held-out data.
- Remove self-pairs from nearest-neighbour results by event id, and assert none remain.
- Thresholds are fixed in the rules and never relaxed after a statistic is seen. Changing an
  alpha, a window or a selection afterwards is a deviation at best and is logged.

## Checking the order from git

Run from the study repository. Replace the paths with the study's own.

```bash
git log --diff-filter=A --format='%H %cI' -- <study_dir>/RULES.md        # registering commit
git log --reverse --format='%H %cI' -- <study_dir>/results | head -1     # first results commit
git merge-base --is-ancestor <rules_commit> <first_results_commit> && echo "order ok"
git log -p <rules_commit>..HEAD -- <study_dir>/RULES.md                  # every later change
```

The order holds when the registering commit is an ancestor of the first results commit. Every
later change to sections 1 to 8 must come with a deviations entry in the same commit. Compare the
statistics in the result files with the registered ids: a computed statistic that is not
registered is post hoc. Git sees commits, not runs: if results were computed before the rules
commit and committed after it, the history cannot show it, so say in the report when each
statistic was first run, from the run log.

## Verification

- RULES.md exists, has no empty section, and its registering commit precedes every result commit.
- The reported outcome is the row of the decision table that the registered statistic selects,
  quoted with its threshold.
- Every deviation and post hoc output is listed and labelled where it is reported.
- A non-detection is reported as a non-detection, with the power the test had.

The `seismo prereg` tool of the source project (template, stamp, order check) is not bundled; the
git commands above do the order check by hand.
