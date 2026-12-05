# Changelog

Notable changes to this repository and its plugins. Each pull request adds a line under
`## [Unreleased]`, in the subsection for the plugin it changes, or under `### Repository` if it
changes no plugin.

## [Unreleased]

### Repository

- User guide (`docs/user-guide.md`) and contributor guide (`docs/contributor-guide.md`); CONTRIBUTING.md now points to the contributor guide for the walkthrough. Corrected `docs/adding-an-agent.md`: `/agents` does not list subagents, use `claude plugin details`.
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
