"""Transparent integration and initial conditions for the two paper phenomena."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from social_physics.social_force_1995.model import (
    PAPER_PARAMS,
    FloatArray,
    Params,
    cap_velocity,
    force_components,
)


@dataclass(frozen=True)
class State:
    positions: FloatArray
    preferred_velocities: FloatArray
    desired_speeds: FloatArray
    desired_directions: FloatArray


@dataclass(frozen=True)
class Geometry:
    length_m: float
    width_m: float
    wall_segments: FloatArray
    periodic_x: bool
    respawn_x: bool = False
    door_width_m: float | None = None


@dataclass(frozen=True)
class SimulationResult:
    times_s: FloatArray
    positions: FloatArray
    preferred_velocities: FloatArray
    realized_velocities: FloatArray
    desired_speeds: FloatArray
    desired_directions: FloatArray
    desired_forces: FloatArray
    pedestrian_forces: FloatArray
    wall_forces: FloatArray


def corridor_geometry(
    length_m: float, width_m: float, *, periodic_x: bool = True
) -> Geometry:
    """Horizontal corridor with a selectable longitudinal boundary protocol."""

    walls = np.array(
        [
            [[0.0, 0.0], [length_m, 0.0]],
            [[0.0, width_m], [length_m, width_m]],
        ],
        dtype=float,
    )
    return Geometry(
        length_m, width_m, walls, periodic_x=periodic_x, respawn_x=not periodic_x
    )


def doorway_geometry(length_m: float, width_m: float, door_width_m: float) -> Geometry:
    """Two holding areas divided by a centered aperture at x=0."""

    half_length = length_m / 2.0
    half_width = width_m / 2.0
    half_door = door_width_m / 2.0
    walls = np.array(
        [
            [[-half_length, -half_width], [half_length, -half_width]],
            [[-half_length, half_width], [half_length, half_width]],
            [[0.0, -half_width], [0.0, -half_door]],
            [[0.0, half_door], [0.0, half_width]],
        ],
        dtype=float,
    )
    return Geometry(
        length_m,
        width_m,
        walls,
        periodic_x=False,
        respawn_x=False,
        door_width_m=door_width_m,
    )


def sample_desired_speeds(
    rng: np.random.Generator, count: int, params: Params = PAPER_PARAMS
) -> FloatArray:
    """Draw the paper's Gaussian desired speeds, rejecting nonphysical values."""

    speeds = rng.normal(
        params.desired_speed_mean_m_s, params.desired_speed_sd_m_s, size=count
    )
    invalid = speeds <= 0.0
    while np.any(invalid):
        speeds[invalid] = rng.normal(
            params.desired_speed_mean_m_s,
            params.desired_speed_sd_m_s,
            size=int(np.sum(invalid)),
        )
        invalid = speeds <= 0.0
    return speeds.astype(float)


def _spread_positions(
    rng: np.random.Generator,
    count: int,
    x_limits: tuple[float, float],
    y_limits: tuple[float, float],
    *,
    minimum_separation_m: float = 0.22,
    periodic_length_m: float | None = None,
) -> FloatArray:
    """Seed positions with a small rejection radius to avoid singular starts."""

    positions: list[FloatArray] = []
    attempts = 0
    maximum_attempts = max(10_000, 500 * count)
    while len(positions) < count and attempts < maximum_attempts:
        attempts += 1
        candidate = np.array(
            [rng.uniform(*x_limits), rng.uniform(*y_limits)], dtype=float
        )
        if not positions:
            positions.append(candidate)
            continue
        relative = np.asarray(positions) - candidate
        if periodic_length_m is not None:
            relative[:, 0] -= periodic_length_m * np.round(
                relative[:, 0] / periodic_length_m
            )
        if np.all(np.linalg.norm(relative, axis=1) >= minimum_separation_m):
            positions.append(candidate)
    if len(positions) != count:
        raise ValueError("Could not place agents without near-coincident positions")
    return np.asarray(positions, dtype=float)


