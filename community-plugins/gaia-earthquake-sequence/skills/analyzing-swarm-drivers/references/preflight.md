# Preflight for a new region

Run this before any analysis. Its product is a one-page feasibility report that the scientist
accepts or narrows. Write the region configuration first (`region.yaml`); no script names a place.

## What to report

| Question | Measure | Stage it decides |
|---|---|---|
| Is there a sequence to study? | Event count in the window; completeness magnitude; rate against the background of other years | 1 |
| Can it be relocated? | Stations with both P and S picks within a few source depths; azimuthal gap; waveform availability per station | 2, 3, 4 |
| Can source parameters be measured? | Sampling rate against the corner frequencies expected for the magnitude range | 5 |
| Can mechanisms be constrained? | Takeoff-angle coverage; number of stations with clear polarities or S/P ratios | 6 |
| Can medium properties be measured? | Event pairs per candidate volume and stations with both phases | 7 |
| Which drivers can be tested? | Which series exist (rain gauges, reservoir levels, geodetic stations), their distance, their gaps | 8 |
| Is there prior work? | A literature check of the sequence and its region | 9 |

Ask the scientist before any download above 1 GB, and say how many station-days it covers.

## Rules

- Some stages will be refused. Say which and why. An in-situ Vp/Vs of one patch needs on the order
  of ten stations with both phases and tens of event pairs; a region without that skips stage 7.
- Every threshold of an earlier study (resolution, relocation error, uncertainty of a ratio) came
  from synthetic tests on its network. None transfers. Each is recomputed in stage 3.
- List candidate drivers from the setting of the new region, with the data source of each. Do not
  copy the list of an earlier study.
- Driver data vary most between regions. Give each series its own ingest step with the source and
  a gap report.
- Check what is already published on the sequence before promising novelty.

## What stays fixed between regions

Stage order and gates, the rubric and the trap list, the record formats, and the tested kernels
(crack stress field, rate-and-state response, effective medium, in-situ Vp/Vs estimator) with
their tests.
