# Preregistered empirical check

This check was specified before inspecting derived results from the trajectory
files. Its purpose is to move beyond visual simulation output without claiming
that one dataset settles model quality.

## Dataset

Use the symmetric bidirectional-corridor trajectories from the Forschungszentrum
Jülich Pedestrian Dynamics Data Archive, DOI
[`10.34735/ped.2009.11`](https://doi.org/10.34735/ped.2009.11). The archive page
licenses its content under CC BY 4.0. The experiment contains 13 runs in 3.0 m
and 3.6 m corridors, recorded at 16 frames per second.

Raw data are downloaded from the institutional archive and are not committed.
Expected URLs and SHA-256 checksums are recorded in [`data/README.md`](data/README.md).

## Questions and metrics

1. Do observed frames contain a stronger transverse direction pattern than the
   simulations? Report both lane estimators and both order statistics for every
   run while pedestrians are in the central corridor (`-4 <= y <= 4 m`).
2. Does the untouched 1995 parameter set improve one-frame-ahead position
   prediction over constant velocity? Report mean Euclidean position error at
   1/16 s.
3. Can a small, declared grid over `tau`, `V0`, and `sigma` improve calibration
   error, and does that improvement transfer to held-out runs? Split runs by
   sorted filename, assigning every third run to the held-out set.

The baseline is constant velocity. The paper and fitted models use the observed
backward-difference velocity as a proxy for the unobserved preferred velocity,
the paper mean desired speed (`1.34 m/s`), direction inferred from each complete
track, and corridor walls extracted from metadata. Scenes are sampled every two
seconds for prediction to limit serial dependence and computation.

The fitting grid is:

- `tau`: `0.3`, `0.5`, `0.8 s`
- `V0`: `1.0`, `2.1`, `4.0 m²/s²`
- `sigma`: `0.2`, `0.3`, `0.5 m`

No other parameter is fitted. The fitted result is exploratory because the grid
is small and the preferred state is not observed.

## Failure conditions

- If the paper model does not beat constant velocity, report that directly.
- If fitted parameters improve calibration but not held-out error, treat that as
  overfitting.
- Do not compare the observed lane count with the 10 m paper relationship as if
  corridor width and density were the only protocol differences.
- Do not redistribute participant data or claim the later experiment validates
  the historical simulation protocol.
