# Changelog

Notable changes to this repository and its plugins. Each pull request adds a line under
`## [Unreleased]`, in the subsection for the plugin it changes, or under `### Repository` if it
changes no plugin.

## [Unreleased]

### Repository

- Skills grouped by research domain: `categories:` and a required `category:` per plugin in `docs/catalog.yml` (research practice, data I/O, seismology, geodesy and remote sensing, sensor networks, infrastructure, data assimilation). The catalog is grouped by category, and `pixi run sync` copies the category into the Claude Code and Codex marketplaces. `new-skill` takes `--category` for a new plugin.
- GAIA evaluation badges (`docs/badges/`): the catalog shows "evaluated" for a skill or agent only when its `evaluation:` record in `docs/catalog.yml` names a Repère leaderboard row that clears the quality floor at the current plugin version; `check-all` validates the records.
- README: work-in-development warning, badges, skills by domain, client compatibility (Grok Build and Meta Muse Code added), repository layout, contribution paths. Contributor guide: building for every client, and getting a skill evaluated through a Repère golden dataset.

- User guide (`docs/user-guide.md`) and contributor guide (`docs/contributor-guide.md`); CONTRIBUTING.md now points to the contributor guide for the walkthrough. Corrected `docs/adding-an-agent.md`: `/agents` does not list subagents, use `claude plugin details`.
- Guide for adding an agent: `docs/adding-an-agent.md`, linked from README and CONTRIBUTING.
- Repository scaffold following uw-ssec/savvy: marketplace manifests for Claude Code, Codex and
  Cursor, generated skill catalog, `new-skill` scaffolder, Validate Plugins CI.

### gaia-core

- 0.1.1: `authoring-gaia-skills` passes `--category` to `new-skill` for a new plugin.
- New plugin: `authoring-gaia-skills` skill and `skill-reviewer` agent.

### gaia-overleaf-bridge

- New plugin: `syncing-overleaf-projects` and `compiling-latex-papers` skills, `overleaf-publisher`
  agent, offline test suites for sync, compile and BibTeX fetch, evaluation plan and pilot cases under `evals/`.

### gaia-data-downloader

- Ported from uw-ssec/savvy at commit `e1084bb`, where it was unreleased.

### gaia-seismology

- 0.1.1: `validate` counts rows present only in the output (`rows_added`) and treats added or dropped rows as changes outside the rules; before, extra output rows were never compared.
- New plugin: `correcting-pick-timing` skill, with the `pick_timing` 0.1.0 package bundled from
  Denolle-Lab/cascadia_obs_ensemble at commit `a8f6d5f1`.

### gaia-earthquake-sequence

- Released (`released: true`): listed in the Claude Code, Codex and Cursor marketplaces at
  0.2.0 with the GAIA "not evaluated" badge. Still a draft; no Repère row yet.
- New draft plugin (unreleased): `analyzing-swarm-drivers` and `auditing-sequence-analyses`
  skills; `sequence-stage-worker`, `sequence-auditor` and `reference-checker` agents.
  Unevaluated: carries a use-at-your-own-risk notice and an evaluation case template.
- 0.2.0 (unreleased, unevaluated): `assessing-depth-reliability`, `preregistering-hypothesis-tests`,
  `setting-up-a-study-region` and `guarding-data-integrity` skills, distilled from
  Denolle-Lab/cascadia_obs_ensemble `plugins/seismo-agents` at commit `e9f1a536`;
  `evaluation/README.md` on planted-defect cases with control twins and the route to a Repère
  leaderboard row.
