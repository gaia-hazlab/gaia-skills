# Methods: validation gate and limits to state

One row per analysis. The gate must pass before any number from that analysis is reported. The
limits are stated beside the result, not in a separate section. Run every step through the
study's runner and step list so that each output has a script behind it.

| Analysis | Gate before any number is reported | Limits to state with the result |
|---|---|---|
| Magnitudes, completeness, b-value | Wood–Anderson response applied to the right ground-motion quantity; unshifted comparison with the agency; imputed values flagged | Mc from the pooled distribution; b with Shi–Bolt and bootstrap errors; sensitivity to measured-only magnitudes |
| Relocation | One station left out at a time; alternative Vp/Vs and partner counts | Relative errors from the end-to-end synthetic, not the bootstrap |
| Structures (fitted planes) | Stability with stations removed | Planes are fits; unassigned events counted |
| In-situ Vp/Vs | End-to-end test: bias, scatter, recovery of bodies of several sizes, contrasts where no structure was put in | Uncertainty from the end-to-end scatter; resolution from recovery; time against space |
| Crack or effective-medium models | Sphere and thin-crack limits against closed forms, a second formulation (for example Hudson), Gassmann for the fluid, host returned with no cracks, group velocity along the ray, smoothness of every scan | Range of crack density where the scheme is valid; fluid-communication end members; which S wave is observed; the implied change of each velocity, tested or not |
| Source parameters | Corner frequencies only where resolved below Nyquist | Stress drops of small events are assumed, not measured; keep them distinct |
| Repeaters | Separation against source radius | Radius depends on the assumed stress drop |
| Focal mechanisms | Acceptable solution sets saved; tested against relocated planes with the whole-grid share as baseline | Type of faulting against choice of plane; takeoff-angle coverage |
| Pure-opening (tensile) test | SH term included; Vp/Vs per population with its uncertainty | Bounds one end member only; says nothing on mixed sources |
| Stress transfer between ruptures | Crack kernel tests (interior value, two formulations, closed form outside); the driver exits unless the record says passed | One stress drop for all events; every admissible slip sense; near field, so location error decides; full space |
| Repeater stress budget | Uses the validated crack field | Stress drops of the repeaters assumed |
| Pressure diffusion; rate against pressure and pressure rate | Rate-and-state solver tests (steady state, step response, positivity); both initializations run | A simple predictor may do as well; other seasons; diffusion to depth not demonstrated by a correlation |
| Migration front and buoyancy | Square-root and linear fits both reported | The shape of a front does not identify diffusion; fluid densities at source conditions, cited |
| Strain orientation | Station count per radius | Regional orientation, not the strain at the source |

## Order that avoids rework

Catalog and magnitudes, relocation, end-to-end synthetic (it sets every later uncertainty),
structures, source parameters and repeaters, mechanisms against the relocated planes, medium
properties, then drivers, then models.

## Writing a new kernel or estimator

1. Write the test file first: one closed form, one limiting case, one independent formulation,
   and one test that could fail on numerics.
2. Write the kernel. Have the test script record its results to JSON with a `passed` flag.
3. Make the driver read that flag and stop without it.
4. Add both to the step list, tests before driver.
5. Keep a dated copy of the outputs you replace.

## Documents

Edit the generators of a document, never its exports. Check the export by searching it for
caption order, leftover markup and names that should not appear.