def lane_initial_state(
    rng: np.random.Generator,
    geometry: Geometry,
    density_per_m2: float,
    params: Params = PAPER_PARAMS,
) -> State:
    """Balanced, randomly mixed directions in a periodic corridor."""

    count = max(2, round(geometry.length_m * geometry.width_m * density_per_m2))
    if count % 2:
        count += 1
    positions = _spread_positions(
        rng,
        count,
        (0.0, geometry.length_m),
        (0.08, geometry.width_m - 0.08),
        periodic_length_m=geometry.length_m,
    )
    signs = np.ones(count, dtype=float)
    signs[count // 2 :] = -1.0
    rng.shuffle(signs)
    directions = np.column_stack((signs, np.zeros(count, dtype=float)))
    desired_speeds = sample_desired_speeds(rng, count, params)
    preferred = desired_speeds[:, None] * directions
    return State(positions, preferred, desired_speeds, directions)


def doorway_initial_state(
    rng: np.random.Generator,
    geometry: Geometry,
    agents_per_direction: int,
    params: Params = PAPER_PARAMS,
) -> State:
    """Seed equal opposing groups on either side of the aperture."""

    half_length = geometry.length_m / 2.0
    half_width = geometry.width_m / 2.0
    margin = 0.35
    left = _spread_positions(
        rng,
        agents_per_direction,
        (-half_length + margin, -1.0),
        (-half_width + margin, half_width - margin),
    )
    right = _spread_positions(
        rng,
        agents_per_direction,
        (1.0, half_length - margin),
        (-half_width + margin, half_width - margin),
    )
    positions = np.vstack((left, right))
    directions = np.vstack(
        (
            np.tile(np.array([1.0, 0.0]), (agents_per_direction, 1)),
            np.tile(np.array([-1.0, 0.0]), (agents_per_direction, 1)),
        )
    )
    desired_speeds = sample_desired_speeds(rng, 2 * agents_per_direction, params)
    preferred = desired_speeds[:, None] * directions
    return State(positions, preferred, desired_speeds, directions)


def _sample_state(
    state: State, geometry: Geometry, params: Params
) -> tuple[FloatArray, FloatArray, FloatArray, FloatArray]:
    periodic = geometry.length_m if geometry.periodic_x else None
    _, desired, pedestrian, walls = force_components(
        state.positions,
        state.preferred_velocities,
        state.desired_speeds,
        state.desired_directions,
        geometry.wall_segments,
        params,
        periodic_length_m=periodic,
    )
    realized = cap_velocity(state.preferred_velocities, state.desired_speeds, params)
    return realized, desired, pedestrian, walls


def simulate(
    initial_state: State,
    geometry: Geometry,
    *,
    duration_s: float,
    integration_dt_s: float,
    sample_every_steps: int,
    params: Params = PAPER_PARAMS,
    rng: np.random.Generator | None = None,
) -> SimulationResult:
    """Integrate Eqs. (10)-(12) with an explicit, recorded Euler choice."""

    if duration_s <= 0.0 or integration_dt_s <= 0.0 or sample_every_steps <= 0:
        raise ValueError(
            "Duration, integration step, and sampling interval must be positive"
        )
    if geometry.respawn_x and rng is None:
        raise ValueError("A seeded random generator is required for random respawning")
    steps = round(duration_s / integration_dt_s)
    if not np.isclose(steps * integration_dt_s, duration_s):
        raise ValueError("duration_s must be an integer multiple of integration_dt_s")

    state = State(
        initial_state.positions.copy(),
        initial_state.preferred_velocities.copy(),
        initial_state.desired_speeds.copy(),
        initial_state.desired_directions.copy(),
    )
    times: list[float] = []
    positions: list[FloatArray] = []
    preferred: list[FloatArray] = []
    realized: list[FloatArray] = []
    desired_forces: list[FloatArray] = []
    pedestrian_forces: list[FloatArray] = []
    wall_forces: list[FloatArray] = []

    def record(time_s: float) -> None:
        velocity, desired, pedestrian, walls = _sample_state(state, geometry, params)
        times.append(time_s)
        positions.append(state.positions.copy())
        preferred.append(state.preferred_velocities.copy())
        realized.append(velocity)
        desired_forces.append(desired)
        pedestrian_forces.append(pedestrian)
        wall_forces.append(walls)

    record(0.0)
    periodic = geometry.length_m if geometry.periodic_x else None
    for step in range(1, steps + 1):
        total, _, _, _ = force_components(
            state.positions,
            state.preferred_velocities,
            state.desired_speeds,
            state.desired_directions,
            geometry.wall_segments,
            params,
            periodic_length_m=periodic,
        )
        # Eq. (10), with the paper simulation's fluctuation term set to zero.
        next_preferred = state.preferred_velocities + integration_dt_s * total
        # Eqs. (11)-(12): realized motion is capped before the position update.
        next_realized = cap_velocity(next_preferred, state.desired_speeds, params)
        next_positions = state.positions + integration_dt_s * next_realized
        if geometry.periodic_x:
            next_positions[:, 0] %= geometry.length_m
        elif geometry.respawn_x:
            rightward_exit = (state.desired_directions[:, 0] > 0.0) & (
                next_positions[:, 0] >= geometry.length_m
            )
            leftward_exit = (state.desired_directions[:, 0] < 0.0) & (
                next_positions[:, 0] <= 0.0
            )
            exiting = rightward_exit | leftward_exit
            next_positions[rightward_exit, 0] = 0.0
            next_positions[leftward_exit, 0] = geometry.length_m
            if np.any(exiting):
                assert rng is not None
                next_positions[exiting, 1] = rng.uniform(
                    0.08, geometry.width_m - 0.08, size=int(np.sum(exiting))
                )
                next_preferred[exiting] = (
                    state.desired_speeds[exiting, None]
                    * state.desired_directions[exiting]
                )
        state = State(
            next_positions,
            next_preferred,
            state.desired_speeds,
            state.desired_directions,
        )
        if step % sample_every_steps == 0 or step == steps:
            record(step * integration_dt_s)

    return SimulationResult(
        np.asarray(times, dtype=float),
        np.asarray(positions, dtype=float),
        np.asarray(preferred, dtype=float),
        np.asarray(realized, dtype=float),
        state.desired_speeds,
        state.desired_directions,
        np.asarray(desired_forces, dtype=float),
        np.asarray(pedestrian_forces, dtype=float),
        np.asarray(wall_forces, dtype=float),
    )
