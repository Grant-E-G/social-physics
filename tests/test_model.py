from __future__ import annotations

import numpy as np

from social_physics.social_force_1995.audit import run_checks
from social_physics.social_force_1995.model import (
    PAPER_PARAMS,
    all_pedestrian_forces,
    cap_velocity,
    desired_direction,
    elliptical_distance,
    pedestrian_force,
    perception_weight,
    wall_force,
)


def test_desired_direction_is_unit_vector_toward_target() -> None:
    direction = desired_direction(np.array([1.0, 2.0]), np.array([4.0, 6.0]))
    np.testing.assert_allclose(direction, [0.6, 0.8])


def test_stationary_elliptical_distance_is_radial_distance() -> None:
    separation = elliptical_distance(np.array([3.0, 4.0]), 0.0, np.array([1.0, 0.0]))
    assert np.isclose(separation, 5.0)


def test_stationary_pair_force_is_symmetric_and_decays() -> None:
    direction = np.array([1.0, 0.0])
    near = pedestrian_force(np.array([0.5, 0.0]), 0.0, direction)
    far = pedestrian_force(np.array([1.5, 0.0]), 0.0, direction)
    opposite = pedestrian_force(np.array([-0.5, 0.0]), 0.0, direction)
    assert near[0] > 0.0
    assert np.linalg.norm(near) > np.linalg.norm(far)
    np.testing.assert_allclose(near, -opposite)


def test_wall_force_points_away() -> None:
    force = wall_force(np.array([0.0, 0.2]), np.array([0.0, 0.0]))
    assert force[1] > 0.0
    assert np.isclose(force[0], 0.0)


def test_source_behind_is_downweighted() -> None:
    desired = np.array([1.0, 0.0])
    force_from_behind = pedestrian_force(np.array([1.0, 0.0]), 0.0, desired)
    assert perception_weight(desired, force_from_behind) == PAPER_PARAMS.rear_influence


def test_speed_cap_preserves_direction() -> None:
    capped = cap_velocity(np.array([3.0, 4.0]), 2.0)
    assert np.isclose(np.linalg.norm(capped), 2.0 * PAPER_PARAMS.maximum_speed_factor)
    np.testing.assert_allclose(capped / np.linalg.norm(capped), [0.6, 0.8])


def test_full_equation_audit_passes() -> None:
    audit = run_checks()
    assert audit["passed"], audit


def test_vectorized_pair_force_matches_literal_pair_function() -> None:
    positions = np.array([[0.4, 0.2], [-0.8, 0.5]])
    velocities = np.array([[0.6, 0.1], [-0.4, 0.2]])
    directions = np.array([[1.0, 0.0], [-1.0, 0.0]])
    vectorized = all_pedestrian_forces(positions, velocities, directions)
    expected = []
    for alpha, beta in ((0, 1), (1, 0)):
        raw = pedestrian_force(
            positions[alpha] - positions[beta],
            float(np.linalg.norm(velocities[beta])),
            directions[beta],
        )
        expected.append(perception_weight(directions[alpha], raw) * raw)
    np.testing.assert_allclose(vectorized, expected)
