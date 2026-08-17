"""Literal model equations from Helbing and Molnár (1995)."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import cast

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
EPSILON = 1e-12


@dataclass(frozen=True)
class Params:
    """Reported simulation parameters, in SI units."""

    desired_speed_mean_m_s: float = 1.34
    desired_speed_sd_m_s: float = 0.26
    maximum_speed_factor: float = 1.3
    pedestrian_potential_m2_s2: float = 2.1
    pedestrian_range_m: float = 0.3
    wall_potential_m2_s2: float = 10.0
    wall_range_m: float = 0.2
    lookahead_s: float = 2.0
    relaxation_time_s: float = 0.5
    half_sight_angle_deg: float = 100.0
    rear_influence: float = 0.5

    def to_dict(self) -> dict[str, float]:
        return asdict(self)


PAPER_PARAMS = Params()


def _norm(vector: FloatArray, axis: int = -1) -> FloatArray:
    return np.linalg.norm(vector, axis=axis)  # type: ignore[no-any-return]


def desired_direction(position: FloatArray, target: FloatArray) -> FloatArray:
    """Unit vector toward the next destination (Eq. 1)."""

    displacement = np.asarray(target, dtype=float) - np.asarray(position, dtype=float)
    distance = float(np.linalg.norm(displacement))
    if distance <= EPSILON:
        return np.zeros(2, dtype=float)
    return cast(FloatArray, displacement / distance)


def relaxation_force(
    realized_velocity: FloatArray,
    desired_speed: float | FloatArray,
    direction: FloatArray,
    params: Params = PAPER_PARAMS,
) -> FloatArray:
    """Acceleration toward desired velocity (Eq. 2)."""

    speed = np.asarray(desired_speed, dtype=float)
    if speed.ndim:
        speed = speed[..., None]
    return (speed * direction - realized_velocity) / params.relaxation_time_s


def elliptical_distance(
    relative_position: FloatArray,
    other_speed: float | FloatArray,
    other_direction: FloatArray,
    params: Params = PAPER_PARAMS,
) -> FloatArray:
    """Semi-minor interaction distance b (Eq. 4)."""

    relative_position = np.asarray(relative_position, dtype=float)
    step = (
        np.asarray(other_speed, dtype=float)[..., None]
        * params.lookahead_s
        * np.asarray(other_direction, dtype=float)
    )
    first = _norm(relative_position)
    second = _norm(relative_position - step)
    radicand = np.maximum((first + second) ** 2 - _norm(step) ** 2, 0.0)
    return cast(FloatArray, np.asarray(0.5 * np.sqrt(radicand), dtype=float))


def pedestrian_potential(
    elliptical_separation: float | FloatArray,
    params: Params = PAPER_PARAMS,
) -> FloatArray:
    """Exponential pedestrian potential V(b) (Eq. 13)."""

    separation = np.asarray(elliptical_separation, dtype=float)
    return cast(
        FloatArray,
        np.asarray(
            params.pedestrian_potential_m2_s2
            * np.exp(-separation / params.pedestrian_range_m),
            dtype=float,
        ),
    )


def pedestrian_force(
    relative_position: FloatArray,
    other_speed: float,
    other_direction: FloatArray,
    params: Params = PAPER_PARAMS,
) -> FloatArray:
    """Repulsion -grad V[b(r)] before perception weighting (Eqs. 3-4, 13)."""

    relative_position = np.asarray(relative_position, dtype=float)
    step = other_speed * params.lookahead_s * np.asarray(other_direction, dtype=float)
    shifted = relative_position - step
    first = float(np.linalg.norm(relative_position))
    second = float(np.linalg.norm(shifted))
    b = float(
        elliptical_distance(relative_position, other_speed, other_direction, params)
    )
    if min(first, second, b) <= EPSILON:
        return np.zeros(2, dtype=float)
    grad_b = (
        (first + second) / (4.0 * b) * (relative_position / first + shifted / second)
    )
    return float(pedestrian_potential(b, params)) / params.pedestrian_range_m * grad_b


def wall_potential(
    distance: float | FloatArray, params: Params = PAPER_PARAMS
) -> FloatArray:
    """Exponential border potential U(distance) (Eq. 13)."""

    distance_array = np.asarray(distance, dtype=float)
    return cast(
        FloatArray,
        np.asarray(
            params.wall_potential_m2_s2 * np.exp(-distance_array / params.wall_range_m),
            dtype=float,
        ),
    )


def wall_force(
    position: FloatArray,
    nearest_border_point: FloatArray,
    params: Params = PAPER_PARAMS,
) -> FloatArray:
    """Repulsion from the nearest point on a border (Eqs. 5, 13)."""

    displacement = np.asarray(position, dtype=float) - np.asarray(
        nearest_border_point, dtype=float
    )
    distance = float(np.linalg.norm(displacement))
    if distance <= EPSILON:
        return np.zeros(2, dtype=float)
    magnitude = float(wall_potential(distance, params)) / params.wall_range_m
    return cast(FloatArray, magnitude * displacement / distance)


def perception_weight(
    desired_direction_vector: FloatArray,
    force: FloatArray,
    params: Params = PAPER_PARAMS,
) -> float:
    """Direction-dependent influence w(e, -f) for repulsion (Eqs. 7-8)."""

    force_norm = float(np.linalg.norm(force))
    if force_norm <= EPSILON:
        return 1.0
    direction_to_source = -np.asarray(force, dtype=float)
    threshold = force_norm * np.cos(np.deg2rad(params.half_sight_angle_deg))
    return (
        1.0
        if float(np.dot(desired_direction_vector, direction_to_source)) >= threshold
        else params.rear_influence
    )


def cap_velocity(
    preferred_velocity: FloatArray,
    desired_speed: float | FloatArray,
    params: Params = PAPER_PARAMS,
) -> FloatArray:
    """Map preferred to realized velocity with maximum speed (Eqs. 11-12)."""

    preferred = np.asarray(preferred_velocity, dtype=float)
    speeds = _norm(preferred)
    maximum = params.maximum_speed_factor * np.asarray(desired_speed, dtype=float)
    scales = np.minimum(1.0, maximum / np.maximum(speeds, EPSILON))
    if np.asarray(scales).ndim:
        scales = scales[..., None]
    return cast(FloatArray, preferred * scales)


def all_pedestrian_forces(
    positions: FloatArray,
    realized_velocities: FloatArray,
    desired_directions: FloatArray,
    params: Params = PAPER_PARAMS,
    *,
    periodic_length_m: float | None = None,
) -> FloatArray:
    """Vectorized sum of Eqs. (3), (4), (7), (8), and (13)."""

    count = len(positions)
    relative = positions[:, None, :] - positions[None, :, :]
    if periodic_length_m is not None:
        relative[..., 0] -= periodic_length_m * np.round(
            relative[..., 0] / periodic_length_m
        )

    other_speeds = _norm(realized_velocities)
    steps = (other_speeds[:, None] * params.lookahead_s * desired_directions)[
        None, :, :
    ]
    shifted = relative - steps
    first = _norm(relative)
    second = _norm(shifted)
    step_lengths = _norm(steps)
    radicand = np.maximum((first + second) ** 2 - step_lengths**2, 0.0)
    b = 0.5 * np.sqrt(radicand)

    valid = (
        (~np.eye(count, dtype=bool))
        & (first > EPSILON)
        & (second > EPSILON)
        & (b > EPSILON)
    )
    safe_first = np.where(valid, first, 1.0)
    safe_second = np.where(valid, second, 1.0)
    safe_b = np.where(valid, b, 1.0)
    grad_b = (
        (first + second)[..., None]
        / (4.0 * safe_b[..., None])
        * (relative / safe_first[..., None] + shifted / safe_second[..., None])
    )
    magnitude = pedestrian_potential(safe_b, params) / params.pedestrian_range_m
    raw_force = np.where(valid[..., None], magnitude[..., None] * grad_b, 0.0)

    direction_to_source = -raw_force
    view_dot = np.sum(desired_directions[:, None, :] * direction_to_source, axis=-1)
    threshold = _norm(raw_force) * np.cos(np.deg2rad(params.half_sight_angle_deg))
    weights = np.where(view_dot >= threshold, 1.0, params.rear_influence)
    return cast(FloatArray, np.sum(weights[..., None] * raw_force, axis=1))


def nearest_points_on_segment(
    positions: FloatArray, start: FloatArray, end: FloatArray
) -> FloatArray:
    """Nearest point on one finite wall segment for every position."""

    segment = np.asarray(end, dtype=float) - np.asarray(start, dtype=float)
    length_squared = float(np.dot(segment, segment))
    if length_squared <= EPSILON:
        return np.broadcast_to(np.asarray(start, dtype=float), positions.shape).copy()
    fractions = np.sum((positions - start) * segment, axis=1) / length_squared
    fractions = np.clip(fractions, 0.0, 1.0)
    return cast(
        FloatArray, np.asarray(start, dtype=float) + fractions[:, None] * segment
    )


def all_wall_forces(
    positions: FloatArray,
    wall_segments: FloatArray,
    params: Params = PAPER_PARAMS,
    *,
    desired_directions: FloatArray | None = None,
) -> FloatArray:
    """Sum the border contribution from finite line segments (Eqs. 5, 9, 13)."""

    total = np.zeros_like(positions)
    for start, end in wall_segments:
        nearest = nearest_points_on_segment(positions, start, end)
        displacement = positions - nearest
        distances = _norm(displacement)
        valid = distances > EPSILON
        magnitude = wall_potential(distances, params) / params.wall_range_m
        raw_force = np.where(
            valid[:, None],
            magnitude[:, None] * displacement / np.maximum(distances[:, None], EPSILON),
            0.0,
        )
        if desired_directions is not None:
            direction_to_source = -raw_force
            view_dot = np.sum(desired_directions * direction_to_source, axis=-1)
            threshold = _norm(raw_force) * np.cos(
                np.deg2rad(params.half_sight_angle_deg)
            )
            weights = np.where(view_dot >= threshold, 1.0, params.rear_influence)
            raw_force *= weights[:, None]
        total += raw_force
    return total


def force_components(
    positions: FloatArray,
    preferred_velocities: FloatArray,
    desired_speeds: FloatArray,
    desired_directions: FloatArray,
    wall_segments: FloatArray,
    params: Params = PAPER_PARAMS,
    *,
    periodic_length_m: float | None = None,
) -> tuple[FloatArray, FloatArray, FloatArray, FloatArray]:
    """Return Eq. (9) and its three implemented components."""

    realized = cap_velocity(preferred_velocities, desired_speeds, params)
    desired = relaxation_force(realized, desired_speeds, desired_directions, params)
    pedestrian = all_pedestrian_forces(
        positions,
        realized,
        desired_directions,
        params,
        periodic_length_m=periodic_length_m,
    )
    walls = all_wall_forces(
        positions,
        wall_segments,
        params,
        desired_directions=desired_directions,
    )
    return desired + pedestrian + walls, desired, pedestrian, walls
