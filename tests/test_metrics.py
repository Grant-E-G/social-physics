from __future__ import annotations

import numpy as np

from social_physics.social_force_1995.metrics import (
    doorway_time_series,
    lane_count,
    lane_order,
)
from social_physics.social_force_1995.simulate import SimulationResult


def test_lane_estimator_counts_direction_runs() -> None:
    positions = np.array(
        [[0.0, 0.2], [1.0, 0.3], [0.0, 1.2], [1.0, 1.3], [0.0, 2.2], [1.0, 2.3]]
    )
    directions = np.array(
        [[1.0, 0.0], [1.0, 0.0], [-1.0, 0.0], [-1.0, 0.0], [1.0, 0.0], [1.0, 0.0]]
    )
    assert lane_count(positions, directions, 3.0, bins_per_m=1.0) == 3
    assert lane_order(positions, directions, 3.0, bins_per_m=1.0) == 1.0


def test_doorway_metric_excludes_crossings_through_barrier() -> None:
    positions = np.array([[[-1.0, 0.0], [-1.0, 2.0]], [[1.0, 0.0], [1.0, 2.0]]])
    zeros = np.zeros_like(positions)
    result = SimulationResult(
        times_s=np.array([0.0, 1.0]),
        positions=positions,
        preferred_velocities=zeros,
        realized_velocities=zeros,
        desired_speeds=np.ones(2),
        desired_directions=np.array([[1.0, 0.0], [1.0, 0.0]]),
        desired_forces=zeros,
        pedestrian_forces=zeros,
        wall_forces=zeros,
    )
    rows = doorway_time_series(result, door_width_m=1.0)
    assert rows[-1]["positive_crossings"] == 1.0
    assert rows[-1]["barrier_crossings"] == 1.0
