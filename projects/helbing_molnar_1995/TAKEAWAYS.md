# Takeaways from the first replication

This is the synthesis layer for the Helbing–Molnár project. It is intentionally
shorter than the literature review and does not propose another research
program. Its job is to preserve what this concrete case taught us before the
repository moves to less physically literal social models.

## Pass 1: lessons about social physics

### A simple equation can contain several kinds of claim

The acceleration equation combines at least four commitments:

- a state description: position, actual velocity, and preferred velocity;
- a behavioral story: people relax toward a goal and avoid other people;
- a mathematical form: additive gradients of pairwise potentials; and
- a numerical protocol: initialization, integration, boundaries, and arrival.

These are not validated together. The force calculation can be implemented
correctly while the behavioral story predicts poorly, and a collective pattern
can appear even when the individual trajectories are wrong.

### Emergence is a property of a model-protocol pair

Lane formation is often described as if it follows directly from the equations.
Here its measured strength also depended on initialization, boundary handling,
seed, density, duration, and the lane definition. A reported emergent phenomenon
should therefore name both the mechanism and the protocol that makes it visible.

### A macro-pattern is a weak discriminator

Our simulated lane count followed the published width trend while directional
order remained weak. Many microscopic mechanisms can produce a stripe-like
snapshot or a plausible aggregate count. Collective resemblance is useful for
demonstration, but it does not identify the local mechanism.

### Metaphors should not outrun observables

“Force” is a productive mathematical metaphor, but social forces are not direct
measurements of an internal quantity. Repulsion, preferred velocity, and
relaxation must be connected to observed changes in direction, speed, spacing,
or choice. When that map is absent, the terms are phenomenological components,
not established psychological causes.

### Physical and behavioral constraints are different

The 1995 equations discourage proximity but do not impose body exclusion.
Adding contact mechanics can prevent overlap, while self-stopping or collision
prediction represents a different behavioral change. The two should not be
collapsed into one generic “collision fix.”

### Parameters are often meaningful only in combination

Repulsion strength, range, relaxation time, desired speed, and integration
choices jointly determine an encounter. A parameter may have a clear symbol and
unit without being separately identifiable from trajectories. Dimensionless
combinations and regime boundaries are often more transferable than fitted
point values.

### Negative controls are central results

The constant-velocity predictor beat the model at a one-frame horizon. That does
not refute every social-force model; it identifies a horizon at which added
dynamics did not earn their complexity. A simple baseline makes the boundary of
a claim visible.

## What should carry into later social-physics projects

For each project, preserve this chain:

```text
agent state and events
        ↓
equation or transition generator
        ↓
approximation and numerical protocol
        ↓
qualitative regimes
        ↓
observable and estimator
        ↓
calibration, held-out test, and rival mechanism
```

Breaking the chain is allowed, but the break should be named. For example, a
paper may establish an interesting bifurcation without possessing a defensible
measurement model. That is a mathematical result, not automatically a social
explanation.

The reusable tests from this case are:

1. Reconstruct the smallest deterministic case with an obvious expected result.
2. Find the dimensionless combinations that change the qualitative regime.
3. Check invariance, stability, conservation, or domain constraints before
   interpreting simulations.
4. Define the collective statistic independently of the desired result.
5. Vary seed, numerical resolution, boundaries, and population protocol.
6. Compare individual and aggregate evidence; do not let one substitute for the
   other.
7. Fit only declared parameters, retain simple baselines, and hold out a whole
   condition when possible.
8. Name model variants after the mechanism they add.

## What does not generalize automatically

Pedestrians have unusually concrete states, geometry, and short-time
observations. Opinion, identity, political alignment, norms, and expectations do
not come with meters, walls, or unambiguous collision events. Later projects
will need more attention to how a state is constructed, whether people know or
alter the model, whose categories are being encoded, and whether the modeled
transition is observable at all.

Those issues belong to the repository-wide second pass in
[`notes/LEARNING_FRAMEWORK.md`](../../notes/LEARNING_FRAMEWORK.md).

## Closure for this case

The useful result is bounded: the equations were audited, their qualitative
demonstrations were stress-tested, their measurement ambiguity was exposed, and
one empirical baseline comparison was made. More descendant models could always
be added, but they are new projects rather than unfinished requirements of this
replication.
