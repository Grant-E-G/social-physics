"""Equation-level and numerical checks, separate from qualitative experiments."""

from __future__ import annotations

import csv
import json
from itertools import pairwise
from pathlib import Path
from typing import Any

import numpy as np

from social_physics.social_force_1995.model import (
    PAPER_PARAMS,
    Params,
    all_pedestrian_forces,
    cap_velocity,
    pedestrian_force,
    pedestrian_potential,
    perception_weight,
    wall_force,
)
from social_physics.social_force_1995.simulate import Geometry, State, simulate


def _rotation(angle_rad: float) -> np.ndarray[Any, np.dtype[np.float64]]:
    return np.array(
        [
            [np.cos(angle_rad), -np.sin(angle_rad)],
            [np.sin(angle_rad), np.cos(angle_rad)],
        ]
    )


def relaxation_convergence(
    params: Params = PAPER_PARAMS,
) -> list[dict[str, float]]:
    """Compare a one-agent numerical trajectory with the analytic solution."""

    duration = 2.0
    desired_speed = 1.0
    rows: list[dict[str, float]] = []
    empty_walls = np.empty((0, 2, 2), dtype=float)
    geometry = Geometry(100.0, 100.0, empty_walls, periodic_x=False)
    initial = State(
        positions=np.array([[0.0, 0.0]]),
        preferred_velocities=np.array([[0.0, 0.0]]),
        desired_speeds=np.array([desired_speed]),
        desired_directions=np.array([[1.0, 0.0]]),
    )
    analytic_velocity = desired_speed * (
        1.0 - np.exp(-duration / params.relaxation_time_s)
    )
    analytic_position = desired_speed * (
        duration
        - params.relaxation_time_s
        * (1.0 - np.exp(-duration / params.relaxation_time_s))
    )
    for dt in (0.04, 0.02, 0.01):
        result = simulate(
            initial,
            geometry,
            duration_s=duration,
            integration_dt_s=dt,
            sample_every_steps=round(duration / dt),
            params=params,
        )
        rows.append(
            {
                "integration_dt_s": dt,
                "final_velocity_error_m_s": abs(
                    float(result.realized_velocities[-1, 0, 0]) - analytic_velocity
                ),
                "final_position_error_m": abs(
                    float(result.positions[-1, 0, 0]) - analytic_position
                ),
            }
        )
    return rows


