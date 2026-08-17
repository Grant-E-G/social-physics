# Status, issues, and TODO

## Completed in this repository

- Literal implementations of desired direction and relaxation (Eqs. 1–2),
  elliptical pedestrian repulsion (Eqs. 3–4), wall repulsion (Eq. 5), perception
  weighting (Eqs. 7–8), force summation and preferred-velocity evolution
  (Eqs. 9–10), speed limiting (Eqs. 11–12), and exponential potentials (Eq. 13).
- Deterministic equation, symmetry, translation, rotation, gradient, analytic
  relaxation, force-decay, and timestep-convergence audits.
- Seeded lane and doorway experiments with manifests, raw trajectory/force CSVs,
  metric CSVs, and re-plottable figures.
- Equation-explainer datasets/figures and a reusable plotting style/provenance
  module.
- A multi-width/multi-seed lane sweep with uncertainty and the published linear
  relation shown only as a reference.
- A second kernel-profile lane estimator, a 240-scene known-truth benchmark,
  protocol and timestep studies, and a 30-run doorway sensitivity sweep.
- A preregistered check against 13 CC BY 4.0 Jülich bidirectional-corridor runs,
  including held-out comparison with a constant-velocity baseline.
- A forward citation-chain literature review covering contact, calibration,
  anticipation, numerical stability, empirical challenges, and current
  benchmarking work, with all cited links checked.

## Issues discovered

1. **The project year was mislabeled.** The journal paper is from 1995; 1998 is
   the arXiv posting date. Paths now use 1995 and retain a note explaining the
   provenance.
2. **The source is not an executable protocol.** Integration, initialization,
   arrivals, and the doorway geometry are absent. Exact figure reproduction is
   not supportable without additional historical material or author code.
3. **Attraction cannot be made literal.** Eq. (6) defines a gradient of an
   unspecified potential. The published simulations omit it, so inventing a
   potential would reduce auditability.
4. **“Lane count” is not operationalized in the paper.** The included estimator
   is transparent but must be tested against visual inspection and alternatives.
5. **The original model has no body/contact constraint.** Point agents can
   overlap or cross a thin wall under numerical stress. Diagnostics report close
   approaches; this should not be silently repaired with a later contact model.
6. **Qualitative output is seed/protocol sensitive.** One attractive picture is
   insufficient. Use the sweep and convergence outputs before making claims.
7. **A correct-looking lane count can coexist with weak organization.** The
   kernel count follows the paper's width relation surprisingly closely, while
   mean kernel order stays near `0.25`; count must not be reported alone.
8. **The untouched model loses to a trivial short-horizon baseline.** On the
   held-out empirical runs, one-frame error is `0.02053 m` for the paper
   parameters versus `0.00515 m` for constant velocity. The small grid fit
   improves the model to `0.01416 m` but remains substantially worse.

## Initial diagnostic runs (2026-08-17)

- All repository tests, strict type checking, linting, and nine standalone
  equation/numerical audit checks passed. The moving-ellipse force gradient
  differed from a central finite difference by about `1.24e-10`; relaxation-only
  Euler error decreased at `dt = 0.04, 0.02, 0.01 s`.
- The 60 s, seed-42, random-reentry lane run remained visibly mixed. Its final
  transverse-bin order was `0.66` (where 1 means locally single-direction), and
  the minimum sampled pair distance was `0.040 m`. This run does **not** support
  a claim that lane formation was reproduced.
- The short three-seed width sweep produced estimator means well above the
  paper's line while local order remained roughly `0.39-0.64`. The current lane
  estimator is counting noisy sign changes, not yet a validated physical lane
  statistic; the apparent linear increase should not be interpreted as a
  successful Figure 3 reproduction.
- The 30 s, seed-42 doorway run produced nine valid aperture crossings and
  changed signed flow direction repeatedly. It also contained one sampled
  apparent barrier crossing, a minimum pair distance of `0.0077 m`, and a
  minimum wall distance of `0.014 m`. Alternation is qualitatively present, but
  the physical/numerical artifacts make the run unsuitable as a clean result.

Generated outputs are intentionally ignored by Git. Re-run the documented
commands to reproduce these diagnostics on the current code.

## Expanded validation studies (2026-08-17)

- On 240 jittered synthetic scenes with 5% direction-label noise, the kernel
  estimator recovered every known count from one through six lanes. The bin
  estimator's exact accuracy ranged from 92.5% to 100%. This is construct
  validation, not a substitute for human judgments on ambiguous crowd images.
- In the five-seed, 60 s random-reentry sweep, mean kernel counts were `2.19`,
  `3.13`, `3.57`, and `4.46` at widths `4`, `6`, `8`, and `10 m`, compared with
  paper-reference values `2.03`, `2.75`, `3.47`, and `4.19`. Mean kernel order
  was only `0.25-0.27`, and 13 of 20 runs had sampled gaps below `0.1 m`.
- At `10 m`, random reentry and periodic boundaries gave mean kernel counts
  `4.46` and `4.03`, with weak mean order `0.265` and `0.298`. The qualitative
  conclusion does not depend on the tested boundary protocol.
- Across `dt=0.02`, `0.01`, and `0.005 s`, three-seed mean kernel counts were
  `3.96`, `4.33`, and `4.23`; seed variability was larger than the difference
  between the two finer steps. No monotone convergence of the qualitative
  statistic was demonstrated.
- The 30-run door sweep found that width raises throughput and switch count.
  With 24 agents per direction, barrier artifacts occurred in 3/5 seeds at
  `1.0 m`, 2/5 at `1.4 m`, and 0/5 at `1.8 m`. Minimum pedestrian gaps remained
  as low as `0.0117-0.0253 m` across those conditions.
- The Jülich runs had mean empirical kernel order `0.438` across runs, compared
  with roughly `0.25` in the main simulation sweep. At a held-out 1/16-second
  horizon, constant velocity was best; fitting `tau`, `V0`, and `sigma` on the
  declared small grid did not close the gap.

## Next work

- [x] Run the supplied five-seed lane sweep for 60 s and a separate
  `dt`, `dt/2`, `dt/4` study; commit compact summaries instead of trajectories.
- [x] Add and benchmark independent bin and kernel-profile lane estimators on
  randomized scenes with known truth.
- [ ] Obtain blinded human counts for ambiguous simulated and empirical frames;
  the packet design, reviewer prompt, analysis rules, and response template are
  ready in `MANUAL_REVIEW.md`, but independent judgments are still required.
- [x] Add an explicit random end-reentry lane protocol matching the source's
  stated random entry positions as closely as its underspecification allows.
- [x] Compare random reentry against the available periodic sensitivity option
  across the same seeds and durations.
- [x] Sweep doorway width, holding-area population, and five seeds; report
  switching distributions and artifact frequency rather than a selected seed.
- [x] Quantify minimum pedestrian and wall distances for every main run and mark
  runs with overlaps as numerically/physically suspect.
- [x] Audit the original and two contemporaneous primary manuscripts for missing
  protocol details; record what they add and what remains unavailable.
- [x] Add an openly licensed trajectory dataset workflow, preregister metrics,
  and compare untouched paper parameters with a fitted model and a
  constant-velocity baseline on held-out runs.
- [ ] Extend empirical prediction beyond one frame with entry/exit handling and
  calibrate latent desired velocity without using future track direction.
- [ ] Add a declared contact/collision variant as a separate model, not a silent
  repair of the 1995 equations, and test whether artifacts disappear.
- [x] Add reusable accessible descriptions for every current figure type.
