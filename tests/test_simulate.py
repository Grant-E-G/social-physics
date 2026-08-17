from __future__ import annotations

import numpy as np

from social_physics.social_force_1995.audit import relaxation_convergence
from social_physics.social_force_1995.simulate import (
    corridor_geometry,
    lane_initial_state,
    simulate,
)


def test_relaxation_error_improves_with_timestep() -> None:
    rows = relaxation_convergence()
    errors = [row["final_position_error_m"] for row in rows]
    assert errors[0] > errors[1] > errors[2]


def test_seeded_lane_simulation_is_finite_and_capped() -> None:
    geometry = corridor_geometry(4.0, 2.0)
    initial = lane_initial_state(np.random.default_rng(7), geometry, 0.3)
    result = simulate(
        initial,
        geometry,
        duration_s=0.1,
        integration_dt_s=0.01,
        sample_every_steps=5,
    )
    assert np.all(np.isfinite(result.positions))
    speeds = np.linalg.norm(result.realized_velocities, axis=-1)
    maximum = 1.3 * result.desired_speeds[None, :]
    assert np.all(speeds <= maximum + 1e-12)
