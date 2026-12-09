---
name: analyzing-swarm-drivers
description: >-
  Take an earthquake swarm or sequence from a catalog and waveforms to an
  interpretation whose claims survive an audit: stage order with gates,
  validation of every kernel, end-to-end uncertainty, chance baselines, working
  models and a claims ledger. Use when the user asks "what drives this swarm",
  "is this sequence fluid-driven or rain-triggered", "test stress transfer or
  pore-pressure diffusion for these events", "relocate and interpret this
  sequence", mentions HypoDD or GrowClust relocations, rate-and-state or
  Coulomb stress for a swarm, or wants to port a sequence study to a new region.
metadata:
  status: "unevaluated draft"
---

# Analyzing swarm drivers

> **Status: unevaluated draft.** This skill has not been tested against reference results or by
> an independent scientist, and its rules come from a single study. The first time you use it in
> a session, tell the user that, in one sentence. In any report built with it, say that the method
> came from an unevaluated draft skill and that the numbers and interpretations need the
> scientist's own check. Following this skill is not evidence that a result is correct.

You already know the seismology. This skill holds what a first pass gets wrong: the checks that
turned out to matter, in the order they matter. It was distilled from a finished swarm study in
which an external code audit and the lead scientist reversed about a dozen first-pass
conclusions. Every rule below traces to one of those reversals
([references/traps.md](references/traps.md)).

In the main conversation you are the lead for the study. You talk to the scientist, you own the
records, and you hand bounded work to others ([references/roles.md](references/roles.md)). You
do not judge your own results: the audit is done by a reader who has not seen your reasoning (the
`auditing-sequence-analyses` skill, in a fresh session or subagent).

## When to use

- A sequence or swarm with a catalog and waveforms, and a question about what drives it.
- Revising such a study, or carrying its method to another region.
- Not for routine catalog building, single-event source studies or hazard calculations.

## Stages and gates

A stage starts only when the gate of the stage before it has a passing record.

| # | Stage | Gate before the next stage |
|---|---|---|
| 0 | Preflight: what the data of this region can support ([references/preflight.md](references/preflight.md)) | The scientist accepts the scope |
| 1 | Catalog and magnitudes | Unshifted comparison with the agency; imputed values flagged |
| 2 | Relocation | One station left out at a time; alternative velocity models |
| 3 | End-to-end synthetic | Coverage of the stated interval checked |
| 4 | Structures (fitted planes) | Stable with stations removed; the scientist accepts the geometry |
| 5 | Source parameters, repeaters | Corner frequencies only where resolved; assumed stress drops kept apart from measured |
| 6 | Focal mechanisms against the planes of stage 4 | Chance share beside every match; type of faulting separated from choice of plane |
| 7 | Medium properties | Bias, scatter and recovery tests; time against space addressed |
| 8 | Drivers | Kernel tests passed; every sign case; simple-predictor and other-period baselines |
| 9 | Working models | Each element graded computed, inferred or assumed |
| 10 | Audit | No automatic failure; no rubric criterion below 2 |
| 11 | Write-up from the claims ledger | The scientist releases |

Four sibling skills in this plugin hold the detailed procedure for parts of this table: the
`setting-up-a-study-region` skill writes the region configuration before stage 0; the
`assessing-depth-reliability` skill is the depth gate of stage 2 and must pass before any
depth-based claim; the `preregistering-hypothesis-tests` skill fixes the statistic and decision
table before stage 8 or any other test; the `guarding-data-integrity` skill covers ingest,
pair files, imputed values, provenance and release at every stage.

Stages 5 to 8 may run in parallel once 3 and 4 have passed. Drivers computed before stage 3 will
have to be redone. [references/methods.md](references/methods.md) gives the gate and the limits
to state for each analysis.

Stop for the scientist at four places: after preflight, after structures, after the audit and
before models are written into text, and before anything leaves the study. Also ask before any
download above 1 GB, anything that uses an HPC allocation or cloud credits, writing outside the
project directory, and deleting anything.

## The loop inside every stage

1. **Frame the question as a budget.** State what must be explained and in what units: stress
   needed to reload a patch (stress drop / friction), pressure change available, slip rate implied,
   time scales. A driver is a candidate only if it closes the budget within an order of magnitude.
2. **Measure with the best geometry you have.** Relocated positions and fitted planes, never the
   catalog trend. Record which geometry file every test used.
3. **Validate the calculation before reading its output.** No kernel, estimator or solver produces
   a reported number until it passes tests written for it. The driver script exits if the
   validation record is missing ([references/records.md](references/records.md)).
