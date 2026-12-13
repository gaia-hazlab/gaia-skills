# gaia-skills

[![Validate Plugins](https://github.com/gaia-hazlab/gaia-skills/actions/workflows/validate-plugins.yml/badge.svg?branch=main)](https://github.com/gaia-hazlab/gaia-skills/actions/workflows/validate-plugins.yml?query=branch%3Amain)
[![Pixi Badge](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/prefix-dev/pixi/main/assets/badge/v0.json)](https://pixi.sh)

Agent plugins for GAIA HazLab. Each plugin bundles **skills** (instructions an AI coding agent
loads when a request matches them), and may add **agents** (subagents that take a whole job and
report back) and **commands**. The aim is that the know-how each group member holds about their
data, codes and methods becomes something an agent can pick up and use correctly, and that
[Repère](https://mdenolle.github.io/repere/), the group's evaluation leaderboard, can show
whether it does.

The skills are written for Claude Code and use the open [Agent Skills](https://agentskills.io/)
format, so Codex, Cursor, GitHub Copilot, Grok Build and Meta Muse Code can load them too (see
[Works with](#works-with)). The layout and tooling follow
[uw-ssec/savvy](https://github.com/uw-ssec/savvy), the UW Scientific Software Engineering
Center's plugin collection.

> [!WARNING]
> **Work in development. These skills have not been evaluated. Treat them with caution.**
> No skill in this repository has yet been measured against reference results or tried end to
> end by a scientist other than its author. The one exception in progress is the
> `gaia-data-downloader` agent, which has golden tasks in
> [gaia-agentic-ai](https://github.com/gaia-hazlab/gaia-agentic-ai). Passing this repository's
> checks means a plugin loads and meets the format and security rules, not that an agent using
> it reaches correct results. Check every number, script and interpretation an agent produces
> before you rely on it. Skills, rules and file formats will change without notice.

## Evaluation badges

Every skill, agent and plugin in the [catalog](docs/catalog.md) carries one of two badges.

| Badge | Meaning |
| --- | --- |
| ![GAIA: evaluated](docs/badges/gaia-evaluated.svg) | A row on the [Repère leaderboard](https://mdenolle.github.io/repere/) scores this skill or agent, at its current version, at or above the quality floor of its task. The badge links to that row |
| ![GAIA: not evaluated](docs/badges/gaia-not-evaluated.svg) | No such row yet, or the row is for an older version. Work in development: check what it produces |

A plugin shows the green badge only when all its skills and agents do. A version bump turns the
badge back to "not evaluated" until the new version is scored. The full rule is in
[CONTRIBUTING.md](CONTRIBUTING.md#evaluation-badges).

## Skills by domain

The [catalog](docs/catalog.md) groups plugins by these categories. It is generated from the
repository, so it is always current. The last column lists work that exists in other projects
and is meant to come here; none of it is in this repository yet. Private repositories are named
without a link.

| Category | In this repository | Coming from other projects |
| --- | --- | --- |
| Research practice | `gaia-core`: write and review skills and agents | Overleaf sync and LaTeX compilation (`gaia-overleaf-bridge`, in progress); general-purpose multi-agent research workflows (Denolle-Lab/gaia-multi-agent-harness, private) |
| Data I/O | `gaia-data-downloader`: hydroclimate download scripts | Data staging agent for [gaia-cli](https://github.com/gaia-hazlab/gaia-cli) |
| Seismology | `gaia-seismology`: correct phase-pick timing. `gaia-earthquake-sequence` (draft, not evaluated): earthquake swarm and sequence analysis | Seismic analyst agents from [cascadia_obs_ensemble](https://github.com/Denolle-Lab/cascadia_obs_ensemble) and AgentSeismo (jiuyal2/AgentSeismo, private); phase picking on DAS and broadband data (arose1234/denopick_dasbb_2026, private) |
| Geodesy and remote sensing | none yet | GNSS-IR soil moisture from the EarthScope cloud archive (gaia-hazlab/gnssir-earthscope-cloud, private); SAR and InSAR processing |
| Sensor networks | none yet | COSZO atlas, a geophysical sensor observatory atlas built by Maleen Kidewela; network atlases such as [rainier-seismic-atlas](https://github.com/Denolle-Lab/rainier-seismic-atlas) |
| Infrastructure | none yet | Serverless ambient-noise processing on AWS Lambda (noisepy/aws_lambda_noisepy, private); HPC and container workflows |
| Data assimilation | none yet | Wavefield assimilation ([da-instaseis](https://github.com/Denolle-Lab/da-instaseis)); ground-failure prediction ([da-seis-groundfailure](https://github.com/gaia-hazlab/da-seis-groundfailure)) |

## Works with

| Client | Skills | Agents | Commands | Tested on this repository |
| --- | --- | --- | --- | --- |
| Claude Code | yes | yes | yes | yes: CI runs `claude plugin validate --strict` on every plugin |
| Codex | yes | no | no | its marketplace file is generated and checked by CI; not run by hand |
| Cursor | yes | yes | yes | its marketplace file is generated and checked by CI; not run by hand |
| GitHub Copilot | yes | no | no | no |
| Grok Build | yes | yes | not documented | no; its documentation says it reads Claude Code plugins and skills unchanged |
| Meta Muse Code | reported | no | no | no; third-party listings say it reads `SKILL.md`, Meta has not documented it |

Install steps for each client are in the [user guide](docs/user-guide.md#other-assistants).
Write the method in a skill, not only in an agent, so that every client gets it.

## Install

In Claude Code:

```bash
claude plugin marketplace add gaia-hazlab/gaia-skills
claude plugin install gaia-core@gaia-skills
```

> [!IMPORTANT]
> Skills are instructions, not programs, but your agent acts on them: it may run commands, edit
> files and use the network within the permissions your client allows. Every plugin README lists
> what its skills may run. Read it before installing.

## Repository layout

```text
gaia-skills/
├── plugins/<plugin>/                 Core tier: cross-cutting GAIA tooling, maintained by the leads
├── community-plugins/<plugin>/       Community tier: each member's plugin for their domain
│   ├── plugin.json                   source manifest (name, version, description, license)
│   ├── README.md                     what it does, what it may run, maintainer, status
│   ├── skills/<skill>/SKILL.md       the method; references/ and scripts/ beside it
│   ├── agents/<agent>.md             optional subagents (Claude Code, Cursor, Grok Build)
│   ├── commands/<command>.md         optional slash commands
│   └── evaluation/                   optional: how the plugin's cases become Repère rows
├── docs/
│   ├── catalog.yml                   source: category, tier, maintainer, example prompt, evaluation record
│   ├── catalog.md                    generated catalog, grouped by category, with badges
│   ├── badges/                       the two GAIA badges
│   └── *.md                          user guide, contributor guide, adding an agent
├── .claude-plugin/marketplace.json   Claude Code marketplace (source for the plugin list)
├── .agents/plugins/marketplace.json  Codex marketplace (generated)
├── .cursor-plugin/marketplace.json   Cursor marketplace (generated)
└── .github/scripts/                  sync, checks, scaffolder and their tests
```

`pixi run sync` regenerates everything marked generated; `pixi run check-all` runs the same
checks as CI.

## Contribute

| You have | Do this | Guide |
| --- | --- | --- |
| A workflow you explain to new students | Turn it into a skill: `pixi run new-skill <plugin> <skill> --maintainer @you --category <domain>` | [Contributor guide](docs/contributor-guide.md#add-a-skill) |
| A job an agent should do in its own context | Add an agent that preloads your skill | [Adding an agent](docs/adding-an-agent.md) |
| Cases with known correct answers | Contribute them to Repère as a golden dataset on Hugging Face | [Contributor guide](docs/contributor-guide.md#get-your-skill-evaluated) |
| A Repère row that clears the floor for a skill | Add its evaluation record to `docs/catalog.yml`; the badge turns green | [CONTRIBUTING.md](CONTRIBUTING.md#evaluation-badges) |
| An idea you won't write yourself | Open an issue with the **New skill or agent idea** template | |

With the `gaia-core` plugin installed you can ask Claude Code "help me turn my notebook into a
gaia skill" and it will walk you through it.

## Documentation

| Guide | For |
| --- | --- |
| [User guide](docs/user-guide.md) | Installing and using GAIA plugins in each client, setting them up for a project, updating, troubleshooting |
| [Contributor guide](docs/contributor-guide.md) | Building a skill, getting it evaluated, the review process |
| [Adding an agent](docs/adding-an-agent.md) | Adding a subagent |
| [Skill catalog](docs/catalog.md) | Every plugin, skill, agent and command by category, with example requests and badges |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Rules the checks enforce, the badge rule and the security review checklist |

## Related repositories

- [Repère](https://github.com/mdenolle/repere): the evaluation framework and leaderboard that
  decides the badges. Golden datasets are contributed there.
- [gaia-agentic-ai](https://github.com/gaia-hazlab/gaia-agentic-ai): the GAIA agent project,
  golden tasks and evaluation design. Skills built here are what those agents run on.
- [uw-ssec/savvy](https://github.com/uw-ssec/savvy): general research-software plugins (pixi,
  testing, packaging, containers, Zarr). Install it alongside this marketplace rather than
  copying its skills here.

## License

MIT, see [LICENSE](LICENSE). A plugin may bundle a different license in its own `LICENSE` file
(for example `gaia-data-downloader` is BSD-3-Clause). The repository tooling in
`.github/scripts/` is adapted from savvy under BSD-3-Clause, see
[.github/scripts/LICENSE-savvy](.github/scripts/LICENSE-savvy).
