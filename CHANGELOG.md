# Changelog

Notable changes to this repository and its plugins. Each pull request adds a line under
`## [Unreleased]`, in the subsection for the plugin it changes, or under `### Repository` if it
changes no plugin.

## [Unreleased]

### Repository

- Guide for adding an agent: `docs/adding-an-agent.md`, linked from README and CONTRIBUTING.
- Repository scaffold following uw-ssec/savvy: marketplace manifests for Claude Code, Codex and
  Cursor, generated skill catalog, `new-skill` scaffolder, Validate Plugins CI.

### gaia-core

- New plugin: `authoring-gaia-skills` skill and `skill-reviewer` agent.

### gaia-data-downloader

- Ported from uw-ssec/savvy at commit `e1084bb`, where it was unreleased.

### gaia-seismology

- New plugin: `correcting-pick-timing` skill, with the `pick_timing` 0.1.0 package bundled from
  Denolle-Lab/cascadia_obs_ensemble at commit `a8f6d5f1`.

### gaia-earthquake-sequence

- New draft plugin (unreleased): `analyzing-swarm-drivers` and `auditing-sequence-analyses`
  skills; `sequence-stage-worker`, `sequence-auditor` and `reference-checker` agents.
  Unevaluated: carries a use-at-your-own-risk notice and an evaluation case template.
- 0.2.0 (unreleased, unevaluated): `assessing-depth-reliability`, `preregistering-hypothesis-tests`,
  `setting-up-a-study-region` and `guarding-data-integrity` skills, distilled from
  Denolle-Lab/cascadia_obs_ensemble `plugins/seismo-agents` at commit `e9f1a536`;
  `evaluation/README.md` on planted-defect cases with control twins and the route to a Repère
  leaderboard row.
