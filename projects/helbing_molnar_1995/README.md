# Helbing–Molnár social-force model (1995)

This project asks a narrow question: can a small, inspectable implementation of
the published equations reproduce the paper's lane formation and alternating
doorway flow qualitatively?

- Primary source: Dirk Helbing and Péter Molnár, “Social force model for
  pedestrian dynamics,” *Physical Review E* 51, 4282–4286 (1995),
  <https://doi.org/10.1103/PhysRevE.51.4282>.
- Free manuscript: arXiv:cond-mat/9805244v1 (posted 1998),
  <https://arxiv.org/abs/cond-mat/9805244>.
- Original project brief: [REPLICATION_PLAN.md](REPLICATION_PLAN.md).
- Added modeling choices: [ASSUMPTIONS.md](ASSUMPTIONS.md).
- Current findings and open work: [STATUS.md](STATUS.md).
- Historical source audit: [HISTORICAL_NOTES.md](HISTORICAL_NOTES.md).
- Forward citation-chain review: [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md).
- Project synthesis: [TAKEAWAYS.md](TAKEAWAYS.md).
- Preregistered data check: [EMPIRICAL_PLAN.md](EMPIRICAL_PLAN.md).
- Compact derived results: [results/](results/README.md).
- Accessible figure descriptions: [FIGURE_GUIDE.md](FIGURE_GUIDE.md).
- Blinded human-review protocol: [MANUAL_REVIEW.md](MANUAL_REVIEW.md).

## Run it

From the repository root after installing the package:

```bash
social-physics audit
social-physics explain
social-physics run projects/helbing_molnar_1995/configs/paper_lane.json
social-physics run projects/helbing_molnar_1995/configs/paper_door.json
social-physics lane-sweep projects/helbing_molnar_1995/configs/lane_sweep.json
social-physics validate-lanes
social-physics lane-sweep projects/helbing_molnar_1995/configs/lane_protocol_study.json
social-physics lane-sweep projects/helbing_molnar_1995/configs/lane_timestep_study.json
social-physics door-sweep projects/helbing_molnar_1995/configs/door_sweep.json
```

The `audit` command runs analytic, symmetry, invariance, gradient, force-decay,
and timestep checks. `explain` saves the raw grids and four equation-level
teaching figures. `validate-lanes` benchmarks both estimators on known synthetic
scenes. Simulation and sensitivity commands preserve raw child runs before
summarizing them.

The optional empirical command and data acquisition instructions are in
[`data/README.md`](data/README.md). Raw participant data are not committed.

## Reading the implementation

Start with [`model.py`](../../src/social_physics/social_force_1995/model.py),
which follows the paper's equation order. Then read `simulate.py`, followed by
`experiments.py` and `plots.py`. Shared display conventions and figure metadata
live in [`visualization.py`](../../src/social_physics/visualization.py).

## Claim boundary

This is a qualitative and numerical replication, not an exact reconstruction.
The included later-data check finds that the untouched parameters do not beat a
constant-velocity baseline at a 1/16-second horizon. That narrow negative result
is not a general verdict on social-force models. The source still omits too many
simulation details for exact historical output.
