---
name: assessing-depth-reliability
description: >-
  Decides which hypocentre depths of a located or relocated catalog may be
  interpreted: above-surface and no-clamp checks, a velocity-model audit
  (nodes equal to the start model, unresolved nodes, start model suited to
  each tectonic setting), a model-swap relocation, a nearest-station jackknife,
  the trend of depth with nearest-station distance, and paired offsets against
  independent catalogs. Writes a verdict per unit. Use when a depth-based
  claim is planned (base of seismicity, depth against an isotherm or a slab,
  depth migration), when events sit above the surface, or when the user asks
  "can I trust these depths" or "are these depths model-controlled".
metadata:
  status: "unevaluated draft"
---

# Assessing depth reliability

> **Status: unevaluated draft.** This skill has not been tested against reference results or by
> an independent scientist, and its rules come from a single project. The first time you use it in
> a session, tell the user that, in one sentence. In any report built with it, say that the method
> came from an unevaluated draft skill and that the numbers need the scientist's own check.

Depth is model-controlled until proven otherwise. An event with one station within a few
kilometres and the rest tens of kilometres away trades depth against the velocity model beneath
it. Where the data do not resolve that model, the model equals its starting model, so the depths
inherit whatever the starting model got wrong. Formal depth errors exclude this model error and
cannot certify a depth. The costliest failure behind this skill was a starting model with no
oceanic mantle under an offshore network: the inversion left those nodes at the start values and
the offshore depths followed them.

## When to use

- Before any statement that rests on depth: a base of seismicity, depth against an isotherm or a
  slab surface, depth migration, a dipping structure, a depth-dependent b-value.
- After every relocation run, as the gate of the relocation stage of the `analyzing-swarm-drivers`
  skill (that skill's leave-one-station-out and alternative-model rules are the minimum; this is
  the full procedure).
- When a catalog has events above the solid surface, or depths that differ from an independent
  catalog.
- Not for epicentral questions alone, and not for building the velocity model itself.

## Inputs

| Input | Needed for | If missing |
|---|---|---|
| Catalog with event id, time, lat, lon, depth, depth datum, and the depth exactly as the locator wrote it (`raw_depth`) | every step | No raw depth: the no-clamp check cannot run; report `error` for it |
| Nearest-station epicentral distance per event (`dist_min`), formal depth error, quality tier | steps 4 and 5 | Compute `dist_min` from picks and stations |
| Picks with uncertainties and the station table with elevations, for a sample of events per unit | steps 3 and 4 | Steps 3 and 4 cannot run; say so |
| Velocity model with its starting model and a resolution measure (or ensemble coverage) | step 2 | Ask for them. Without the start model, nodes equal to the start cannot be found |
| Solid-surface grid (topography and bathymetry) | step 1 | Ask. Do not use a coarser grid than the locator used without saying so |
| Independent catalogs of the same events, with their depth datums | step 6 | Skip step 6 and say so |
| Tectonic units of the region (oceanic plate, ridge axis, transform, slab, forearc, arc, continental crust, plateau) | steps 2, 5, verdict | Use the region configuration from the `setting-up-a-study-region` skill |

Know every catalog's depth datum (below sea level, or below the local surface). If the
documentation does not state it, carry both readings through every step.

## Workflow

Run in this order. Keep every output table in the run directory. A step that cannot run reports
`error` with the reason, never `pass`.

1. **Integrity first: above-surface and no-clamp.** Sample the solid surface at each epicentre by
   bilinear interpolation, never nearest node: a coarse nearest-node lookup is a known way to put
   events above the surface. Flag every event above the surface. Then compare `raw_depth` with the
   catalog depth after the documented frame transform (for example from below-surface to
   below-sea-level); any other difference is a clamp. Either failure blocks the rest of the
   procedure. Trace the computation: depth datum, surface grid and how the locator samples it,
   station elevations, frame transforms. Never clamp, move or delete an event to make the check
   pass. Keep the rows, flag them, fix the cause, relocate.
2. **Model audit.** Map where the model equals its starting model (within a tolerance) and where
   the resolution is below the study's threshold, and count how many hypocentres sit on such
   nodes, per unit. Then check the starting model column by column against the tectonic setting:
   offshore oceanic units need oceanic crust over a Moho and mantle velocities; no crustal Vp/Vs
   relation below the Moho. The source project tested oceanic mantle Vp against about 7.8 to
   8.1 km/s and a Moho about 6 to 7 km below the seafloor; treat these as a sanity range for
   normal oceanic lithosphere, not a rule for plateaus or ridge axes. A start model unsuited to a
   setting makes the depths there not interpretable even when the later tests pass.
