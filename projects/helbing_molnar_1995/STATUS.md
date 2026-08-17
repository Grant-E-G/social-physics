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

## Observed validation run (2026-08-17)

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

## Next work

- [ ] Run the supplied lane sweep at publication-quality duration and at
  `dt`, `dt/2`, and `dt/4`; commit a small summarized reference dataset rather
  than bulk trajectories.
- [ ] Compare at least two lane estimators (transverse-bin sign runs and a
  clustering/spatial-correlation method) against blinded manual counts.
- [x] Add an explicit random end-reentry lane protocol matching the source's
  stated random entry positions as closely as its underspecification allows.
- [ ] Compare random reentry against the available periodic sensitivity option
  across the same seeds and durations.
- [ ] Sweep doorway width, holding-area population, and initial placement; report
  switching distributions rather than a selected seed.
- [x] Quantify minimum pedestrian and wall distances for every main run and mark
  runs with overlaps as numerically/physically suspect.
- [ ] Locate historical implementation details or contemporaneous descriptions
  before claiming closer reproduction of Figures 2–5.
- [ ] Add an openly licensed trajectory dataset, preregister metrics, and compare
  untouched paper parameters with a fitted model and a constant-velocity
  baseline. That is the start of empirical validation, not part of this pass.
- [ ] Add accessible alt text/captions when figures are incorporated into a
  public article or site.
