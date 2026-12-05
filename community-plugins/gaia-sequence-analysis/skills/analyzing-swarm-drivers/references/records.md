# The four records

These files are what the lead, the workers and the auditor pass to each other. They live in the
study repository beside the code. Anything not in one of them did not happen: conversations are
summarized and lost, files are not.

| Record | Suggested path | Holds | Written by | Read by |
|---|---|---|---|---|
| Step list | `study.yaml` | Ordered steps with inputs, outputs and gates | Lead, workers | Runner, auditor |
| Validation records | `outputs/validation/<kernel>.json` | Tests run, values, `passed`, commit | The test script of each kernel | Drivers (exit without it), auditor |
| Claims ledger | `claims_ledger.yaml` | One entry per statement that may be reported | Lead | Auditor, write-up step |
| Decision log | `decision_log.md` | Dated decisions, the reason, who decided | Lead | Scientist, later sessions |

A region configuration (`region.yaml`: bounding box, time window, catalog source, networks,
velocity models, candidate drivers and their data sources) keeps place names out of the scripts.

## Validation record

Written by the test script, never by hand.

```json
{
  "kernel": "crack_stress",
  "commit": "<hash>",
  "date": "<ISO date>",
  "tests": [
    {"name": "interior returns -1 stress drop", "value": -1.0, "expected": -1.0, "tolerance": 0.01, "passed": true},
    {"name": "two formulations agree", "value": 0.004, "expected": 0.0, "tolerance": 0.02, "passed": true}
  ],
  "passed": true
}
```

A driver starts by reading this file and exits with a message when it is missing, when `passed` is
false, or when the kernel file is newer than the record.

Each kernel needs one closed form, one limiting case and one independent formulation, plus one
test that could fail on numerics (smoothness of a scan, direction of a group velocity).

## Claims ledger entry

```yaml
- id: vpvs-patch-low-period
  statement: In-situ Vp/Vs of the patch is <value> +/- <uncertainty> for <period>
  type: change_in_time          # value | bound | change_in_time | geometric_match | budget | resolution
  grade: computed               # computed | inferred | assumed
  step: <step name in the step list>
  output: <path>#<key>
  validation: <path to the validation record>
  uncertainty_from: end-to-end synthetic scatter
  counter_prediction: the same ratio before and after in the same volume
  counter_test: <path>#<key>
  residual_confound: events before lie at the base of the volume, after at its top
  verified: rerun <date>        # rerun <date> | read from record
  audit: pending                # pending | pass | reword | fail
```

Fields every entry needs: `id`, `statement`, `type`, `grade`, `verified`, `audit`.

A computed claim also needs `step`, `output`, `uncertainty_from`, and `validation` (or
`no_kernel: true` when no kernel, estimator or solver is involved).

| Type | Extra fields | Why |
|---|---|---|
| `bound` | `inequality` | A sum was once called a bound with no inequality behind it |
| `change_in_time` | `counter_prediction`, `counter_test`, `residual_confound` | A body in space was once read as a change, and the reverse |
| `geometric_match` | `geometry` (the file of planes used), `chance_share` | A test once used the catalog trend, and a match was once reported with no baseline |
| `budget` | `required`, `supplied` | A driver was once named with no magnitudes |
| `resolution` | `recovery_test` | Resolution was once claimed from grid spacing |

`python $SKILL_DIR/scripts/check_ledger.py claims_ledger.yaml` (`SKILL_DIR` is the folder that holds
this skill's SKILL.md) checks all of this and that the files exist. With
`--release` it also refuses any entry whose audit is not `pass`. The write-up step runs it with
`--release` and stops on failure. Only the lead sets `audit`, and only from an auditor's report.

## Decision log entry

```markdown
## <date> Lithology not retained for the low Vp/Vs
Decided by: scientist. Reason: the ratio is low for one period only; a lithology is permanent.
Evidence: <path>#<key>. Withdraws: "quartz-rich host" (supplement, medium section).
```

Log a decision when a claim is withdrawn, a driver is dropped from scope, a method is replaced, a
gate is passed, or the scientist rules on anything.

## Before a rerun

Copy the outputs a step will overwrite to `old/<label>_<date>/`, rerun, and confirm the rerun
reproduces them or explain each difference in the decision log.
