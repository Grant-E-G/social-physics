"""Transparent qualitative metrics for lane and doorway experiments."""

from __future__ import annotations

import numpy as np

from social_physics.social_force_1995.model import FloatArray, nearest_points_on_segment
from social_physics.social_force_1995.simulate import SimulationResult


def _fill_empty_signs(signs: FloatArray) -> FloatArray:
    filled = signs.copy()
    occupied = np.flatnonzero(filled)
    if not len(occupied):
        return filled
    for index in np.flatnonzero(filled == 0.0):
        nearest = occupied[np.argmin(np.abs(occupied - index))]
        filled[index] = filled[nearest]
    return filled


def lane_count(
    positions: FloatArray,
    desired_directions: FloatArray,
    width_m: float,
    *,
    bins_per_m: float = 2.0,
) -> int:
    """Count transverse runs of locally dominant walking direction."""

    bin_count = max(2, round(width_m * bins_per_m))
    indices = np.clip(
        np.floor(positions[:, 1] / width_m * bin_count).astype(int), 0, bin_count - 1
    )
    signed_counts = np.zeros(bin_count, dtype=float)
    np.add.at(signed_counts, indices, np.sign(desired_directions[:, 0]))
    dominant = _fill_empty_signs(np.sign(signed_counts))
    nonzero = dominant[dominant != 0.0]
    if not len(nonzero):
        return 0
    return int(1 + np.sum(nonzero[1:] != nonzero[:-1]))


def lane_order(
    positions: FloatArray,
    desired_directions: FloatArray,
    width_m: float,
    *,
    bins_per_m: float = 2.0,
) -> float:
    """Mean absolute directional imbalance across occupied transverse bins."""

    bin_count = max(2, round(width_m * bins_per_m))
    indices = np.clip(
        np.floor(positions[:, 1] / width_m * bin_count).astype(int), 0, bin_count - 1
    )
    signed = np.zeros(bin_count, dtype=float)
    counts = np.zeros(bin_count, dtype=float)
    np.add.at(signed, indices, np.sign(desired_directions[:, 0]))
    np.add.at(counts, indices, 1.0)
    occupied = counts > 0
    return float(np.mean(np.abs(signed[occupied]) / counts[occupied]))


def kernel_lane_profile(
    positions: FloatArray,
    desired_directions: FloatArray,
    width_m: float,
    *,
    bandwidth_m: float = 0.5,
    samples_per_m: float = 10.0,
) -> tuple[FloatArray, FloatArray]:
    """Smooth walking direction over the transverse coordinate with a Gaussian."""

    if bandwidth_m <= 0.0 or samples_per_m <= 0.0:
        raise ValueError("Kernel bandwidth and sampling density must be positive")
    grid = np.linspace(0.0, width_m, max(3, round(width_m * samples_per_m) + 1))
    offsets = (grid[:, None] - positions[None, :, 1]) / bandwidth_m
    weights = np.exp(-0.5 * offsets**2)
    density = np.sum(weights, axis=1)
    signed_density = weights @ np.sign(desired_directions[:, 0])
    profile = np.divide(
        signed_density,
        density,
        out=np.zeros_like(signed_density),
        where=density > 1e-12,
    )
    return grid.astype(float), profile.astype(float)


def kernel_lane_count(
    positions: FloatArray,
    desired_directions: FloatArray,
    width_m: float,
    *,
    bandwidth_m: float = 0.5,
    confidence_threshold: float = 0.15,
) -> int:
    """Count sign runs in a smoothed transverse direction field."""

    _, profile = kernel_lane_profile(
        positions, desired_directions, width_m, bandwidth_m=bandwidth_m
    )
    confident_sign = np.where(
        np.abs(profile) >= confidence_threshold, np.sign(profile), 0.0
    )
    filled = _fill_empty_signs(confident_sign)
    nonzero = filled[filled != 0.0]
    if not len(nonzero):
        return 0
    return int(1 + np.sum(nonzero[1:] != nonzero[:-1]))


def kernel_lane_order(
    positions: FloatArray,
    desired_directions: FloatArray,
    width_m: float,
    *,
    bandwidth_m: float = 0.5,
) -> float:
    """Mean absolute smoothed direction, from zero (mixed) to one (segregated)."""

    _, profile = kernel_lane_profile(
        positions, desired_directions, width_m, bandwidth_m=bandwidth_m
    )
    return float(np.mean(np.abs(profile)))


