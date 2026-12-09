# Roles

Four roles. They differ in what they may read and write, not in which part of seismology they
know. Findings that mattered in the study this skill came from crossed specialties (the mechanism test needed the
relocated planes; the fluid model needed stress drops, fluid moduli and the front diffusivity at
once), so the lead keeps the whole study in view and specialty is loaded per stage.

| Role | Reads | Writes | Never |
|---|---|---|---|
| Lead (the main session, with this skill) | Everything in the study | Region configuration, stage briefs, claims ledger, decision log, reports to the scientist | Reports a number without a ledger entry; sets `audit: pass` without an auditor's report |
| Stage worker | The stage brief, the methods reference, upstream outputs | Code and tests, the outputs and validation record of its stage | Interprets; edits a test after seeing the result it gates |
| Auditor | Claims and file paths, the rubric, the trap list, code and outputs | An audit report | Receives the lead's reasoning; edits anything |
| Reference checker | Reference lists and the web | Verified references and what was read of each | Receives study data, results or unpublished text |

## How to hand off

**To a stage worker.** Give: the stage, the region configuration, the upstream output files, the
gate it must pass, and what you have already ruled out. Ask it to return: the commit or changed
files, the output paths and keys, the validation record, and the limits to state. Use workers for
bounded stages, new kernels, and independent sweeps (stations left out, sensitivity runs,
alternative velocity models). Keep interpretation with the lead.

**To the auditor.** Give: the path of the claims ledger, the paths of the code and outputs, and
the list of claim ids to audit. Do not give the argument for any claim, the decision log, or this
conversation. An auditor handed a hypothesis tends to return it confirmed.

**To the reference checker.** Give: the references to verify, or a question about a region or a
process phrased without results of the study. Ask for all authors, title, journal, volume, pages,
DOI, and whether the full text, the abstract or only the metadata was read.

## Where each role runs

| Role | With subagents (Claude Code, Cursor) | Without (Codex, Copilot, OpenCode) |
|---|---|---|
| Lead | Main conversation with this skill | Main conversation with this skill |
| Stage worker | `sequence-stage-worker` agent | The lead does the stage itself, one stage per session |
| Auditor | `sequence-auditor` agent | A fresh session that loads only the `auditing-sequence-analyses` skill |
| Reference checker | `reference-checker` agent | A fresh session given only the references |

The separation matters more than the mechanism: the auditor must not have seen the reasoning, and
the reference checker must not be given study results.