def run_checks(params: Params = PAPER_PARAMS) -> dict[str, Any]:
    """Run hand checks, invariances, gradient check, and convergence."""

    stationary_direction = np.array([1.0, 0.0])
    force_ab = pedestrian_force(np.array([1.0, 0.0]), 0.0, stationary_direction, params)
    force_ba = pedestrian_force(
        np.array([-1.0, 0.0]), 0.0, stationary_direction, params
    )
    symmetry_error = float(np.linalg.norm(force_ab + force_ba))

    distances = np.linspace(0.35, 3.0, 30)
    magnitudes = np.array(
        [
            np.linalg.norm(
                pedestrian_force(
                    np.array([distance, 0.0]), 0.0, stationary_direction, params
                )
            )
            for distance in distances
        ]
    )
    force_decay = bool(np.all(np.diff(magnitudes) < 0.0))

    wall = wall_force(np.array([0.0, 0.25]), np.array([0.0, 0.0]), params)
    wall_points_away = bool(wall[1] > 0.0 and abs(wall[0]) < 1e-12)

    ahead_force = pedestrian_force(
        np.array([-1.0, 0.0]), 0.0, stationary_direction, params
    )
    behind_force = pedestrian_force(
        np.array([1.0, 0.0]), 0.0, stationary_direction, params
    )
    ahead_weight = perception_weight(stationary_direction, ahead_force, params)
    behind_weight = perception_weight(stationary_direction, behind_force, params)

    clipped = cap_velocity(np.array([3.0, 4.0]), 2.0, params)
    clip_error = abs(float(np.linalg.norm(clipped)) - params.maximum_speed_factor * 2.0)

    point = np.array([0.9, 0.4])
    other_speed = 0.8
    other_direction = np.array([1.0, 0.0])
    analytic_force = pedestrian_force(point, other_speed, other_direction, params)
    finite_difference = np.zeros(2)
    epsilon = 1e-6
    from social_physics.social_force_1995.model import elliptical_distance

    for dimension in range(2):
        offset = np.zeros(2)
        offset[dimension] = epsilon
        plus = float(
            pedestrian_potential(
                elliptical_distance(
                    point + offset, other_speed, other_direction, params
                ),
                params,
            )
        )
        minus = float(
            pedestrian_potential(
                elliptical_distance(
                    point - offset, other_speed, other_direction, params
                ),
                params,
            )
        )
        finite_difference[dimension] = -(plus - minus) / (2.0 * epsilon)
    gradient_error = float(np.linalg.norm(analytic_force - finite_difference))

    positions = np.array([[0.1, 0.3], [1.2, -0.4], [-0.7, 1.1]])
    velocities = np.array([[0.4, 0.0], [-0.2, 0.1], [0.0, -0.3]])
    directions = np.array([[1.0, 0.0], [-1.0, 0.0], [0.0, -1.0]])
    original = all_pedestrian_forces(positions, velocities, directions, params)
    translation = np.array([4.3, -2.1])
    translated = all_pedestrian_forces(
        positions + translation, velocities, directions, params
    )
    translation_error = float(np.max(np.abs(original - translated)))

    rotation = _rotation(0.73)
    rotated = all_pedestrian_forces(
        positions @ rotation.T, velocities @ rotation.T, directions @ rotation.T, params
    )
    rotation_error = float(np.max(np.abs(rotated - original @ rotation.T)))

    convergence = relaxation_convergence(params)
    convergence_improves = all(
        later["final_position_error_m"] < earlier["final_position_error_m"]
        for earlier, later in pairwise(convergence)
    )

    tolerances = {
        "symmetry": 1e-12,
        "speed_cap": 1e-12,
        "gradient": 1e-7,
        "translation": 1e-12,
        "rotation": 1e-12,
    }
    checks = {
        "stationary_pair_symmetry": symmetry_error <= tolerances["symmetry"],
        "force_decreases_with_distance": force_decay,
        "wall_force_points_away": wall_points_away,
        "rear_influence_is_downweighted": (
            ahead_weight == 1.0 and behind_weight == params.rear_influence
        ),
        "maximum_speed_is_clipped": clip_error <= tolerances["speed_cap"],
        "analytic_gradient_matches_finite_difference": gradient_error
        <= tolerances["gradient"],
        "translation_invariance": translation_error <= tolerances["translation"],
        "rotation_equivariance": rotation_error <= tolerances["rotation"],
        "timestep_refinement_improves_error": convergence_improves,
    }
    return {
        "passed": all(checks.values()),
        "checks": checks,
        "measurements": {
            "symmetry_error": symmetry_error,
            "clip_error": clip_error,
            "gradient_error": gradient_error,
            "translation_error": translation_error,
            "rotation_error": rotation_error,
            "ahead_weight": ahead_weight,
            "behind_weight": behind_weight,
        },
        "tolerances": tolerances,
        "convergence": convergence,
        "scope": "Implementation and numerical sanity only; not empirical validation.",
    }


def write_audit(
    output_directory: Path, params: Params = PAPER_PARAMS
) -> dict[str, Any]:
    output_directory.mkdir(parents=True, exist_ok=True)
    audit = run_checks(params)
    (output_directory / "audit.json").write_text(
        json.dumps(audit, indent=2, sort_keys=True) + "\n"
    )
    with (output_directory / "convergence.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(audit["convergence"][0]))
        writer.writeheader()
        writer.writerows(audit["convergence"])
    return audit
