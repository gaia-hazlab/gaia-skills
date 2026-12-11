# Pre-registration: <study id>

This file is registered when it is committed to git before any result file exists. Fill every
section, write `registered_at` from the clock (`date`), then commit this file alone. After that
commit, do not edit sections 1 to 8: record every change, and every output that was not
registered, in section 9, in the same commit as the change.

- Study id:
- Drafted at (from the clock):
- Region configuration and its sign-off:
- Decision log entry that opened the study:

## 1. Question

<the question, in one or two sentences>

## 2. Hypotheses and discriminating predictions

Each hypothesis needs a prediction that the others do not make. A prediction shared by all
hypotheses cannot decide between them.

| id | hypothesis | prediction if true | prediction under the alternatives | observable that separates them |
|---|---|---|---|---|
| H0 | | | | |
| H1 | | | | |

## 3. Data and units fixed in advance

- Catalogs and models (path, version, sha256):
- Unit of analysis (event, block, profile, node, tectonic unit) and how units are defined:
- Inclusion and exclusion rules, decided now:
- Depth datum, and the depth-reliability filter (model-controlled depths excluded):
- Region of interest and resolution mask (interpret only inside the resolution):
- Spatial correlation length or resolution scale used for blocking:

## 4. Primary statistic and how it is computed

- Statistic id: S1
- Definition (formula, units, sign convention):
- Script and exact command (path, code commit at registration):
- Null distribution and how it is built (block permutation or bootstrap at the correlation
  scale; null-truth case with the same data geometry):
- Seeds and number of realisations; required stability across seeds:
- Secondary statistics, each with an id (S2, S3, ...). Anything not listed here is post hoc:

## 5. Decision table

Thresholds are fixed here and are not changed after any statistic is seen.

| outcome | condition | threshold | consequence |
|---|---|---|---|
| pass (supports H1) | | | |
| kill (rejects H1) | | | |
| inconclusive | | | |

The outcome is inconclusive by rule when the effective number of independent blocks is below
<minimum, 10 in the source template>, when a control fails, or when the answer changes with the
seed.

## 6. Controls

- Null-truth or synthetic control with the same data geometry:
- Propagation of measured depth offsets against independent catalogs, median and worst case:
- Held-out arms computed without the held-out data:
- Self-pairs removed from nearest-neighbour results, asserted by id:
- Negative control (a unit or period where no effect is expected):

## 7. Power from counts

Use counts, coverage and geometry only; no test statistic.

- Number of units and effective number of independent blocks:
- Smallest effect detectable at the chosen alpha with that number:
- Expected outcome if the effect is absent:

## 8. Registered outputs (machine-readable)

`registered_outputs` lists result files (paths relative to this file's folder, globs allowed) and
statistic ids.

```yaml
study: "<study id>"
question: "<question>"
registered_at: null        # written from the clock just before the registering commit
registered_outputs:
  - path: results/primary_statistic.json
    statistic: S1
  - path: results/null_distribution.csv
```

## 9. Deviations log

Append only. `kind` is `deviation` (decided without seeing a test statistic) or `post_hoc`
(decided after). List every result file that was not registered under `post_hoc_outputs`.

```yaml
deviations: []
#  - id: DEV-001
#    date: "<from date>"
#    kind: deviation
#    change: ""
#    reason: ""
#    affects: []
post_hoc_outputs: []
```
