---
name: guarding-data-integrity
description: >-
  Rules and checks that keep earthquake catalogs, picks, differential-time
  files, magnitudes, imputed values and released products honest in a
  sequence study: never clamp, move or drop a value to pass a check; flag
  instead; a check that cannot run reports error; impossible values are
  computation errors; self-pairs, coverage gaps, non-earthquake sources and
  magnitude scales handled explicitly; a provenance manifest with checksums
  and licences per run; downstream products listed when an input changes;
  release and licence gates. Use when ingesting or cleaning a catalog,
  building differential times, imputing missing values, or preparing a
  catalog or product for release.
metadata:
  status: "unevaluated draft"
---

# Guarding data integrity

> **Status: unevaluated draft.** This skill has not been tested against reference results or by
> an independent scientist, and its rules come from a single project. The first time you use it in
> a session, tell the user that, in one sentence. In any report built with it, say that the method
> came from an unevaluated draft skill and that the products need the scientist's own check.

The failures this skill guards against are quiet: a depth clamped to zero so a check passes, a
pair file with events paired to themselves, a check that crashed and was read as a pass, a
corrected input whose old version still feeds three products. Each one looked like a clean result.
The `analyzing-swarm-drivers` skill holds the stage order and the claims ledger; this skill holds
the rules for the data and products those stages pass along.

## When to use

- Ingesting stations, picks or catalogs; building a canonical catalog from a source catalog.
- Building differential times, clustering or declustering, computing magnitudes and completeness.
- Filling missing or unresolved values (velocity nodes, magnitudes, fixed depths, metadata).
- Preparing a catalog, model or report for release, or adding external code to a repository.

## Rule 1: never hide a problem

- Never clamp, move, drop or edit a value to make a check pass. Flag it, keep it visible, trace
  the computation that produced it, fix that, and recompute.
- Keep questionable data with a flag. Drop data only when the scientist has chosen to, and keep a
  list of what was dropped and why.
- Impossible values are computation errors, not data to tidy: events above the solid surface,
  depths far below the slab, Vp/Vs outside the physical range, a base of seismicity near mantle
  temperatures. Name the computation to inspect (datum, grid sampling, frame transform, units).
- A check that cannot run reports `error` with the reason, never `pass`. A solver that did not
  converge is a failure.
- Release row counts equal input row counts unless the scientist approved a removal.

Every run writes its checks to a file, one entry per check:

| Field | Values |
|---|---|
| `check_id` | a stable name |
| `status` | `pass`, `warn`, `fail`, `not_applicable` (with the reason), `error` (with the reason) |
| `value`, `threshold`, `unit` | the number tested and the rule it was tested against |
| `evidence` | the output tables that show it |

The run's verdict is `block` if a critical check fails or errors, `caution` if any check fails or
warns, `clear` otherwise. The same list of checks appears in every run, so a missing check is
visible.

## Rule 2: catalogs, picks and stations

- Compare the set of stations in the picks with the set in the station metadata, for the epochs
  used. Fail on any gap. A station inventory derived from an older pick set is a known way to lose
  stations silently.
- Map waveform and pick availability by station and network over time. Coverage gaps look like
  rate changes; mark them so no one reads them as seismicity changes.
- Pick timing: time each pick from the header of the record that contains it, and scan for
  sample-rate drift and station clock drift before using the picks. The `correcting-pick-timing`
  skill of the `gaia-seismology` plugin does this. Flag corrected picks; never drop them.
- Normalising a catalog preserves rows. Check coordinate and id precision (truncated digits),
  dates against the source picks, negative travel times and impossible amplitudes. Write
  coordinates and ids with enough significant digits.
- Record each catalog's depth datum from its documentation; if unknown, carry both readings.

## Rule 3: pairs, clusters and magnitudes

- Differential-time and nearest-neighbour files: assert zero pairs with the same id on both sides,
  zero duplicate pairs in either order, and zero pairs of different ids with identical
  hypocentres. Fix the pair builder, not the pair file.
- Check that relative relocation does not shift the absolute frame.
- Clustering and declustering: record every parameter, remove self-pairs, and test the
  sensitivity to the parameters. Swarm metrics follow the catalog's clustering as much as the
  physics: compare them with time-shuffled catalogs.
- Non-earthquake sources (quarry blasts, explosions, instrument test signals): flag them and
  exclude them from completeness, b-value and clustering. Never delete them.
- Magnitudes: one scale per analysis, or an explicit conversion with its uncertainty (local and
  moment magnitudes diverge for small events). Check every iterative calibration for convergence.
  Check amplitude processing for silent changes: resampling to the same rate is not a no-op.

## Rule 4: imputed values

- Fill a gap only from a documented prior chosen for the tectonic setting, with a source and DOI.
- Flag every imputed value in the product (a column or variable that downstream code must read)
  and write one ledger row per imputed value or block:

  | Column | Meaning |
  |---|---|
  | `quantity` | what was filled |
  | `location` | node or event id |
  | `method`, `prior_id`, `prior_source` | how, from what, with DOI |
  | `value`, `prior_sigma` | the filled value and its uncertainty |
  | `reason` | `unresolved`, `missing` or `out_of_range` |
  | `created_at`, `run_dir` | from the clock; where it was made |

- Never change a resolved or measured value; assert it in the imputation script.
- Never invent a depth. Flag fixed or default depths as fixed and exclude them from depth
  statistics.
- Rerun the downstream quantity that matters with the prior varied within its uncertainty and with
  an alternative prior. Report how much the answer moves.

## Rule 5: provenance and licences

Each run writes a manifest beside its outputs:

| Field | Holds |
|---|---|
| `started_at`, `finished_at` | from the clock (`date`), never estimated |
| `code` | repository, commit, whether the tree was dirty |
| `tools` | name, version, path, sha256, licence, bring-your-own or not |
| `inputs` | path, sha256, role, licence |
| `params` | every parameter, including any frame transform applied to depths |
| `outputs` | path, sha256, role |
| `supersedes` | earlier outputs this run replaces |

- When an upstream input is corrected, list every downstream product built on the old version
  (search the manifests for its checksum) and record a rerun or keep decision for each in the
  decision log.
- Share-alike data licences carry over to derived products; write them into the manifest and the
  release notes.
- Licence-restricted code (tomoDD and similar) never goes into git, a bundle, a container, a data
  deposit or a log. Before a commit, check the index for it. If the user asks to add it, explain
  the licence and stop.

## Rule 6: release gates

- Ask the scientist before merging, deleting branches or data, publishing, minting a DOI,
  contacting anyone, or overwriting a product. "Publish" means an upload to a private draft unless
  the scientist says public. Never call a publish action yourself.
- A release candidate carries release notes that say what was checked, what was changed and why,
  and end with a plain ready or not-ready statement. A not-ready verdict on evidence is a correct
  outcome, not a failure.
- The decision log is append-only. Corrections are new entries.

## Verification

- The checks file of every run lists every check with a status; no `error` was read as a pass.
- Input row counts equal output row counts, or the difference is the approved removal list.
- Self-pair assertions ran on every pair file.
- Every product with imputed values has a flag and a ledger; every manifest checksum re-hashes.
- `git ls-files` shows no licence-restricted file.

The source project's deterministic tools (`seismo stats self-pairs`, `seismo provenance`,
`seismo battery`) and its hooks are not bundled. The rules above are what they enforced.
