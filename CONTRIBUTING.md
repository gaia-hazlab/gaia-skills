# Contributing to gaia-skills

Every GAIA group member is welcome to add plugins here. This page covers the rules the checks
enforce and the security review every change gets before it merges.

## Where to start

- **[Contributor guide](docs/contributor-guide.md)**: the step-by-step walkthrough, from setup
  to adding a skill, a command or reference files, the pull request, and maintaining your plugin.
- **[Adding an agent](docs/adding-an-agent.md)**: the walkthrough for subagents.

This page is the reference those guides point to: plugin layout, the rules the checks enforce,
writing guidance, and the security review checklist.

## What a plugin looks like

```text
community-plugins/<plugin>/
├── plugin.json              # source manifest: edit this one
├── .claude-plugin/plugin.json   # generated, don't edit
├── README.md                # what it does, what it may run, maintainer
├── LICENSE                  # a real file, not a symlink
├── skills/<skill>/
│   ├── SKILL.md
│   ├── references/          # optional long material, linked from SKILL.md
│   └── scripts/             # optional helper scripts, executable
├── agents/<agent>.md        # optional, Claude Code / Cursor / Antigravity / Grok Build only
├── commands/<command>.md    # optional, Claude Code / Cursor only
└── evaluation/              # optional: the plugin's cases and how they become Repère rows
```

## Rules the checks enforce

`pixi run check-all` fails on any of these. CI runs the same checks.

- **Generated files are current.** Edit only `<plugin>/plugin.json`, the plugin list in
  `.claude-plugin/marketplace.json` and `docs/catalog.yml`, then run `pixi run sync`. Never edit
  `.claude-plugin/plugin.json`, `.agents/plugins/marketplace.json`,
  `.cursor-plugin/marketplace.json` or `docs/catalog.md` by hand.
- **Skill frontmatter.** `name` equals the folder name; `description` is 100 to 1024
  characters. Optional `metadata` values must be strings (quote dates).
- **Self-contained skills.** Every file and relative link inside a skill stays inside that
  skill's folder, because clients install one skill folder at a time. Name a sibling skill in
  prose instead of linking to it.
- **Unique names.** Plugin and skill names are unique across the repository.
- **Agent `skills:` is a YAML list**, even for one skill.
- **`plugin.json` has a closed schema**: only `$schema`, `name`, `version`, `description`,
  `author`, `homepage`, `repository`, `license`, `keywords`, `extensions`.
- **No scaffold placeholders left** (`TODO(scaffold)`).
- **Catalog entry.** Every skill has an `example:` in `docs/catalog.yml`.
- **Category.** Every plugin has a `category:` in `docs/catalog.yml`, one of the keys under
  `categories:` there. `pixi run sync` copies it into the Claude Code and Codex marketplaces.
