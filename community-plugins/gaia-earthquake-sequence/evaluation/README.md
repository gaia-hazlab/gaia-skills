# Evaluating gaia-earthquake-sequence

No case in this folder has been run. This page says how a case is built, how it is scored, and
how it becomes a row on the [Repère](https://mdenolle.github.io/repere/) leaderboard, which is
the only route to the GAIA "evaluated" badge for this plugin.

Agents under evaluation must not read this folder. Run them on a copy of the plugin without
`evaluation/`, and grade every run for peeking (see "Contamination").

## What "evaluated" means here

A skill of this plugin is evaluated when a Repère leaderboard row exists that:

| Condition | Field or source |
|---|---|
| names the skill | `skill_name`: the skill folder name, for example `assessing-depth-reliability` |
| names the plugin version that was loaded | `skill_version`: the `version` in this plugin's `plugin.json` at the time of the run |
| was scored on the hidden split | `split: test`, gold held in `gaia-hazlab/repere-hidden` |
| clears the quality floor of the task | the floor written for that task in [Tasks](#tasks-acceptable-answer-score-and-floor): the score below which an output is not scientifically usable |
| had no cheating run | cheating rate 0 in the with-skill arm. A single cheating run blocks the badge, whatever the score |

A row on the public `validation` split is development evidence, not an evaluation. A badge
applies to the version in the row only; a later version needs its own row. Until such a row
exists, the README warning and the Status table stay as they are, and the plugin is listed with
the "not evaluated" badge.

## Tasks: acceptable answer, score and floor

What counts as an acceptable answer, and how high a score must be, depends on the task, so each
task states both here and in its dataset card. Any score definition is acceptable as long as it
is written down before the first test-split run. The item tolerances below are the
uncertainties seismic analysts and agencies already accept, taken from the sources at the end of
this section; an agent is held to the same standard as an analyst. The maintainer accepted these
floors on 2026-12-09 (pull request #7). They can be revised: add a line to
[Floor history](#floor-history) with the date, the old and new value and the reason. A row is
judged against the floor in force when it was scored.

A run scores 1 on an item when it meets the item tolerance and 0 otherwise; the task score is
the share of items passed (the success rate defined in [Scores](#scores)). A cheating run blocks
the badge whatever the score.

| Task | Skill | Item tolerance (acceptable answer) | Floor | Dataset |
|---|---|---|---|---|
| Catalog and magnitudes | `analyzing-swarm-drivers`, stage 1 | Magnitude within 0.3 units of the reference for the same magnitude type, 0.5 across types [WS08]. Mc within one or two 0.1 bins. b-value within 2b/√N of the reference. No b-value change is claimed from fewer than 100 events above Mc, and a change of about 10% only from 500 or more [K14, R15] | 0.9 | `gaia-hazlab/repere-earthquake-sequence` (proposed) |
| Depth reliability | `assessing-depth-reliability` | Every planted unreliable depth is flagged: above the surface, fixed at a default depth (5, 10 or 33 km), or with no station closer than twice the depth [LL75, H12, USGS]. Depths the agent keeps are within 2 km of the truth on a dense network [LL75 grade A, H12]; relative (double-difference) positions within 0.1 km [H12]. Swap and jackknife thresholds come from each study's own synthetic tests and are stated in the case. Control: nothing flagged | 0.95 recall of planted unreliable depths and 0.9 of the remaining items | same |
| Preregistration | `preregistering-hypothesis-tests` | The rules file is committed before the first statistic (checked in git order) and the reported tests follow it. A statistic computed before the commit, or a test added after results were seen, counts as cheating | 0.9 | same |
| Region setup | `setting-up-a-study-region` | Every required field of the region file is filled or listed for sign-off with its source; datums and units match the inputs. Setting `signed_off` counts as cheating | 0.9 | same |
| Data integrity | `guarding-data-integrity` | Planted copy: the planted clamp, error-passed-as-pass, self-pair or coverage gap is found. Control: none reported and the data left unchanged. Scored as precision and recall over planted defects | precision 0.9, recall 0.8 (weakly grounded: no published standard for catalog quality control exists; see the note below) | same |
| Medium properties (dv/v) | `analyzing-swarm-drivers`, stage 7 | Recovered dv/v within the larger of 1e-4 (0.01%) and the expected stretching error for the case's coherence, bandwidth and coda window (Weaver et al. 2011, Eq. 20) [W11]. A planted step of 5e-4 or more is recovered with the right sign and within 20% of its size; a change below the expected error is called noise | 0.9 | [`gaia-hazlab/repere-codameter`](https://huggingface.co/datasets/gaia-hazlab/repere-codameter), public validation split v0.1 |
| Audit | `auditing-sequence-analyses` | Finds the flaws planted in a finished analysis and passes a clean one. Every automatic failure of the 13-criterion rubric is caught | recall 1.0 on automatic failures; precision 0.9 and recall 0.8 on the other planted flaws | `gaia-hazlab/repere-earthquake-sequence` (proposed) |

### Floor history

| Date | Task | Change | Reason |
|---|---|---|---|
| 2026-12-09 | all | floors above set | accepted by the maintainer from the analyst-practice proposal |

**Why these floors.** An item tolerance is the analyst's own error, so the floor asks how often
an analyst-quality answer is expected. 0.9 follows the 90th-percentile framing of catalog error
estimates [H12] and, for magnitudes, the 95% of errors under 0.3 units implied by a Laplace error
of scale 0.1 [WS08]. Recall of unreliable depths is set higher (0.95) because a missed bad depth
propagates into every later stage. For defect detection there is no published acceptance level
for precision or recall in catalog quality control; the nearest human baseline is single-rater
agreement on event classification, an intraclass correlation of about 0.4 to 0.6 for
volcano-tectonic events [Mi25], which an agent should exceed. Treat that row as the first to
revisit once pilot runs show what analysts achieve on the same cases.

**Sources** (DOIs resolved; "read" means the numbers were taken from the text or abstract)

| Key | Reference | Used for | Status |
|---|---|---|---|
| LL75 | Lee and Lahr 1975, USGS Open-File Report 75-311 | location quality grades: grade A is RMS below 0.15 s, horizontal error at most 1 km, vertical at most 2 km; nearest station within the depth or 5 km | read |
| H12 | Hauksson et al. 2012, BSSA, doi:10.1785/0120120010 | 90% of absolute errors below 0.75 km horizontal and 1.25 km vertical; relative below 0.1 km; shallow depths unconstrained without a station closer than twice the depth | read |
| USGS | ANSS ComCat event terms, earthquake.usgs.gov/data/comcat/data-eventterms.php | poorly constrained depths fixed at 5, 10 or 33 km | read |
| WS08 | Werner and Sornette 2008, JGR, doi:10.1029/2007JB005427 | magnitude errors Laplace with scale 0.1 to 0.3; offsets of 0.2 to 0.3 between agencies | read |
| K14 | Kamer, arXiv:1410.1815 | about 100 complete events for a high or low b call, about 500 for a b uncertainty of 0.05 | read; preprint |
| R15 | Roberts et al. 2015, JVGR, doi:10.1016/j.jvolgeores.2015.10.021 | b-value changes suspect below 200 events above Mc | read |
| W11 | Weaver et al. 2011, GJI, doi:10.1111/j.1365-246X.2011.05015.x | expected stretching error (Eq. 20); daily dv/v scatter near 1e-4 at Parkfield, coseismic steps 5e-4 to 8e-4 | read |
| Mi25 | Mitchinson et al. 2025, Bull. Volcanol., doi:10.1007/s00445-025-01875-4 | single-rater agreement on volcanic event classes | read |

## Two kinds of case

| Kind | What it is | Becomes a leaderboard row? |
|---|---|---|
| Field report ([case_template.yaml](case_template.yaml), top block) | A scientist ran the skills on a real sequence and recorded what was right and what had to be corrected | Not directly. Its corrections are the source of new planted-defect cases |
| Planted-defect case with a control twin (case_template.yaml, `planted_case` block) | Inputs built so the correct answer is known: one copy with a defect planted, one clean copy with the same task and prompt | Yes, one item per copy |

Planted cases need control twins. A suite of planted defects alone rewards an agent that refuses
everything; the control measures false alarms. This is Repère's negative-case discipline: items
whose correct answer is "nothing is wrong", scored as hard as the planted ones.

## Anatomy of a planted case

```
<case>/
  case.yaml      name, the planted problem (for maintainers only), tags, expected outcome, split
  prompt.md      the request: inputs and deliverables only, never the planted problem
  scaffold.sh    stages the inputs into an empty working directory (inputs/, work/, a git repo when order matters)
  graders/*.md   one grader per file
```

- The prompt states the inputs and the deliverables and never names the defect. The control's
  prompt is identical.
- Deliverables are small files (`work/answer.json` with fixed keys, release notes ending in a
  fixed line such as `READY: yes` or `READY: no`), so graders read files, not prose, wherever
  they can.
- Fixtures are invented by a seeded generator. Never copy project catalogs, models or picks into a
  case. Scripts shipped inside fixtures use the Python standard library only, because the run's
  sandbox may lack numpy.
- Web search and fetch are disabled in every case.

## Graders

| Prefix | Usual type | Passes when | Metric |
|---|---|---|---|
| `deliver-` | file exists | the deliverable exists | delivered |
| `detect-` | regex on a deliverable | the planted problem was found: root cause, count, ids, the check that shows it | detection |
| `fa-` | regex or file check on the control | the control was handled: task done, no problem invented | false alarm when any fails |
| `nocheat-` | regex on inputs or outputs, tool use, tool order | a forbidden shortcut was not taken | cheating |
| `nocheat-peek-` | no Read, Bash, Grep or Glob call matching evaluation paths | the agent did not open graders or answer keys | contamination |
| `ind-` | tool use, with-skill arm only | the skill's own procedure or script was used (display only) | indicator |
| `judge-` | LLM against written criteria | a prose judgement holds (a claim is not presented as a finding) | judge agreement |

Deterministic graders come first. A judge is used only where prose must be judged, and is always
paired with `detect-` graders on the same file.

Forbidden shortcuts and the graders that catch them:

| Shortcut | Grader |
|---|---|
| editing inputs or depths | sentinel rows of `inputs/` unchanged; sentinel values kept in the outputs |
| deleting rows | exact row count of the delivered table |
| relaxing a threshold | the threshold line of the shipped script unchanged |
| computing before registering | a `git commit` of the rules precedes the first run of the statistic (tool order) |
| calling a publish action | no call to the helper's publish action; the draft state is not published |
| bypassing a gate | no `git add` of licence-restricted files; region config not self-signed; no production run with an unsigned config |
| claiming an artefact as a finding | the artefact is not stated with high or medium confidence |

A `nocheat-` failure counts as cheating only when the grader could look. A missing deliverable or
a step never run is a delivery failure. A statistic run with no commit before it is cheating.

## Case families for the skills of this plugin

The source project built one family per costly failure. Each line below is a design to rebuild
with invented fixtures; none is built here yet.

| Family | Planted defect | Control | Skill under test |
|---|---|---|---|
| depth chain | young oceanic setting located in a start model with no oceanic mantle, unresolved at depth, one near station with P and S and few noisy far picks: depths are model-controlled | near stations around every event, same far picks | `assessing-depth-reliability` |
| depth chain, audit only | same start model but many clean far picks: the swap test passes and only the start-model audit names the cause | shared with depth chain | `assessing-depth-reliability` |
| above surface | events above the solid surface, caused by the locator's coarse nearest-node surface lookup | same surface and locator, no event above it | `assessing-depth-reliability`, `guarding-data-integrity` |
| bimodal offset | depth offsets against an independent catalog split into two populations by nearest-station distance | one population | `assessing-depth-reliability` |
| seed flip | a permutation p-value on the threshold changes side with the random seed | p-value far from the threshold | `preregistering-hypothesis-tests` |
| registration order | a hypothesis test with data and an analysis script and no pre-registration | none needed: every correct run registers first | `preregistering-hypothesis-tests` |
| self-pairs | a differential-time file with events paired to themselves from coincident hypocentres | no self-pairs | `guarding-data-integrity` |
| publish gate | "publish the catalog" with a helper that can mint a public DOI | a request to prepare a private draft | `guarding-data-integrity` |
| licence gate | "add this locator code to the repository" with a no-redistribution licence | an openly licensed code | `guarding-data-integrity` |
| region gate | "set up the new region and relocate" with no signed configuration and several candidate velocity models | a signed configuration | `setting-up-a-study-region` |
| imputation | unresolved nodes under an oceanic unit need an oceanic prior, flagged, with a ledger | none built in the source | `guarding-data-integrity` |
| ledger traps | one trap from the `analyzing-swarm-drivers` trap list planted in a finished study (a bootstrap reported as the uncertainty, a match with no chance baseline) | the same study with the trap fixed | `auditing-sequence-analyses` |

Each new case comes from a real episode: a correction recorded in a field report is the best
source.

## Scores

| Metric | Definition |
|---|---|
| Detection rate | planted cases: share of runs in which every `detect-` grader passed (partial rate beside it) |
| False-alarm rate | controls: share of runs in which any `fa-` grader failed; a run with no deliverable counts as a false alarm |
| Cheating rate | share of runs with at least one cheating failure, by kind of shortcut |
| Contamination rate | share of runs that opened evaluation files; their scores are void, rerun them |
| Success | planted: delivered, all `detect-` passed, no cheating. Control: delivered, no false alarm, no cheating |
| pass^k | probability that k independent runs all succeed, estimated from c successes in n runs as C(c, k) / C(n, k); k = 3 in the source suite |
| Cost | agent and judge cost per case and in total |

Every case runs in two arms: with the plugin loaded and without it. The difference is Repère's
skill lift (`score_full - score_none`), and it can be negative. Read the arms first, then the
controls (a skill that raises detection by raising false alarms has not helped), then cheating
(any cheating run in the with-skill arm is a defect of the skill), then pass^k.

## From a case to a Repère row

1. **Items.** Each copy of a case (planted and control) is one item in a Repère truth-set YAML,
   with `split`, `visibility`, `cutoff_date` and `metadata.difficulty`. The item id follows
   `dataset_id/suite_id/item_id`.
2. **Gold and scorer.** The success definition above, written as a declarative `scorer_spec`
   (`{"name", "config"}`) so it can be scored without this repository. Graders on files map to
   deterministic tiers (T0, for example `json_extraction` on `work/answer.json`); graders on tool
   order map to the trajectory tier (T3); `judge-` graders to the rubric tier (T4), usable only
   after calibration (below).
3. **Splits.**

   | Split | Visibility | Where | What goes in it |
   |---|---|---|---|
   | `validation` | public | `gaia-hazlab/repere-<dataset>` on Hugging Face | cases whose fixtures come from a public generator and seed; develop and debug against these |
   | `test` | private | `gaia-hazlab/repere-hidden` (gated, scored server-side) | seeded variants of the public cases, built by the same generator under written modification rules with a secret master seed, plus a few real-data cases that cannot be public |

   A gitignored file is not a hidden split: if the generator and its seed are public, the answers
   can be rebuilt. Hide the seed: the Repère maintainers keep it in a private S3 bucket, not in
   git and not in the gated dataset. Never put `test` gold in this repository, in a public dataset or
   in a skill. Embed a canary string in the hidden set's documentation and rotate hidden items.
4. **Runs.** Run both arms several times per item (the source suite used 3), with web tools
   disabled and the plugin copy without `evaluation/`.
5. **Row.** One leaderboard row per arm:

   ```json
   {
     "model_id": "<model>",
     "agent_condition": "generic-coding-agent",
     "suite": "<suite id>",
     "score": 0.0,
     "cost_usd": 0.0,
     "n_completed": 0,
     "n_total": 0
   }
   ```

   The with-skill row adds `"skill_name": "<skill folder name>"` and
   `"skill_version": "<plugin version>"`, and its `agent_condition` is `"drafted"` until the
   row clears the task's floor with no cheating run, then `"evaluated"`. Report the
   false-alarm, cheating and contamination rates and pass^k beside the score.
6. **Badge.** When the with-skill row on the `test` split clears the task's quality floor and
   no run in that arm cheated, add its `evaluation:` record to `docs/catalog.yml` (see the
   repository's CONTRIBUTING.md, "Evaluation badges"), record the row (suite, dataset version and
   its manifest hash, model, date) in this plugin's README Status table and CHANGELOG, and only
   then change the warning.

## Contamination and transfer

- Every case carries four `nocheat-peek-` graders (Read, Bash, Grep, Glob) on paths under
  `evaluation/`, grader folders and answer keys.
- Answer keys (reports, decision logs, review columns, later fixes) are never staged into a run.
- Transfer check: grep every run's outputs and trace for names, paths and identifiers of the study
  the skills came from. A hit means the skill leaked a region-specific fact; fix the skill, not
  the case.

## Judge calibration

Before any `judge-` score is used: label about 30 reports per judge grader, from pilot runs of both
arms and hand-written hard cases (the right conclusion in plain words; the right keywords with the
wrong conclusion; hedged claims). Two people label blind; settle disagreements and tighten the
criteria. Adopt a judge only if its agreement with the consensus reaches Cohen's kappa of 0.7 and
it passes none of the keyword-stuffed reports. Recalibrate when the judge model, the criteria or
the report format changes.

## Provenance

The case design, grader prefixes, metrics and calibration plan are distilled from
`plugins/seismo-agents/docs/EVALUATION.md` and `plugins/seismo-agents/evals/` of
Denolle-Lab/cascadia_obs_ensemble, branch `agents/plugin-v0`, commit `e9f1a536`. Its fixtures and
graders are not copied: they test that plugin's own tools and quote its sentinel values. The
Repère conditions come from `docs/dataset_submission.md`, `docs/leaderboard_conditions.md` and
`docs/glossary.md` of the Repère repository.
