from __future__ import annotations

import numpy as np

from social_physics.social_force_1995.empirical import (
    FPS,
    EmpiricalScene,
    _prediction_error,
    _track_directions,
)


def test_track_direction_uses_longitudinal_endpoint_trend() -> None:
    data = np.array(
        [
            [1, 0, 10, -20, 170],
            [1, 1, 10, 20, 170],
            [2, 0, 20, 30, 180],
            [2, 1, 20, -10, 180],
        ],
        dtype=float,
    )
    assert _track_directions(data) == {1: 1.0, 2: -1.0}


def test_constant_velocity_baseline_is_exact_for_linear_scene() -> None:
    positions = np.array([[0.0, 0.5], [1.0, 1.5]])
    velocities = np.array([[1.0, 0.0], [-0.5, 0.0]])
    actual_next = positions + velocities / FPS
    scene = EmpiricalScene(
        positions=positions,
        velocities=velocities,
        desired_directions=np.array([[1.0, 0.0], [-1.0, 0.0]]),
        actual_next_positions=actual_next,
        evaluation_mask=np.ones(2, dtype=bool),
        wall_segments=np.empty((0, 2, 2)),
    )
    error, count = _prediction_error([scene], None)
    assert count == 2
    assert np.isclose(error, 0.0)