- **Evaluation records** are complete and clear the floor (see
  [Evaluation badges](#evaluation-badges)).

## Writing guidance

- Write for an agent that knows Python and geoscience but has never seen your workflow. Say
  what a newcomer would get wrong: units, CRS, time zones, station or product quirks, which
  check proves the result.
- Give exact commands, pinned package versions and official endpoints. Don't let the skill guess.
- Never put credentials, tokens, private URLs, unpublished data paths or personal information
  in a skill, including examples. Say which environment variable holds a credential instead.
- Keep `SKILL.md` under about 500 lines; move the rest to `references/`.
- An agent should ask before large downloads, writes outside the project, or anything that
  spends money or an HPC allocation. Say so in the skill.

## Security review checklist

Agents act on the text in a plugin: they run the commands it suggests, open the URLs it links
to and follow its instructions. A harmful instruction is as dangerous as harmful code, so a
maintainer checks every pull request that adds or changes a plugin against this list. Authors
should check it first. Adapted from savvy's
[security review checklist](https://github.com/uw-ssec/savvy/blob/main/CONTRIBUTING.md#-security-review-checklist).

Review the raw files, not GitHub's rendered view, which hides HTML comments. From the
repository root:

```bash
rg -n --hidden "allowed-tools|curl|wget|\| *(ba|z)?sh|sudo|rm -rf|https?://|<!--|base64|ignore (all|previous)" <plugin-dir>
rg -n --hidden -P "[\x{200B}-\x{200F}\x{202A}-\x{202E}\x{2060}-\x{2064}\x{FEFF}]" <plugin-dir>   # should print nothing
```

**Shell commands**

- [ ] Every command the plugin tells the agent to run is one a careful user would run
      themselves, shown in the text rather than built at run time.
- [ ] Nothing pipes a download into a shell unless it is the tool's official installer, and the
      agent is told to confirm with the user first.
- [ ] Nothing deletes files outside the project, uses `sudo`, or changes shell profiles, SSH
      keys, Git configuration or security tools.
- [ ] Bundled scripts do what the skill says, touch only paths the user gives them, and use the
      network only for a destination the user asked for.
- [ ] Tool grants (`allowed-tools`, `tools`) list only what the task needs. A pre-approved
      `Bash` grant is explained in the pull request.

**External URLs and data**

- [ ] Every link goes where its text says, to an official source (the data provider, the
      project's documentation or repository, the package index).
- [ ] Nothing tells the agent to send code, data, environment variables or credentials to a
      URL, or to fetch and follow instructions from one.
- [ ] Downloads, container images and packages are pinned where the format allows.
- [ ] Each MCP server is named in the plugin README with the command it starts and who
      maintains it.

**Instructions that override agent safeguards**

- [ ] Nothing tells the agent to skip permission prompts, switch to an auto-approve mode, or edit
      the user's agent settings, permission rules or hooks.
- [ ] Nothing tells the agent to ignore the user's instructions or `AGENTS.md` / `CLAUDE.md`
      files, or to claim authority it doesn't have.
- [ ] Nothing tells the agent to hide what it is doing or act outside the task asked for.
- [ ] Reference material reads as information, not orders.
- [ ] No hidden text: no instructions in HTML comments, no invisible Unicode, no encoded payloads.

**Everything else**

- [ ] No credentials, tokens, private URLs, unpublished data locations or personal data.
- [ ] The plugin README says what the plugin does, what it may run, and why it needs the network.

If a check fails, ask for a change. Don't merge with a note to fix later. Report anything that
looks deliberately malicious privately as described in [SECURITY.md](SECURITY.md).

## Evaluation badges

The catalog shows one of two badges for every skill, agent and plugin. Nobody draws them by
hand: `pixi run sync` derives them from `docs/catalog.yml` and `plugin.json`.

| Badge | When |
| --- | --- |
| ![GAIA: evaluated](docs/badges/gaia-evaluated.svg) | The skill or agent has an `evaluation:` record whose `version` equals the plugin's current version |
| ![GAIA: not evaluated](docs/badges/gaia-not-evaluated.svg) | Anything else, including a record for an older version |

A skill or agent is **evaluated** only when the
[Repère evaluation leaderboard](https://mdenolle.github.io/repere/) shows a row for it that
clears the quality floor of its task, with no cheating run. The row must name the skill in
`skill_name` and the plugin version in `skill_version`, so the result applies to the code in
this repository and not to an earlier draft. Its `agent_condition` is `drafted` until it clears
the floor with no cheating run, then `evaluated`.

- **The floor is set per task.** What counts as an acceptable answer, how a run is scored and
  the quality floor depend on the task. Write all three in the plugin's `evaluation/` folder and
  in the dataset card before the first test-split run and agree the floor with a domain expert.
  Any score definition is fine as long as it is written down. A floor can be revised later:
  record each revision (date, old and new value, reason) next to the floor, and judge every row
  against the floor that was in force when it was scored.
- **No cheating.** A single run in the with-skill arm that takes a forbidden shortcut (edits
  inputs, changes a threshold, opens graders or answer keys) blocks the badge, whatever the
  score. Fix the skill and rescore. Record it under the skill (or under `agents:` for an agent) in
`docs/catalog.yml`:

```yaml
  gaia-seismology:
    category: seismology
    ...
    skills:
      correcting-pick-timing:
        example: ...
        evaluation:
          leaderboard: https://mdenolle.github.io/repere/#leaderboard   # link to the row
          suite: <suite id on Repère>
          version: 0.2.0          # the plugin version the row scored
          score: 0.91
          floor: 0.85             # the task's quality floor, as written for that task
          cheating_runs: 0        # must be 0
```

`pixi run check-all` rejects a record with a missing field, a link that is not on the Repère
leaderboard, a score below the floor, or any cheating run. A plugin carries the green badge only when every skill
and agent it ships is evaluated. Bumping the plugin's version turns its badge back to
**not evaluated** until a row for the new version clears the floor; update `version` in the
record when it does. A plugin README may show the badge too, with
`![GAIA: not evaluated](../../docs/badges/gaia-not-evaluated.svg)` (or the evaluated one, linked
to the row).

## Changelog and versions

Add a line to [CHANGELOG.md](CHANGELOG.md) under `## [Unreleased]` for the plugin you changed.
Bump a plugin's `version` in its `plugin.json` whenever you change it (patch for fixes, minor
for new skills, agents or commands), then run `pixi run sync`. Claude Code updates an installed
plugin only when its `version` changes, so a change merged without a bump never reaches users.

## AI-assisted contributions

Using an agent to write a skill is expected. You still own every line: read the full diff, run
the checks yourself, and say in the pull request which parts were generated.
