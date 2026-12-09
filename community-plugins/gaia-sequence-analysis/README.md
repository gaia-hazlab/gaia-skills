# gaia-sequence-analysis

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
come from one agent-assisted swarm study that was carried through and then audited, so they
encode the lessons of a single case. They hold method and review rules, not results of that
study. For the seismology part of GAIA. Maintainer: @mdenolle.

**What comes next.** Evaluation. See [Help evaluate these skills](#help-evaluate-these-skills).

While `released: false` in `docs/catalog.yml`, no marketplace lists the plugin. Try it with
`claude --plugin-dir community-plugins/gaia-sequence-analysis`.

## Skills

| Skill | What it does |
| --- | --- |
| `analyzing-swarm-drivers` | The lead's method: twelve stages with gates (preflight, catalog, relocation, end-to-end synthetic, structures, source parameters, mechanisms, medium properties, drivers, working models, audit, write-up), the loop inside each stage, hard rules, the four records (step list, validation records, claims ledger, decision log), and references on traps, methods, interpretation, preflight and roles |
| `auditing-sequence-analyses` | An independent audit against a 13-criterion rubric with five automatic failures; carries its own copy of the rubric and the trap list so an auditor loads nothing else |

## Agents

Claude Code and Cursor only. Other clients get the method from the skills.

| Agent | Tools | What it does |
| --- | --- | --- |
| `sequence-stage-worker` | Read, Write, Edit, Grep, Glob, Bash | Carries out one stage or writes one kernel with its tests; hands back outputs and a validation record; does not interpret. No web tools: only the reference checker reaches the web |
| `sequence-auditor` | Read, Grep, Glob, Bash | Audits claims from the ledger and the files. `Bash` is granted so it can rerun the study's own tests and inspect outputs; its instructions forbid editing, but that is an instruction, not a sandbox (see below) |
| `reference-checker` | WebSearch, WebFetch | Verifies references against registries and finds prior work. It has no file tools, so it cannot read study data |

## What it may run

| Command | What it does | Network |
| --- | --- | --- |
| `python skills/analyzing-swarm-drivers/scripts/check_ledger.py claims_ledger.yaml [--release]` | Checks the claims ledger: required fields, the test each claim type needs, and that the files named exist. Reads the ledger; writes nothing | None |
| `python skills/analyzing-swarm-drivers/scripts/check_ledger.py --self-test` | The checker's six built-in cases | None |
| The study's own scripts and tests, through its runner | The stage worker runs analysis steps; the auditor reruns tests under ten minutes. This is the user's own study code, which this plugin neither ships nor vets | Only what the study's scripts do; the skills tell the agent to ask before any download above 1 GB |
| `pip install pyyaml` or the equivalent in the study environment | Only if PyYAML is missing, and only after the user agrees | The package index |
| Web search and page fetch (`reference-checker` only) | Looks up references in Crossref, DOI resolvers and publisher pages | Yes: registry and publisher sites. Its instructions keep study results and personal names out of every query |

`skills/analyzing-swarm-drivers/scripts/guard.py` is bundled but no skill or agent runs it, and the
skill tells the agent not to install it. It is an optional guard that a
person may wire up as a `PreToolUse` hook in their own client settings: it blocks `git push`,
`git stash`, hand-written files under `outputs/`, edits to built documents under `paper/`, and
commands that address an "active document". It reads one JSON event on stdin, writes nothing and
uses no network. `python skills/analyzing-swarm-drivers/scripts/guard.py --self-test` runs its twelve cases.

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
| Number of studies the rules were drawn from | One |
| What has been checked | The plugin loads in Claude Code, passes `pixi run check-all`, and the two bundled scripts pass their self-tests |
| Loading in Codex, Cursor, Copilot | Not tested |

Expect the stage gates, the rubric thresholds and the ledger fields to change as cases come in.

## Help evaluate these skills

The skills become trustworthy only through cases: a request, what the agent did with the skills
loaded, and what a scientist judged right or wrong. The aim is a shared set of such cases across
regions and people, which can then be run again whenever a skill or a model changes.

1. Pick a sequence with public data. A sequence with a published study is best, because the
   paper gives something to compare against.
2. Write down what a correct result looks like before the agent runs.
3. Run the agent with only this plugin loaded:
   `claude --plugin-dir community-plugins/gaia-sequence-analysis`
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

## Install

Once released:

```bash
claude plugin marketplace add gaia-hazlab/gaia-skills
claude plugin install gaia-sequence-analysis@gaia-skills
```