3. **Model-swap test.** For representative events of each unit, locate the same picks in the
   current model column and in a reference column suited to the unit's setting (a published
   profile, cited). A large depth change at equal misfit means the depths are model-controlled.
   Report the depth change and the misfit change per event, and the share of events that move.
4. **Nearest-station jackknife.** Relocate with the nearest station removed, and with near-only
   against far-only station sets where possible. A depth that moves when one station is dropped
   rests on that station.
5. **Station-distance trend and the model-controlled flag.** Plot and correlate depth (or depth
   minus a reference depth) against nearest-station distance, per unit and per quality tier (rank
   correlation). A trend means depth is set by geometry, not by the Earth. Flag as
   model-controlled every event with no station within about 1.5 focal depths, and leave those
   depths out of every interpretation.
6. **Independent catalogs.** Pair events with each independent catalog, convert both to one
   datum, and examine the depth offsets by nearest-station distance class and by tier. Test
   whether the offsets are one population or two. Never apply one offset to a bimodal population;
   report offsets per class.
7. **Verdict per unit.** Write the table below and a short note naming the root cause wherever
   depths are not interpretable.

The swap test has a known blind spot. With many clean far picks the misfit itself rejects a wrong
mantle velocity, so the swap test passes while the depths are still biased by a wrong starting
model. Only the start-model audit of step 2 catches that case. Run both, always.

## Deliverable

`depth_reliability.csv`, one row per tectonic unit (and per tier when tiers differ):

| Column | Meaning |
|---|---|
| `unit`, `tier`, `n` | the population |
| `share_on_start_or_unresolved_nodes` | step 2 |
| `start_model_suited` | yes, no, or unknown, with the reason in the note |
| `swap_dz_median_km`, `swap_share_moved` | step 3 |
| `jackknife_dz_range_km` | step 4 |
| `station_trend_rho`, `station_trend_p` | step 5 |
| `share_model_controlled` | step 5 flag |
| `offset_by_distance_class` | step 6, or `not run` |
| `verdict` | `interpretable`, `not interpretable`, or `needs model fix` |

Depths are interpretable for a unit only if all of these hold: no event above the surface and no
clamp; hypocentres on resolved nodes that differ from the start; a start model suited to the
setting; a small swap-test change; a small jackknife range; no station-distance trend. The
thresholds for "small" come from the study's own synthetic tests on its own network, written
down before the checks are run (the `preregistering-hypothesis-tests` skill). Thresholds from
another study do not transfer.

## Values the source tools used as defaults

These are the defaults of the tools this skill was distilled from. They are starting points to
justify or replace for your network, not settings to copy.

| Check | Default in the source tools |
|---|---|
| Above-surface tolerance | 0.1 km |
| Model-controlled flag | nearest station farther than 1.5 focal depths |
| Share of model-controlled events per unit that triggers a warning | 20% |
| Station-distance trend | fail at absolute Spearman rho above 0.3 with p below 0.01, at least 30 events |
| Swap test | depth change above 3 km at a misfit change within 0.02 s or 10%; any such event fails |
| Bimodal offsets | distance classes split at 15 and 30 km; two-component mixture preferred by BIC difference above 10 and class medians more than 3 km apart |

## Conventions

- Depth in km, positive down. Name the datum on every column and every plot axis.
- Keep `raw_depth` beside every transformed depth so a clamp can be detected later.
- Formal errors are not depth uncertainty. Report depth uncertainty also from relocations in
  several plausible models.
- Interpret only inside the model's resolution, at the resolved scale.
- Judge any station-term or relocation recipe on absolute references (independent catalogs,
  events of known depth) as well as relative fit. Track the median depth shift per iteration:
  station terms can trade against depth.
- Wrap external locators (NonLinLoc, HypoDD, GrowClust and others) by calling the user's installed
  binaries. Record their versions and checksums. Never copy licence-restricted source or binaries
  into the project, a commit or a data deposit.

## Verification

- Every step has an output table or an explicit `error` or `not run` line. Count them.
- Re-derive one unit's verdict from the output tables with your own short script.
- If any unit is `not interpretable`, the depth-based claim is withdrawn or restated for the
  interpretable units only. Say which.
- Have the verdict audited with the `auditing-sequence-analyses` skill before a depth claim
  reaches the scientist.

The source tools (the `depth`, `model` and `locate1d` modules of `seismo-agents`) are not bundled:
they need a full Python stack and a project-specific configuration. Write the steps above as
tested scripts in the study, each with a test on synthetic data where the answer is known.