def synthetic_lane_validation(
    *,
    seed: int = 2026,
    trials_per_lane_count: int = 40,
    maximum_lanes: int = 6,
    agents_per_lane: int = 24,
    label_noise: float = 0.05,
) -> list[dict[str, float]]:
    """Benchmark both estimators on jittered scenes with known lane membership."""

    rng = np.random.default_rng(seed)
    rows: list[dict[str, float]] = []
    for truth in range(1, maximum_lanes + 1):
        width_m = 2.0 * truth
        lane_width = width_m / truth
        for trial in range(trials_per_lane_count):
            y_parts = []
            sign_parts = []
            for lane_index in range(truth):
                center = (lane_index + 0.5) * lane_width
                y_parts.append(
                    np.clip(
                        rng.normal(center, 0.18 * lane_width, agents_per_lane),
                        0.02,
                        width_m - 0.02,
                    )
                )
                sign_parts.append(
                    np.full(agents_per_lane, 1.0 if lane_index % 2 == 0 else -1.0)
                )
            y = np.concatenate(y_parts)
            signs = np.concatenate(sign_parts)
            flips = rng.random(len(signs)) < label_noise
            signs[flips] *= -1.0
            positions = np.column_stack((rng.uniform(0.0, 20.0, len(y)), y))
            directions = np.column_stack((signs, np.zeros(len(y))))
            rows.append(
                {
                    "true_lane_count": float(truth),
                    "trial": float(trial),
                    "bin_lane_count": float(lane_count(positions, directions, width_m)),
                    "kernel_lane_count": float(
                        kernel_lane_count(positions, directions, width_m)
                    ),
                    "bin_lane_order": lane_order(positions, directions, width_m),
                    "kernel_lane_order": kernel_lane_order(
                        positions, directions, width_m
                    ),
                }
            )
    return rows


def lane_time_series(
    result: SimulationResult, width_m: float
) -> list[dict[str, float]]:
    return [
        {
            "time_s": float(time_s),
            "lane_count": float(
                lane_count(position, result.desired_directions, width_m)
            ),
            "lane_order": lane_order(position, result.desired_directions, width_m),
            "kernel_lane_count": float(
                kernel_lane_count(position, result.desired_directions, width_m)
            ),
            "kernel_lane_order": kernel_lane_order(
                position, result.desired_directions, width_m
            ),
        }
        for time_s, position in zip(result.times_s, result.positions, strict=True)
    ]


def doorway_time_series(
    result: SimulationResult, door_width_m: float
) -> list[dict[str, float]]:
    """Count aperture crossings and flag apparent crossings through the barrier."""

    rows: list[dict[str, float]] = []
    cumulative_positive = 0
    cumulative_negative = 0
    previous_x = result.positions[0, :, 0]
    rows.append(
        {
            "time_s": float(result.times_s[0]),
            "positive_crossings": 0.0,
            "negative_crossings": 0.0,
            "barrier_crossings": 0.0,
            "signed_flux_per_s": 0.0,
            "cumulative_positive": 0.0,
            "cumulative_negative": 0.0,
        }
    )
    for index in range(1, len(result.times_s)):
        current_x = result.positions[index, :, 0]
        positive_candidates = (previous_x < 0.0) & (current_x >= 0.0)
        negative_candidates = (previous_x > 0.0) & (current_x <= 0.0)
        candidates = positive_candidates | negative_candidates
        previous_y = result.positions[index - 1, :, 1]
        current_y = result.positions[index, :, 1]
        fraction = np.divide(
            -previous_x,
            current_x - previous_x,
            out=np.zeros_like(previous_x),
            where=candidates,
        )
        crossing_y = previous_y + fraction * (current_y - previous_y)
        through_aperture = np.abs(crossing_y) <= door_width_m / 2.0
        positive = int(np.sum(positive_candidates & through_aperture))
        negative = int(np.sum(negative_candidates & through_aperture))
        barrier = int(np.sum(candidates & ~through_aperture))
        cumulative_positive += positive
        cumulative_negative += negative
        elapsed = float(result.times_s[index] - result.times_s[index - 1])
        rows.append(
            {
                "time_s": float(result.times_s[index]),
                "positive_crossings": float(positive),
                "negative_crossings": float(negative),
                "barrier_crossings": float(barrier),
                "signed_flux_per_s": (positive - negative) / elapsed,
                "cumulative_positive": float(cumulative_positive),
                "cumulative_negative": float(cumulative_negative),
            }
        )
        previous_x = current_x
    return rows


def minimum_pair_distance(
    positions: FloatArray, *, periodic_length_m: float | None = None
) -> float:
    if len(positions) < 2:
        return float("inf")
    relative = positions[:, None, :] - positions[None, :, :]
    if periodic_length_m is not None:
        relative[..., 0] -= periodic_length_m * np.round(
            relative[..., 0] / periodic_length_m
        )
    distances = np.linalg.norm(relative, axis=-1)
    distances[np.eye(len(positions), dtype=bool)] = np.inf
    return float(np.min(distances))


def minimum_wall_distance(positions: FloatArray, wall_segments: FloatArray) -> float:
    """Smallest sampled point-to-segment distance."""

    if not len(wall_segments):
        return float("inf")
    minimum = float("inf")
    for start, end in wall_segments:
        nearest = nearest_points_on_segment(positions, start, end)
        minimum = min(
            minimum, float(np.min(np.linalg.norm(positions - nearest, axis=1)))
        )
    return minimum
