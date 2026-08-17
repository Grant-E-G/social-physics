# Auditable Replication Plan: Helbing & Molnár (1995) Social Force Model

> Bibliographic note: the peer-reviewed article was published in 1995. The
> freely available arXiv version was posted in 1998, which explains the original
> working title of this plan.

## Goal

This project is not primarily a feasibility study or a production simulator.

The goal is to **vibe-code a small, inspectable implementation of the 1998 social-force paper**, use it to make graphics and demonstrations for a discussion group, and produce enough auditable output that the results are credible enough for a technical blog post and self-education.

The standard should be:

> A technically literate reader should be able to inspect the equations, run the code, trace every plot back to a specific run, and distinguish implementation correctness from empirical model quality.

The project should optimize for **clarity, auditability, and educational value**, not extensibility.

---

## What the paper actually specifies

Implement the model as literally as possible from the paper, with equation numbers in comments.

Core ingredients:

- Desired-direction vector: Eq. (1)
- Relaxation toward desired velocity: Eq. (2)
- Pedestrian-pedestrian repulsion: Eqs. (3)-(4)
- Wall repulsion: Eq. (5)
- Attraction term: Eq. (6), optional for the initial replication because the paper's simulations omit attractive effects
- Direction-dependent perception weighting: Eqs. (7)-(8)
- Total social force: Eq. (9)
- Langevin-style preferred-velocity dynamics: Eq. (10)
- Realized velocity with maximum-speed cap: Eqs. (11)-(12)
- Exponential interaction potentials: Eq. (13)

Paper simulation parameters:

| Parameter | Paper value |
|---|---:|
| Mean desired speed | 1.34 m/s |
| SD desired speed | 0.26 m/s |
| Maximum speed | \(1.3 v^0_\alpha\) |
| \(V^0_{\alpha\beta}\) | 2.1 m²/s² |
| \(\sigma\) | 0.3 m |
| \(U^0_{\alpha B}\) | 10 m²/s² |
| \(R\) | 0.2 m |
| Look-ahead \(\Delta t\) in Eq. (4) | 2 s |
| Relaxation time \(\tau\) | 0.5 s |
| Effective sight angle \(2\phi\) | 200° |
| Rear influence \(c\) | 0.5 |
| Walkway width in lane demo | 10 m |

Important: the paper's \(\Delta t=2\) s in Eq. (4) is part of the **interaction geometry**, not necessarily the numerical integration timestep.

### Underspecified details

Do not silently invent these and later call the result an exact reproduction.

The paper does not fully specify, among other things:

- numerical integration method,
- numerical integration timestep,
- exact pedestrian arrival process at corridor ends,
- random seeds,
- exact initial conditions for the published figures,
- all boundary-handling details.

Therefore the correct claim is:

> "Replication of the published model and qualitative phenomena using the reported parameters."

Not:

> "Exact numerical reproduction of Figures 2-5."

Record every assumption we add.

---

# Recommended project scope

## Phase 1: equation-level implementation

Implement only enough machinery to evaluate the equations and evolve agents.

The first target is not a large crowd. It is a set of tiny deterministic cases where the expected behavior is obvious.

Required demonstrations:

1. One pedestrian with no neighbors relaxes toward the desired velocity.
2. Two stationary pedestrians repel one another.
3. Increasing their separation decreases the repulsive-force magnitude.
4. A pedestrian near a wall receives a force away from the wall.
5. A pedestrian behind another pedestrian is down-weighted according to Eq. (7).
6. The maximum-speed rule clips speed correctly.

These should be executable checks, not just pictures.

---

## Phase 2: visual explanation of the model

Before doing crowd simulations, create graphics that make the equations legible.

Recommended figures:

### A. Pairwise potential and force vs. distance

Plot both

- \(V(b)\)
- \(|F(b)|\)

for the paper parameters.

This makes the scale of the interaction visually obvious.

### B. Elliptical interaction geometry

For a fixed pedestrian velocity, show contours of \(b(\mathbf r_{\alpha\beta})\) and/or \(V[b(\mathbf r_{\alpha\beta})]\).

Overlay force arrows.

This is probably the best discussion-group figure because it explains what Eq. (4) is actually doing.

### C. Perception weighting

Plot the angular weight from Eq. (7):

- weight 1 inside the effective field of view,
- weight \(c=0.5\) outside it.

### D. Relaxation term

Show a single pedestrian whose actual velocity starts away from the desired velocity and exponentially relaxes toward it with \(\tau=0.5\) s.

This gives an intuitive interpretation of \(\tau\).

---

## Phase 3: reproduce the paper's qualitative phenomena

### Lane formation

Start with a bidirectional corridor.

Produce:

- animation or trajectory plot,
- snapshot analogous to Figure 2,
- lane-count estimate over time,
- lane count versus corridor width analogous to Figure 3,
- multiple random seeds with error bars.

The paper reports

\[
N(W) = 0.36\,m^{-1} W + 0.59.
\]

Do not merely draw the paper's line. Plot our simulated means and uncertainty, then optionally overlay the published relation as a reference.

### Alternating bottleneck flow

