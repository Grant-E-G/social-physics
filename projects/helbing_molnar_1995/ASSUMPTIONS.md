# Assumptions and source gaps

The paper specifies its behavioral equations and core parameter values, but not
a complete simulation protocol. Every run manifest records the choices below.

| Topic | Paper | This implementation |
|---|---|---|
| Publication date | Physical Review E (1995) | `1995` in names; the source plan's `1998` referred to arXiv posting |
| Integrator | Not stated | Semi-implicit Euler: update preferred velocity, cap realized velocity, then update position |
| Integration step | Not stated | Explicit config value; `0.01 s` in supplied configs |
| Eq. (4) look-ahead | `2 s` | Kept separate from integration step |
| Fluctuations in Eq. (10) | Omitted in paper simulations; distribution unspecified | Zero |
| Attraction, Eq. (6) | Functional form unspecified and omitted in simulations | Not evaluated |
| Desired-speed Gaussian | Mean `1.34 m/s`, SD `0.26 m/s` | Seeded normal samples, resampled until positive |
| Maximum speed | `1.3 v⁰` | Applied to preferred velocity after each force update |
| Lane arrivals | Random entry positions; process unspecified | Fixed population; an exiting pedestrian is respawned at its entry end at a seeded random transverse position |
| Lane density | `0.3 m⁻²` for Figure 3 | Configurable; defaults to `0.3 m⁻²` |
| Lane initial state | Not stated | Uniform seeded positions with small rejection distance, balanced directions |
| Lane statistic | Not defined | Both transverse-bin sign runs and a 0.5 m Gaussian-kernel direction profile; count and order reported together |
| Door geometry/population | Only illustrated | Two rectangular holding areas separated by zero-thickness wall segments and centered aperture |
| Door arrivals | Not stated | Fixed opposing groups, no respawn |
| Pedestrian bodies | Drawn as speed-sized circles; hard-core potential explicitly omitted | Point agents, no contact force |
| Boundary crossing | Not stated | Wall potential only; no geometric collision solver |
| Pair singularities | Not discussed | Coincident/degenerate cases receive finite zero interaction and are rejected at initialization |

## Interpretation consequences

The constant-population respawn rule approximates the source's random entry
positions but invents an arrival process; a periodic option remains available
for sensitivity checks. The door experiment can demonstrate bursts, yet its
switch timing depends on the added geometry and population protocol. Lane
counts are algorithm-dependent because the paper gives no estimator. These are
sensitivity targets, not hidden facts.

The exponential repulsion has no hard core. Large timesteps or dense initial
states can therefore produce wall or pedestrian overlap even when forces remain
finite. Treat convergence and minimum-distance diagnostics as prerequisites for
interpretation.
