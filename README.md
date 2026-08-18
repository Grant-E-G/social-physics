# Social Physics, Reproduced

Small, auditable replications of models that connect individual behavior to
collective social patterns. This is a public learning repository: equations are
kept close to code, simulations save their raw data, and claims are separated
from assumptions.

The first project reproduces the qualitative pedestrian phenomena in Dirk
Helbing and Péter Molnár's *Social force model for pedestrian dynamics*
([Physical Review E, 1995](https://doi.org/10.1103/PhysRevE.51.4282),
[arXiv posting, 1998](https://arxiv.org/abs/cond-mat/9805244)).

## Repository map

```text
projects/                         reading paths, configs, and project outputs
  helbing_molnar_1995/            first replication
src/social_physics/               reusable Python package
  visualization.py               shared plotting style and provenance helpers
  social_force_1995/              literal model, simulator, metrics, and plots
tests/                            equation and numerical validation
notes/                            study plans and cross-project learning
```

Each future study should get a directory under `projects/` and a focused module
under `src/social_physics/` when it needs code. Shared tools belong directly in
`src/social_physics/` only after at least one project has a concrete use for
them.

The repository uses a bounded
[two-pass learning framework](notes/LEARNING_FRAMEWORK.md): first extract what a
project teaches about mathematical social physics, then ask what survives as a
more general lesson about social inquiry. The provisional
[reading-group plan](notes/mathematical_sociodynamics_study_plan.md) supplies a
direction, not an obligation to exhaust every citation chain.

## Quick start

Python 3.10 or newer is required.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
python -m pytest
social-physics audit
social-physics explain
social-physics run projects/helbing_molnar_1995/configs/paper_lane.json
social-physics validate-lanes
social-physics visualize projects/helbing_molnar_1995/outputs
```

Every run writes a timestamped directory below
`projects/helbing_molnar_1995/outputs/`. It contains a manifest, raw trajectory
and metric CSVs, an audit summary, and figures that can be regenerated with:

```bash
social-physics replot projects/helbing_molnar_1995/outputs/<run-directory>
```

To browse all saved runs, figures, manifests, and audit results—and replay any
saved trajectory as an interactive simulation—point the local viewer at an
output directory:

```bash
social-physics visualize projects/helbing_molnar_1995/outputs
```

The command opens a browser at `http://127.0.0.1:8000`. The viewer reads the
saved artifacts directly, also discovers runs nested inside parameter sweeps,
and does not upload data or require a separate frontend installation.

The default examples are intentionally modest enough for a laptop. The
configuration files expose duration, sampling, population, integration step,
and every non-paper geometry choice.

## What is and is not reproduced

The implementation follows Eqs. (1)–(5) and (7)–(13), uses the paper's reported
parameter values, and targets lane formation and alternating bottleneck flow.
The paper does not specify an integrator, numerical step, initial states,
arrival process, random seeds, stochastic term, exact doorway geometry, or a
functional form for attraction. Those choices are recorded in each manifest.

Accordingly, this repository claims a **qualitative replication using reported
parameters**, not pixel-identical reproduction of the published figures and
a deliberately limited empirical check against a later CC BY 4.0
bidirectional-corridor dataset, but not general validation of pedestrian
behavior. See the
[project assumptions](projects/helbing_molnar_1995/ASSUMPTIONS.md) and
[status/TODO](projects/helbing_molnar_1995/STATUS.md).

## Development

Code should favor direct, typed functions and visible mathematical quantities.
GitHub Actions checks Python 3.10 and 3.12. Format and check changes locally
with:

```bash
ruff format .
ruff check .
mypy src
pytest
```

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before adding a project. The code
is available under the [MIT License](LICENSE); paper text and figures are not
redistributed here.
