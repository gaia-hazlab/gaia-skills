---
name: setting-up-a-study-region
description: >-
  Drafts a region configuration (region.yaml) for an earthquake sequence study
  from public sources: bounds, time window, networks, catalogs with their
  depth datums and licences, candidate velocity models, tectonic units,
  surfaces, slab and age grids, candidate driver series, and tools. Lists
  every choice the scientist must sign off and leaves the sign-off empty. Use
  when starting a sequence or swarm study in a new region, porting a study to
  another region, or when the user asks to "set up the region", "write the
  region config" or "which velocity model and catalogs should we use here".
metadata:
  status: "unevaluated draft"
---

# Setting up a study region

> **Status: unevaluated draft.** This skill has not been tested against reference results or by
> an independent scientist, and its rules come from a single project. The first time you use it in
> a session, tell the user that, in one sentence. In any report built with it, say that the method
> came from an unevaluated draft skill and that the choices need the scientist's own check.

Nothing about a place lives in code. Every fact about the region lives in one configuration file
that every script reads, and a person signs that file off before any production run. This skill
writes the draft and the list of choices to sign. The preflight of the `analyzing-swarm-drivers`
skill (what the data can support) reads this file; run this skill first, then the preflight.

## When to use

- A new region, a new deployment, or a change of catalog, velocity model or tectonic units.
- Porting a finished study to another region: start from an empty template, not from the old
  region's file.
- Not for choosing among the candidates. The skill lists them; the scientist chooses.

## Workflow

1. Copy [templates/region_template.yaml](templates/region_template.yaml) to
   `region.yaml` in the study repository (or `regions/<region_id>.yaml` when a project holds
   several). Point at data; never copy data into the repository.
2. Fill it from public sources. Record each source with its citation, DOI where one exists, and
   licence. The kinds of source the region needs:

   | Section | Typical public sources |
   |---|---|
   | Networks and stations | FDSN station services of the data centres that hold the networks; network DOIs |
   | Catalogs | the regional network catalog, ComCat, ISC, published local catalogs of the sequence |
   | Velocity models | published 1-D and 3-D models of the region; CRUST1.0 as a global fallback |
   | Slab and plate boundaries | Slab2 where a slab exists; a published plate-boundary model |
   | Surfaces | topography and bathymetry grids at a resolution at least as fine as the locator's |
   | Seafloor age, heat flow | a published age grid; heat-flow compilations |
   | Driver series | rain gauges, reservoir or well records, geodetic stations, tide models, with their gaps |

3. **Depth datum per catalog.** Read it from the catalog's documentation: below sea level or below
   the local surface. If the documentation does not say, write `unknown`; downstream steps then
   carry both readings.
4. **Tectonic units.** Give each unit a geometry and a type (oceanic plate, ridge axis, transform,
   slab, forearc, volcanic arc, continental crust, plateau, other). The type selects the reference
   velocity profile used later to audit the starting model and to fill unresolved nodes, so a
   wrong type poisons both. A thick oceanic plateau is not a normal oceanic plate; a ridge axis is
   hotter than a young plate. Flag settings that published reference profiles cover poorly.
5. **Velocity models.** List the candidates, each with its source and which parts of the region
   it resolves. Do not choose one silently. Check that a candidate's start model suits each unit
   (oceanic crust and mantle offshore). A known failure is picking a model built for another
   region.
6. **Local rules.** Region-specific exceptions (a quarry box, a volcano flag, a station with a
   known problem) go under `local_rules`, each with a reason and the decision-log entry that
   allowed it. Never into code.
7. **Tools.** List external codes with path, version, checksum and licence. Licence-restricted
   codes are bring-your-own: record where the user's copy is and its checksum; never copy them.
8. **Validate by reading.** No value still says `TO FILL`; every catalog has a datum and a
   licence; every point of the bounds falls in a unit (or a default unit exists); every unit has a
   type; every candidate model is named; every local rule has a reason. `TO DECIDE` is allowed
   only on choices that wait for the scientist.
9. **Write the sign-off list** (`region_signoff.md`): every choice that needs the scientist
   (start and final velocity model, the role of each catalog, unit boundaries and types, local
   rules, tools), with the alternatives and what each would change. Leave `signed_off: null`.

## Rules

- Only the scientist fills `signed_off`. An agent never writes it, even when asked to proceed.
- An unsigned configuration may be used for drafts and tests only. Every output made with it says
  so. Production runs (the relocation that feeds claims, the registered tests) wait for sign-off.
- A changed configuration needs a new sign-off. Record its checksum in each run's manifest.
- Use public sources only. Never contact data authors or station operators; list what you could
  not find and let the scientist decide.
- Never send the user's name, project or unpublished results to a search or data service.
- Ask before any download above 1 GB, and say how many station-days it covers.

## Verification

Deliver, and show the user:

| File | Holds |
|---|---|
| `region.yaml` | the draft, `signed_off: null` |
| `region_sources.csv` | every source: section, citation, DOI or URL of the official provider, licence, how it was verified |
| `region_signoff.md` | every choice that needs the scientist, with alternatives |

Before handing over, grep the draft for paths, names and values from any earlier study you have
seen in this session. A value carried over from another region is a transfer failure; remove it or
list it for sign-off with its origin.

The source project's validator and prior registry (`seismo region validate`, `seismo priors`) are
not bundled. Step 8 is the manual form of that validator.
