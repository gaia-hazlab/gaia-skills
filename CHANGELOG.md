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

### gaia-overleaf-bridge

- New plugin: `syncing-overleaf-projects` and `compiling-latex-papers` skills, `overleaf-publisher`
  agent, 24 sync and 5 compile test cases, evaluation plan and pilot cases under `evals/`.

### gaia-data-downloader

- Ported from uw-ssec/savvy at commit `e1084bb`, where it was unreleased.

### gaia-seismology

- New plugin: `correcting-pick-timing` skill, with the `pick_timing` 0.1.0 package bundled from
  Denolle-Lab/cascadia_obs_ensemble at commit `a8f6d5f1`.
