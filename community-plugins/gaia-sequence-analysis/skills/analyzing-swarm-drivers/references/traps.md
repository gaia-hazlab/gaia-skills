# Traps: what goes wrong in a sequence study, and the check that catches it

> This file is kept identical in the `analyzing-swarm-drivers` and `auditing-sequence-analyses`
> skills, because each skill must be self-contained. Change both copies together.

Each row is an error that was made in a real swarm study and found by an external code audit, by
the lead scientist, or by a later self-check. The site and its results are left out; the checks
are what transfers. Use the check, not the story.

## Calculation

| Trap | What happens | Check |
|---|---|---|
| Crack as point sources | A finite rupture built from a grid of point double couples with a distance floor gives a shear stress at the rupture center of the wrong sign and several stress drops in size. Every transfer result that follows is wrong. | The interior of a uniform-stress-drop crack must return −1.00 stress drops. Two independent formulations must agree. Closed form outside the crack. |
| Point receivers in the near field | When step-overs are smaller than the source radius, the stress change reverses sign over tens of meters. | Average over the receiver rupture. Repeat with location errors of several sizes and report where the result is lost. |
| A sum called a bound | A partial sum over neighbors is presented as an upper bound on reloading. It is not one. | Call something a bound only if you can state the inequality. |
| Missing term in a radiation bound | An S/P limit for a tensile source leaves out SH and uses one Vp/Vs. | Derive the limit for the quantity actually measured (vector S amplitude). Let it depend on source Vp/Vs; it diverges at √2. Count measured and censored ratios separately. |
| Solver errors in rate-and-state | Background rate counted twice; negative rates; integration unstable near zero stressing. | Exact per-step update in log space. Tests: steady state, step response against the analytic solution, positivity. |
| Sheet ordering in anisotropic media | Sorting S waves by velocity puts kinks on the slowness sheets; a coarse direction grid adds noise at the level of the effect being sought. | Separate S sheets by polarization when a symmetry axis exists. Test that the group velocity points along the ray and that the output is smooth in the scanned parameter. |
| Sign conventions | Two stress formulations have opposite global sign (Burgers-vector convention). | Compare formulations on a case with a known sign before comparing magnitudes. |

## Uncertainty and resolution

| Trap | What happens | Check |
|---|---|---|
| Bootstrap as the uncertainty | A bootstrap of an in-situ Vp/Vs gives about half the scatter of an end-to-end synthetic; the bootstrap interval covers the truth well under half the time. | End-to-end synthetic with correlated errors through relocation, selection and estimator. Report its scatter. |
| "No model enters" | An estimator uses no travel-time model, but its event selection uses relocated positions from a uniform model. | Trace every input of an estimator back to its assumptions before writing such a sentence. |
| Resolution from grid spacing | A resolution of a few hundred meters is claimed from the sampling; a body of that size is barely recovered in a synthetic. | Recovery test with bodies of several sizes. Resolution is the size recovered at about 90%. |
| Relocation error from the bootstrap | Errors of a few meters are claimed; synthetic errors are ten times larger, set by the velocity model. | Same end-to-end test; propagate into anything that uses relative positions. |
| Ranking inside the noise | One pore fluid is ranked over another from a difference of half a standard deviation. | Compare the difference with the uncertainty before ranking alternatives. |

## Hypothesis testing

| Trap | What happens | Check |
|---|---|---|
| Wrong geometry in the test | Mechanisms are tested against the trend of the catalog positions; the relocated segments strike in a different direction. Both stated results are wrong. | Every geometric test names the geometry file it used. Use the relocated planes. |
| No chance baseline | "Most solutions have a plane along X" means nothing without the share over the whole search grid. | Report the grid (or shuffled) share beside every match fraction. |
| "Not resolved" hiding information | Mechanisms are labeled unresolved, while the type of faulting is shared by nearly all acceptable solutions and only the plane is free. | For every inverse result, list what all acceptable solutions share. |
| One season | Rate correlates with a modeled pressure rate. So does a simple rainfall sum, and a wetter earlier season was quiet. | Simple predictor, other years, and the history of the source before claiming a driver. |
| Initial state as a result | Resetting a state variable on a chosen date makes the model fit, and this is written as evidence for a change in the Earth. | Label it an initial-state experiment. Run from the start of the record and with a spin-up, and report both. |
| Inferring effective stress from Aσ | A small Aσ is read as near-lithostatic pore pressure, which the measured stress drops rule out. | Check any inferred state against the other measured quantities it implies. |

## Confounds

| Trap | What happens | Check |
|---|---|---|
| Time against space | A medium property is low for a short period in a volume that has most of its events in that period, so "change in time" and "body in space" both fit. | Enlarge the volume within the resolution and compare periods; use pairs that span periods; then say where the events of each period lie and state the limit that remains. |
| Interpretation before contradiction check | A permanent cause (a lithology) is written into the paper for an anomaly that turns out to be transient. | List what else the explanation predicts and check it before writing. |
| Source against medium | An anomalous ratio in a patch could be a different source type. | Compare a source observable (S/P ratio) inside and outside at the same stations. |
| Station against source | A near-surface change after rain could mimic a source change. | Differential S–P drift on near-collocated pairs per station. |
| Catalog artifacts | Magnitudes computed on the wrong ground-motion quantity; imputed magnitudes mixed with measured; a regression slope read as explaining b. | Recompute from waveforms; flag imputed values; repeat b and Mc on measured-only data; give Shi–Bolt and bootstrap errors. |

## Process

| Trap | What happens | Check |
|---|---|---|
| Telling the scientist before checking | A summary is sent, approved, then found wrong. | Run the check that could overturn a statement before sending the statement. |
| Stale cross-references | Tables and figures renumbered by hand across several document generators. | One pass over all of them, then count captions in the exported document. |
| Acting on shared interactive state | A script that exports "the active document" acts on whatever the user has open. | Address every file by path or name. |
| Lost runs | A laptop sleeps during a long run. | Keep the machine awake for long jobs; write outputs incrementally. |
| State kept in the conversation | A long session is summarized and a decision is lost or misremembered. | Write the decision log and the claims ledger as you go. |