4. **Quantify uncertainty end to end.** A bootstrap of a quantity that depends on relocation can
   understate the scatter by a factor of two. Run a synthetic through the whole chain (forward
   times, relocation, selection, estimator) and report that scatter. State the resolution from
   synthetic recovery, not from the grid spacing.
5. **Test against chance and against the alternative.** Every "X matches Y" needs the share
   expected with no constraint (whole search grid, shuffled times, a simple predictor such as a
   60-day rainfall sum, other years).
6. **Separate time from space, source from medium, station from source.** Before calling anything
   a change or a body, find where and when the samples on each side of the comparison lie.
7. **Write the interpretation as working models.** One table: model, observations it accounts for,
   what it must assume or fails to account for, decisive test
   ([references/interpretation.md](references/interpretation.md)).
8. **Enter the claim in the ledger, then have it audited.** One entry per statement that may be
   reported. Run the ledger check below, then hand the claims and file paths, not your reasoning,
   to the auditor.

## Hard rules

- A number is reportable only if a script in the study runner produced it and wrote it to a file.
  Never write an output file by hand. Say whether you reran a number or read it from a record.
- Before interpreting, list three observations the interpretation must also explain (permanence,
  timing, other periods, other stations). Check them first. A permanent cause cannot explain a
  transient anomaly, and that question is cheap to ask before writing.
- Never take the minimum or maximum of a parameter scan without checking that the scan is smooth.
  Extrema amplify numerical noise.
- Rank two alternatives only if they differ by more than the uncertainty. A difference of half a
  standard deviation is not a ranking.
- "Not resolved" is not a result. Say what is constrained and what is not (mechanism type against
  nodal plane; sign against magnitude).
- When the sign of a result depends on an unknown (slip sense, which S wave), report every case and
  the quantity that does not depend on it.
- A model run with a reset or tuned initial state is an experiment on the initial state, not a
  result about the Earth.
- A correlation over one season establishes nothing until other seasons and a simple predictor have
  been tried.
- Fluid and rock properties come from tables at the pressure and temperature of the source, cited.
- Before any rerun, copy the outputs it will overwrite, and confirm the rerun reproduces them.
- When the scientist proposes a mechanism, compute its consequences before agreeing or disagreeing.
  Reply with which parts the numbers support, which they do not, and what you changed.
- When you correct yourself, say so in the first line of the reply, and withdraw the old claim by name.
- State lives in files, not in the conversation. After every decision, write the decision log
  before doing anything else. A context summary is not a record.
- Start the models of a new region from its own budget table, not from the conclusions of an
  earlier study.
- Pushing, sending and publishing are the scientist's actions. Address files by path, never a
  document or window by position ("active", "front").

## Verification

Before an audit, and again before the write-up. `SKILL_DIR` below is the folder that holds this
SKILL.md; the ledger path is relative to the study repository you are working in.

```bash
python $SKILL_DIR/scripts/check_ledger.py claims_ledger.yaml            # structure, required tests, files exist
python $SKILL_DIR/scripts/check_ledger.py claims_ledger.yaml --release  # also requires audit: pass on every entry
python $SKILL_DIR/scripts/check_ledger.py --self-test                   # the checker's own six cases
```

The script reads the ledger and checks that the files it names exist. It writes nothing and uses
no network. It needs Python 3.9 or later and PyYAML; check they are installed and ask before
installing anything.

The same folder holds `guard.py`, an optional guard on tool calls. A person may set it up in
their own client settings. It is not part of this workflow: do not run it, install it or change
any hook or setting yourself.

Then score the work with [rubric.md](rubric.md), or better, have the `auditing-sequence-analyses`
skill run in a fresh session. Fix anything below 2 before reporting.

## Reporting

Lead with the verdict, then the evidence in the order a reader would check it, then limits. Numbers
in tables. Every limit that could change the conclusion is stated beside the conclusion. Paper text
states facts, not the history of the analysis; the history goes in the decision log. Cite with all
authors, title, journal, volume, pages and DOI, checked against a registry, and say whether you
read the full text, the abstract or only the metadata.

## Files

| File | Read it when |
|---|---|
| [references/records.md](references/records.md) | you start a study, add a claim, write a validation record or log a decision |
| [references/roles.md](references/roles.md) | you hand work to a stage worker, an auditor or a reference checker |
| [references/preflight.md](references/preflight.md) | you start a new region |
| [references/traps.md](references/traps.md) | before designing a test, and when a result looks clean |
| [references/methods.md](references/methods.md) | you run or modify an analysis |
| [references/interpretation.md](references/interpretation.md) | you build or revise working models |
| [rubric.md](rubric.md) | before reporting |
