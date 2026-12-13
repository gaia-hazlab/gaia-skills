# gaia-earthquake-sequence

> [!WARNING]
> **Work in development. These skills and agents have not been evaluated. Treat them with
> caution and use them at your own risk.**
> They are a first draft. No benchmark, no set of test cases and no independent scientist has
> yet measured whether an agent using them reaches correct conclusions, on any region. They load
> and pass this repository's format checks, and nothing more is claimed. An agent that follows
> them can still be wrong, and can be wrong with confidence. Check every number and every
> interpretation yourself before you rely on it or report it.

**What this is.** A starting draft of skills for taking an earthquake swarm or sequence from a
catalog and waveforms to an interpretation, and a framework for scientists to try them, record
what happened, and so build the evaluation dataset that does not exist yet. The skills say what
order to work in, which check must pass before a number is reported, how to keep claims
traceable, and how to have a result audited by a reader who has not seen the reasoning. They
come from one agent-assisted swarm study that was carried through and then audited, and from the
rules and checks of one agent-assisted catalog and velocity-model project (see
[Provenance](#provenance)), so they encode the lessons of two projects by one group. They hold
method and review rules, not results of those projects. For the seismology part of GAIA.
Maintainer: @mdenolle.

**What comes next.** Evaluation. See [Help evaluate these skills](#help-evaluate-these-skills).

The plugin is listed in the marketplaces with the GAIA "not evaluated" badge (see
[Install](#install)). It stays a draft until a Repère row evaluates it. From a clone, try it with
`claude --plugin-dir community-plugins/gaia-earthquake-sequence`.

## Skills

| Skill | What it does |
| --- | --- |
| `analyzing-swarm-drivers` | The lead's method: twelve stages with gates (preflight, catalog, relocation, end-to-end synthetic, structures, source parameters, mechanisms, medium properties, drivers, working models, audit, write-up), the loop inside each stage, hard rules, the four records (step list, validation records, claims ledger, decision log), and references on traps, methods, interpretation, preflight and roles |
| `auditing-sequence-analyses` | An independent audit against a 13-criterion rubric with five automatic failures; carries its own copy of the rubric and the trap list so an auditor loads nothing else |
| `assessing-depth-reliability` | Decides which depths may be interpreted: above-surface and no-clamp checks, velocity-model audit (start-model nodes, unresolved nodes, start model suited to the setting), model-swap relocation, nearest-station jackknife, station-distance trend, offsets against independent catalogs; a verdict per tectonic unit |
| `preregistering-hypothesis-tests` | Writes and commits `RULES.md` (hypotheses, statistic, decision table, controls, power from counts) before any test statistic, then checks the order from git history; bundles the rules template |
| `setting-up-a-study-region` | Drafts `region.yaml` from public sources with depth datums, licences, candidate velocity models, tectonic units and driver series, and a sign-off list; never signs it; bundles an annotated template |
| `guarding-data-integrity` | Never clamp or drop to pass a check; `error` is not `pass`; station and coverage checks; self-pairs; non-earthquake sources; magnitude scales; imputation ledger; per-run provenance manifest; downstream invalidation; licence and release gates |

## Agents

Claude Code and Cursor only. Other clients get the method from the skills.

| Agent | Tools | What it does |
| --- | --- | --- |
| `sequence-stage-worker` | Read, Write, Edit, Grep, Glob, Bash | Carries out one stage or writes one kernel with its tests; hands back outputs and a validation record; does not interpret. Preloads `analyzing-swarm-drivers`, `assessing-depth-reliability` and `guarding-data-integrity`. No web tools: only the reference checker reaches the web |
| `sequence-auditor` | Read, Grep, Glob, Bash | Audits claims from the ledger and the files. `Bash` is granted so it can rerun the study's own tests and inspect outputs; its instructions forbid editing, but that is an instruction, not a sandbox (see below) |
| `reference-checker` | WebSearch, WebFetch | Verifies references against registries and finds prior work. It has no file tools, so it cannot read study data |

## What it may run

| Command | What it does | Network |
| --- | --- | --- |
| `python skills/analyzing-swarm-drivers/scripts/check_ledger.py claims_ledger.yaml [--release]` | Checks the claims ledger: required fields, the test each claim type needs, and that the files named exist. Reads the ledger; writes nothing | None |
| `python skills/analyzing-swarm-drivers/scripts/check_ledger.py --self-test` | The checker's six built-in cases | None |
| The study's own scripts and tests, through its runner | The stage worker runs analysis steps; the auditor reruns tests under ten minutes. This is the user's own study code, which this plugin neither ships nor vets | Only what the study's scripts do; the skills tell the agent to ask before any download above 1 GB |
| `git log`, `git merge-base --is-ancestor` in the study repository (`preregistering-hypothesis-tests`) | Reads the history to check that the rules were committed before the results. Writes nothing | None |
| `git commit` of `RULES.md` in the study repository (`preregistering-hypothesis-tests`) | Commits the pre-registration file alone, before the analysis. Never pushes | None |
| `pip install pyyaml` or the equivalent in the study environment | Only if PyYAML is missing, and only after the user agrees | The package index |
| Web search and page fetch (`reference-checker` only) | Looks up references in Crossref, DOI resolvers and publisher pages | Yes: registry and publisher sites. Its instructions keep study results and personal names out of every query |

`skills/analyzing-swarm-drivers/scripts/guard.py` is bundled but no skill or agent runs it, and the
skill tells the agent not to install it. It is an optional guard that a
person may wire up as a `PreToolUse` hook in their own client settings: it blocks `git push`,
`git stash`, hand-written files under `outputs/`, edits to built documents under `paper/`, and
commands that address an "active document". It reads one JSON event on stdin, writes nothing and
uses no network. `python skills/analyzing-swarm-drivers/scripts/guard.py --self-test` runs its fourteen cases.

The auditor's rule against editing is an instruction to the agent. A shell can still write
files, so a person who wants the rule enforced should set up the guard above as a hook, or deny
that agent the write and edit tools and file-writing shell commands in their own client settings.

Requirements: Python 3.9 or later and PyYAML for the ledger checker. The skills tell the agent to
check these are installed and to ask before installing anything.

The skills tell the agent to ask a person before large downloads, anything that uses an HPC
allocation or cloud credits, writing outside the project folder and deleting anything, and to
leave pushing, sending and publishing to the scientist.

## Status

| Question | Answer |
| --- | --- |
| Evaluated against reference results? | No |
| Tried by a scientist other than the author? | No |
| Used by a fresh agent session on a study from start to finish? | No |
| Rubric scored by its own auditor on a real study? | No |
| Number of projects the rules were drawn from | Two: one swarm study (first two skills), one catalog and velocity-model project (the four skills added in 0.2.0) |
| Repère leaderboard row for any skill of this plugin? | No. [evaluation/README.md](evaluation/README.md) says how a case becomes one |
| Evaluation cases built for this plugin | None. The case families are designed, not built |
| What has been checked | The plugin passes `pixi run check-all`, and the two bundled scripts pass their self-tests. The four skills added in 0.2.0 have not been loaded in a client session |
| Loading in Codex, Cursor, Copilot | Not tested |

Expect the stage gates, the rubric thresholds and the ledger fields to change as cases come in.

## Help evaluate these skills

The skills become trustworthy only through cases: a request, what the agent did with the skills
loaded, and what a scientist judged right or wrong. The aim is a shared set of such cases across
regions and people, which can then be run again whenever a skill or a model changes.

Two ways to contribute: a field report from a real run (steps below), or a planted-defect case
with its control twin, which is what becomes a Repère leaderboard row and so the only route to
the "evaluated" badge. [evaluation/README.md](evaluation/README.md) explains both.

1. Pick a sequence with public data. A sequence with a published study is best, because the
   paper gives something to compare against.
2. Write down what a correct result looks like before the agent runs.
3. Run the agent with only this plugin loaded:
   `claude --plugin-dir community-plugins/gaia-earthquake-sequence`
4. Have the result audited in a fresh session with the `auditing-sequence-analyses` skill.
5. Fill in [evaluation/case_template.yaml](evaluation/case_template.yaml). The corrections you
   had to make are the most useful part: each one is a rule the skill lacks or states badly.
6. Open an issue on this repository with the filled template and mention the maintainer.

Cases that fail are as useful as cases that pass. Keep unpublished results, credentials, private
paths and personal data out of a case; use the private partition described in the template when
a case cannot be public.

The first fields of the template follow the golden-task format of
[gaia-agentic-ai](https://github.com/gaia-hazlab/gaia-agentic-ai), whose golden suite today
covers the data-downloader agent only. Folding sequence-analysis cases into that suite is
proposed, not done.

## Provenance

| Skills | Distilled from |
| --- | --- |
| `analyzing-swarm-drivers`, `auditing-sequence-analyses` | One agent-assisted swarm study and its external audit |
| `assessing-depth-reliability` | `skills/depth-reliability/SKILL.md`, `CONSTITUTION.md` (sections A and B), `agents/relocation.md`, `agents/tomography.md`, `docs/DESIGN.md` (sections 1 and 4) and the defaults of `lib/seismo_agents/depth.py` and `locate1d.py` |
| `preregistering-hypothesis-tests` | `skills/preregister/SKILL.md` and `templates/RULES_template.md`, `CONSTITUTION.md` (section C), `agents/interpretation.md`, `docs/DESIGN.md` (section 3.7) |
| `setting-up-a-study-region` | `skills/region-setup/SKILL.md`, `agents/region-bootstrap.md`, `regions/README.md`, `regions/template.yaml`, `docs/DESIGN.md` (section 5) |
| `guarding-data-integrity` | `CONSTITUTION.md` (sections A, D, E, F), `agents/data-ingest.md`, `agents/characterization.md`, `agents/imputation.md`, `skills/verify/SKILL.md`, `docs/DESIGN.md` (sections 3.2, 3.3, 3.6) |
| `evaluation/README.md` | `docs/EVALUATION.md` and `evals/` |

All paths in the table from the second row on are under `plugins/seismo-agents/` of
[Denolle-Lab/cascadia_obs_ensemble](https://github.com/Denolle-Lab/cascadia_obs_ensemble) (MIT),
branch `agents/plugin-v0`, commit `e9f1a536` (2026-12-07). The text was rewritten as general
method: no results, station names, event ids or values of that study. Its Python tools
(`bin/seismo`, `lib/seismo_agents/`), hooks, workflows, region files, prior registry and
evaluation fixtures are not bundled; each skill says which tool it replaces with a manual step.

## Install

Listed as not evaluated:

```bash
claude plugin marketplace add gaia-hazlab/gaia-skills
claude plugin install gaia-earthquake-sequence@gaia-skills
```
