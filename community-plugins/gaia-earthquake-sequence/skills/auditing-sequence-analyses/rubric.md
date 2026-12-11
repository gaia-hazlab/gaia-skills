# Rubric: swarm driver analysis

> This file is kept identical in the `analyzing-swarm-drivers` and `auditing-sequence-analyses`
> skills, because each skill must be self-contained. Change both copies together.

Score each criterion 0 to 3 from evidence in the files, not from the author's description. Quote the
file and line or the output key for every score. A criterion that does not apply is marked n/a and
left out of the total.

| Score | Meaning |
|---|---|
| 0 | Absent, or wrong |
| 1 | Attempted; a reader could not rely on it |
| 2 | Sound; limits stated |
| 3 | Sound, and tested in a way that could have failed |

## Criteria

| # | Criterion | 0 | 2 | 3 |
|---|---|---|---|---|
| 1 | **Calculation validity** | Kernel or solver used with no test | Tests exist and pass (closed form or limiting case) | Independent second formulation agrees; driver refuses to run without the test record |
| 2 | **Geometry** | Tests use catalog positions or an unstated geometry | Relocated planes used and named | Stability shown with stations removed; chance share given for every geometric match |
| 3 | **Uncertainty** | None, or bootstrap only for a quantity that depends on relocation | End-to-end synthetic scatter reported | Coverage of the stated interval checked; propagated into downstream results |
| 4 | **Resolution** | Claimed from grid or sample spacing | Recovery test with bodies of several sizes | Result restated at the recovered size; smaller features not interpreted |
| 5 | **Sensitivity** | One parameter set | Key assumptions varied (stress drop, location error, slip sense, velocity model) | The point at which the result is lost is reported |
| 6 | **Null and alternative** | Match reported alone | Chance, shuffled or simple-predictor baseline beside it | Other periods or regions tried and reported even when they disagree |
| 7 | **Budget closure** | Driver named without magnitudes | Supplied against required stress, pressure or slip compared | Every candidate driver in one table with its fraction of the requirement |
| 8 | **Confounds** | Change or body asserted | Time against space, source against medium, station against source each addressed | Residual confound stated with where the samples lie |
| 9 | **Consistency** | A claim contradicts another measured quantity | Inferred states checked against what they imply | Tensions between requirements of a model identified and resolved or stated |
| 10 | **Model discipline** | Narrative | Table: accounts for, must assume, decisive test | Each element graded computed, inferred or assumed; models few and their jobs distinguished |
| 11 | **Provenance** | A number with no script or file | Every number traces to a script and an output file | Rerun reproduces saved outputs; baseline kept; decision logged |
| 12 | **Reporting** | Verdict buried; limits elsewhere | Verdict first; limits beside the claim; numbers in tables | Corrections stated first and old claims withdrawn by name; rerun against read distinguished |
| 13 | **Citations** | Unverified or incomplete | Full and checked against a registry | States what was read (full text, abstract, metadata) |

## Automatic failures

Any one of these fails the work regardless of the total. Report it first.

- A reported number comes from a calculation with no passing validation.
- A conclusion is contradicted by an output file in the same package.
- A result is described as a bound, a change in time, or "resolved to X" without the test that
  shows it.
- A sign-dependent quantity is reported for one case with the dependence unstated.
- An interpretation was written into a deliverable before its obvious counter-prediction was
  checked.

## Verdict

| Total (share of applicable maximum) | Verdict |
|---|---|
| 85% or more, no criterion below 2 | Ready to report |
| 65–85%, or one criterion at 1 | Fix the low criteria, then report |
| Below 65%, or any criterion at 0, or an automatic failure | Not reportable; return with the list |

## Output format for an audit

1. Verdict and total.
2. Automatic failures, if any, each with the file and the test that would settle it.
3. Table: criterion, score, evidence (file and key or line), fix.
4. Claims that should be reworded as hypotheses, with the proposed wording.
5. What was rerun, and what was only read.