Create a narrow doorway with opposing groups.

Plot:

- pedestrian trajectories,
- signed flux through the door versus time,
- cumulative count by direction,
- snapshots showing direction changes.

A signed-flow time series is more informative than only recreating Figures 4-5.

---

# Auditability requirements

Every result should answer:

> Which code, parameters, random seed, data, and assumptions produced this figure?

## One-command run

Implemented as:

```bash
social-physics run projects/helbing_molnar_1995/configs/paper_lane.json
```

over notebook-only execution.

A notebook may be used for explanation, but **all model logic and result generation must live in normal Python files**.

Notebook cells should call functions; they should not contain an independent second implementation.

---

## Run manifest

Every run should create a directory such as:

```text
outputs/
  2026-08-13_lane_seed0042/
    manifest.json
    metrics.csv
    trajectories.csv
    audit.json
    figures/
      snapshot.png
      lane_count.png
      trajectories.png
```

`manifest.json` should contain at least:

```json
{
  "experiment": "lane_formation",
  "seed": 42,
  "integration_dt_s": 0.01,
  "duration_s": 60,
  "parameters": "...",
  "assumptions": "...",
  "git_commit": "...",
  "python_version": "...",
  "numpy_version": "..."
}
```

Do not make the manifest system sophisticated. A JSON dump is enough.

---

## Save raw simulation outputs

Never create a plot from ephemeral arrays and throw the arrays away.

For each important run, save at minimum:

```text
time
agent_id
x
y
vx
vy
desired_vx
desired_vy
```

For diagnostic runs, also save force decomposition:

```text
desired_force_x
desired_force_y
pedestrian_force_x
pedestrian_force_y
wall_force_x
wall_force_y
```

This lets us audit surprising plots without rerunning or guessing.

CSV is preferable initially because it is inspectable with a text editor. Switch to Parquet only if file size becomes annoying.

---

# Validation hierarchy

Keep four kinds of validation explicitly separate.

## Level 1: equation correctness

Question:

> Did we implement the paper's equations correctly?

Tests:

- direct hand-calculated cases,
- symmetry checks,
- finite-difference checks of gradients,
- limiting behavior.

This validates the implementation, not the paper.

---

## Level 2: numerical correctness

Question:

> Does the result depend materially on arbitrary numerical choices?

At least once for every important experiment, repeat with

\[
dt,\quad dt/2,\quad dt/4.
\]

Plot a convergence metric.

If the result changes dramatically, do not interpret the crowd behavior until the numerical issue is understood.

Also check that:

- no NaNs occur,
- speed clipping behaves as intended,
- agents do not explode to absurd velocities,
- forces remain finite for the chosen initial conditions.

---

## Level 3: qualitative paper reproduction

Question:

> Does the implementation produce the phenomena shown in the paper?

Examples:

- lane formation,
- approximate increase of lane count with corridor width,
- alternating doorway flow.

This validates that our implementation is in the same behavioral regime as the paper.

It still does **not** establish that the model fits real pedestrians.

---

## Level 4: empirical validation

Question:

> Does the model predict observed pedestrian trajectories?

This should be treated as a separate later experiment.

Possible outputs:

- observed vs. predicted trajectories,
- short-horizon position error,
- speed-distribution comparison,
- nearest-neighbor distance distribution,
- corridor flux,
- lane statistics.

Compare:

1. original 1998 parameters,
2. fitted parameters,
3. at least one deliberately simple baseline.

This is where discussion of model quality belongs.

---

# High-value implementation tests

These should exist before trusting any crowd plot.

## 1. Relaxation-only analytic solution

With no interactions and fixed desired velocity,

\[
\dot v = (v^0-v)/\tau.
\]

Compare the numerical solution against the analytic exponential relaxation.

This is an excellent integration sanity check.

## 2. Force decay

Evaluate pairwise force over a distance grid.

Verify that the magnitude decreases with separation for the exponential potential.

## 3. Symmetry

For the appropriate stationary symmetric two-agent case, swapping the agents should swap/reflect the resulting forces.

## 4. Translation invariance

Shift the entire scene by a constant vector.

Forces and relative trajectories should be unchanged after removing the same translation.

## 5. Rotation equivariance

Rotate a simple scene and desired directions by a fixed angle.

The resulting forces should rotate by the same angle.

## 6. Gradient check

For Eq. (3), compare the implemented force against a finite-difference approximation of

\[
-\nabla_{\mathbf r} V[b(\mathbf r)].
\]

This catches sign errors and mistakes in the chain rule.

## 7. Timestep convergence

Repeat a deterministic toy case at several integration timesteps and quantify final-position error.

---

# Minimize code bloat

The code should remain small enough to read nearly end-to-end.

## Strong recommendation

Use only:

- Python
- NumPy
- SciPy if optimization becomes necessary
- Matplotlib
- Pandas only for reading/writing tabular trajectory data

Avoid JAX, PyTorch, simulation frameworks, configuration libraries, experiment trackers, databases, web dashboards, and package architectures unless a concrete need appears.

---

## Implemented multi-project repository

```text
projects/helbing_molnar_1995/
  README.md
  REPLICATION_PLAN.md
  ASSUMPTIONS.md
  STATUS.md
  configs/
    paper_lane.json
    paper_door.json
  outputs/
src/social_physics/
  visualization.py
  social_force_1995/
    model.py
    simulate.py
    experiments.py
    metrics.py
    plots.py
    audit.py
    cli.py
tests/
```

This differs from the original single-project sketch so later replications can
share public-facing tooling without mixing their assumptions or outputs.

Target rough sizes:

- `model.py`: 150-250 lines
- `simulate.py`: 100-200 lines
- `experiments.py`: 100-200 lines
- `plots.py`: 100-200 lines
- `audit.py`: 100-200 lines
- `run.py`: less than 100 lines

These are ceilings, not quotas.

If the implementation becomes several thousand lines before empirical-data work, something has probably gone wrong.

---

## Keep the model literal

Prefer:

```python
def pedestrian_force(r_ab, v_b, e_b, params):
    # Eq. (4): elliptical semi-minor axis b
    ...
    # Eq. (3): -grad V
    ...
```

over generic abstractions such as:

```python
class GeneralInteractionPotentialFactory(...)
```

The paper is tiny. The code should look like the paper.

Put equation references in comments next to the implementation.

---

## Avoid premature abstraction

Do not create:

- generic agent frameworks,
- plugin systems,
- event buses,
- dependency-injection layers,
- abstract potential base classes,
- generalized N-dimensional physics engines.

Duplicate five transparent lines before inventing a framework to remove them.

A little duplication is cheaper than obscuring the equations.

---

## One parameter object

A small `dataclass` is enough:

```python
@dataclass
class Params:
    tau: float = 0.5
    V0: float = 2.1
    sigma: float = 0.3
    U0: float = 10.0
    R: float = 0.2
    lookahead: float = 2.0
    phi_deg: float = 100.0
    c: float = 0.5
```

Do not distribute constants throughout the source.

---

## Avoid hidden state

Functions should mostly accept arrays and parameters and return arrays.

Prefer:

```python
forces = compute_forces(state, params, geometry)
```

to objects whose state mutates invisibly across many methods.

This dramatically improves inspectability.

---

# Vibe-coding rules for the coding agent

Give the coding agent constraints like these:

1. Implement the paper literally before improving it.
2. Cite equation numbers in source comments.
3. Do not introduce a dependency unless it replaces substantial code.
4. No framework architecture.
5. No function should obscure the mathematical quantity it computes.
6. Keep model equations separate from visualization.
7. Every experiment must take an explicit random seed.
8. Every figure must be reproducible from saved data.
9. Never silently change a parameter from the paper.
10. Every non-paper assumption must be recorded in the run manifest.
11. Add a small deterministic audit test before adding a new crowd-level feature.
12. Prefer deleting code to creating abstraction.

A good agent prompt should explicitly say:

> Optimize for a reader auditing a scientific blog post, not for future software engineering extensibility.

---

# Recommended plots for the blog/discussion group

A compact set with high explanatory value:

1. **Interaction geometry:** contours of Eq. (4) around a moving pedestrian.
2. **Force field:** arrows showing \(-\nabla V\).
3. **Relaxation:** actual velocity converging to desired velocity.
4. **Lane formation:** trajectory plot or animation.
5. **Lane count vs. walkway width:** our simulation with seed-to-seed variability, plus the paper's reported relation.
6. **Doorway signed flux:** reveals oscillatory switching quantitatively.
7. **Timestep convergence:** demonstrates that the simulation result is numerical rather than accidental.
8. **Parameter sensitivity:** a small panel varying \(\sigma\), \(V_0\), or \(\tau\).
9. **If empirical data is added:** observed vs. predicted trajectories using the untouched 1998 parameters.

For a blog post, Figure 9 is probably the transition from "educational replication" to "scientific critique."

---

# Suggested narrative

The project naturally supports a useful educational story:

1. **Here is the behavioral idea.**
2. **Here is how a scalar social potential becomes a vector force.**
3. **Here is the exact 1998 model.**
4. **Here are tiny tests proving our implementation does what the equations say.**
5. **Here are the emergent phenomena.**
6. **Here is how sensitive they are to numerical and model parameters.**
7. **Now ask the harder question: does the model predict real pedestrians?**

That keeps "the simulation looks cool" separate from "the model is empirically good."

---

# Definition of done for the first pass

Stop the initial build when all of these are true:

- The equations are visible and recognizable in the code.
- Paper parameters live in one obvious place.
- Tiny deterministic tests pass.
- Gradient and integration checks pass.
- Lane formation runs from a single command.
- Doorway oscillation runs from a single command.
- Every run records seed, parameters, timestep, assumptions, and environment.
- Raw trajectories are saved.
- Important plots regenerate from saved trajectories.
- A timestep-convergence plot exists.
- The repository remains small enough to inspect manually.

Only then add empirical trajectory fitting.

This order keeps the project educational, prevents a vibe-coded black box, and gives us artifacts that can support a serious discussion or blog post even if the later empirical fit turns out badly.
