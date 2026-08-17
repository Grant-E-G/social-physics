"""Small preregistered check against an open bidirectional-corridor dataset."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import zipfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, cast

import numpy as np

from social_physics.social_force_1995.experiments import (
    _git_value,
    _new_output_directory,
    _source_digest,
)
from social_physics.social_force_1995.metrics import (
    kernel_lane_count,
    kernel_lane_order,
    lane_count,
    lane_order,
)
from social_physics.social_force_1995.model import (
    PAPER_PARAMS,
    FloatArray,
    Params,
    cap_velocity,
    force_components,
)

FPS = 16.0
CENTRAL_MIN_M = -4.0
CENTRAL_MAX_M = 4.0


@dataclass(frozen=True)
class EmpiricalScene:
    positions: FloatArray
    velocities: FloatArray
    desired_directions: FloatArray
    actual_next_positions: FloatArray
    evaluation_mask: np.ndarray[Any, np.dtype[np.bool_]]
    wall_segments: FloatArray


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _load_metadata(path: Path) -> tuple[dict[str, float], dict[str, Any]]:
    metadata = cast(dict[str, Any], json.loads(path.read_text()))
    runs = metadata["experiment"]["run"]
    widths = {
        str(run["run_name"]): float(run["parameter"]["corridor_width [m]"])
        for run in runs
    }
    return widths, metadata


def _load_trajectory(archive: zipfile.ZipFile, name: str) -> FloatArray:
    with archive.open(name) as handle:
        data = np.loadtxt(io.BytesIO(handle.read()), dtype=float)
    return np.asarray(data, dtype=float)


def _track_directions(data: FloatArray) -> dict[int, float]:
    directions: dict[int, float] = {}
    for agent_id in np.unique(data[:, 0]).astype(int):
        track = data[data[:, 0] == agent_id]
        directions[agent_id] = float(np.sign(track[-1, 3] - track[0, 3]) or 1.0)
    return directions


def _central_mask(
    data: FloatArray, width_m: float
) -> np.ndarray[Any, np.dtype[np.bool_]]:
    transverse = data[:, 2] / 100.0
    longitudinal = data[:, 3] / 100.0
    return (
        (transverse >= 0.0)
        & (transverse <= width_m)
        & (longitudinal >= CENTRAL_MIN_M)
        & (longitudinal <= CENTRAL_MAX_M)
    )


def _lane_summary(
    data: FloatArray, width_m: float, directions: dict[int, float]
) -> dict[str, float]:
    central = data[_central_mask(data, width_m)]
    frames = np.unique(central[:, 1]).astype(int)[::16]
    rows: list[tuple[int, int, float, float, float, float]] = []
    for frame in frames:
        snapshot = central[central[:, 1] == frame]
        if len(snapshot) < 8:
            continue
        positions = np.column_stack((snapshot[:, 3] / 100.0, snapshot[:, 2] / 100.0))
        signs = np.array([directions[int(agent)] for agent in snapshot[:, 0]])
        desired = np.column_stack((signs, np.zeros(len(signs))))
        rows.append(
            (
                frame,
                len(snapshot),
                float(lane_count(positions, desired, width_m)),
                lane_order(positions, desired, width_m),
                float(kernel_lane_count(positions, desired, width_m)),
                kernel_lane_order(positions, desired, width_m),
            )
        )
    if not rows:
        raise ValueError("No sufficiently populated central-corridor frames")
    values = np.asarray(rows, dtype=float)
    return {
        "sampled_frames": float(len(rows)),
        "mean_pedestrians_in_frame": float(np.mean(values[:, 1])),
        "mean_bin_lane_count": float(np.mean(values[:, 2])),
        "mean_bin_lane_order": float(np.mean(values[:, 3])),
        "mean_kernel_lane_count": float(np.mean(values[:, 4])),
        "mean_kernel_lane_order": float(np.mean(values[:, 5])),
        "maximum_kernel_lane_order": float(np.max(values[:, 5])),
    }


def _speed_summary(data: FloatArray, width_m: float) -> tuple[float, float, int]:
    speeds: list[float] = []
    for agent_id in np.unique(data[:, 0]).astype(int):
        track = data[data[:, 0] == agent_id]
        central = track[_central_mask(track, width_m)]
        if len(central) < 2:
            continue
        frame_step = np.diff(central[:, 1])
        displacement = np.diff(central[:, 2:4] / 100.0, axis=0)
        valid = frame_step == 1.0
        speeds.extend(np.linalg.norm(displacement[valid], axis=1) * FPS)
    values = np.asarray(speeds, dtype=float)
    return float(np.mean(values)), float(np.std(values, ddof=1)), len(values)


def _prediction_scenes(
    data: FloatArray, width_m: float, directions: dict[int, float]
) -> list[EmpiricalScene]:
    index = {(int(row[0]), int(row[1])): row for row in data}
    central = data[_central_mask(data, width_m)]
    frames = np.unique(central[:, 1]).astype(int)[::32]
    walls = np.array(
        [
            [[CENTRAL_MIN_M, 0.0], [CENTRAL_MAX_M, 0.0]],
            [[CENTRAL_MIN_M, width_m], [CENTRAL_MAX_M, width_m]],
        ],
        dtype=float,
    )
    scenes: list[EmpiricalScene] = []
    for frame in frames:
        current = central[central[:, 1] == frame]
        if len(current) < 8:
            continue
        positions = np.column_stack((current[:, 3] / 100.0, current[:, 2] / 100.0))
        signs = np.array([directions[int(agent)] for agent in current[:, 0]])
        desired = np.column_stack((signs, np.zeros(len(signs))))
        velocities = PAPER_PARAMS.desired_speed_mean_m_s * desired
        actual_next = positions.copy()
        evaluation = np.zeros(len(current), dtype=bool)
        for row_index, row in enumerate(current):
            agent_id = int(row[0])
            previous = index.get((agent_id, frame - 1))
            following = index.get((agent_id, frame + 1))
            if previous is not None:
                previous_position = np.array([previous[3], previous[2]]) / 100.0
                velocities[row_index] = (positions[row_index] - previous_position) * FPS
            if previous is not None and following is not None:
                next_position = np.array([following[3], following[2]]) / 100.0
                if (
                    CENTRAL_MIN_M <= next_position[0] <= CENTRAL_MAX_M
                    and 0.0 <= next_position[1] <= width_m
                ):
                    actual_next[row_index] = next_position
                    evaluation[row_index] = True
        if np.sum(evaluation) >= 4:
            scenes.append(
                EmpiricalScene(
                    positions,
                    velocities,
                    desired,
                    actual_next,
                    evaluation,
                    walls,
                )
            )
    return scenes


def _prediction_error(
    scenes: list[EmpiricalScene], params: Params | None
) -> tuple[float, int]:
    total_error = 0.0
    count = 0
    dt = 1.0 / FPS
    for scene in scenes:
        if params is None:
            prediction = scene.positions + dt * scene.velocities
        else:
            desired_speeds = np.full(
                len(scene.positions), params.desired_speed_mean_m_s, dtype=float
            )
            total_force, _, _, _ = force_components(
                scene.positions,
                scene.velocities,
                desired_speeds,
                scene.desired_directions,
                scene.wall_segments,
                params,
            )
            preferred = scene.velocities + dt * total_force
            prediction = scene.positions + dt * cap_velocity(
                preferred, desired_speeds, params
            )
        errors = np.linalg.norm(
            prediction[scene.evaluation_mask]
            - scene.actual_next_positions[scene.evaluation_mask],
            axis=1,
        )
        total_error += float(np.sum(errors))
        count += len(errors)
    return total_error / count, count


def _fit_small_grid(
    scenes: list[EmpiricalScene],
) -> tuple[Params, list[dict[str, float]]]:
    rows: list[dict[str, float]] = []
    for tau in (0.3, 0.5, 0.8):
        for potential in (1.0, 2.1, 4.0):
            for interaction_range in (0.2, 0.3, 0.5):
                params = replace(
                    PAPER_PARAMS,
                    relaxation_time_s=tau,
                    pedestrian_potential_m2_s2=potential,
                    pedestrian_range_m=interaction_range,
                )
                error, points = _prediction_error(scenes, params)
                rows.append(
                    {
                        "relaxation_time_s": tau,
                        "pedestrian_potential_m2_s2": potential,
                        "pedestrian_range_m": interaction_range,
                        "calibration_mean_position_error_m": error,
                        "calibration_points": float(points),
                    }
                )
    best = min(rows, key=lambda row: row["calibration_mean_position_error_m"])
    return (
        replace(
            PAPER_PARAMS,
            relaxation_time_s=best["relaxation_time_s"],
            pedestrian_potential_m2_s2=best["pedestrian_potential_m2_s2"],
            pedestrian_range_m=best["pedestrian_range_m"],
        ),
        rows,
    )


def _write_csv(path: Path, rows: Sequence[Mapping[str, object]]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run_empirical_check(trajectory_zip: Path, metadata_path: Path) -> Path:
    """Execute the preregistered lane and held-out short-horizon checks."""

    widths, metadata = _load_metadata(metadata_path)
    run_rows: list[dict[str, float | str]] = []
    calibration_scenes: list[EmpiricalScene] = []
    test_scenes: list[EmpiricalScene] = []
    calibration_runs: list[str] = []
    test_runs: list[str] = []
    with zipfile.ZipFile(trajectory_zip) as archive:
        names = sorted(name for name in archive.namelist() if name.endswith(".txt"))
        for name_index, name in enumerate(names):
            run_name = Path(name).stem
            data = _load_trajectory(archive, name)
            width_m = widths[run_name]
            directions = _track_directions(data)
            lane = _lane_summary(data, width_m, directions)
            speed_mean, speed_sd, speed_points = _speed_summary(data, width_m)
            scenes = _prediction_scenes(data, width_m, directions)
            held_out = name_index % 3 == 0
            if held_out:
                test_runs.append(run_name)
                test_scenes.extend(scenes)
            else:
                calibration_runs.append(run_name)
                calibration_scenes.extend(scenes)
            run_rows.append(
                {
                    "run": run_name,
                    "held_out": str(held_out).lower(),
                    "corridor_width_m": width_m,
                    **lane,
                    "mean_observed_speed_m_s": speed_mean,
                    "observed_speed_sd_m_s": speed_sd,
                    "speed_observations": float(speed_points),
                    "prediction_scenes": float(len(scenes)),
                }
            )

    fitted, grid_rows = _fit_small_grid(calibration_scenes)
    baseline_error, test_points = _prediction_error(test_scenes, None)
    paper_error, _ = _prediction_error(test_scenes, PAPER_PARAMS)
    fitted_error, _ = _prediction_error(test_scenes, fitted)
    calibration_baseline, calibration_points = _prediction_error(
        calibration_scenes, None
    )
    calibration_paper, _ = _prediction_error(calibration_scenes, PAPER_PARAMS)
    calibration_fitted, _ = _prediction_error(calibration_scenes, fitted)
    prediction_rows: list[dict[str, float | str]] = [
        {
            "model": "constant_velocity",
            "calibration_mean_position_error_m": calibration_baseline,
            "held_out_mean_position_error_m": baseline_error,
            "calibration_points": float(calibration_points),
            "held_out_points": float(test_points),
            "tau_s": "",
            "V0_m2_s2": "",
            "sigma_m": "",
        },
        {
            "model": "paper_1995",
            "calibration_mean_position_error_m": calibration_paper,
            "held_out_mean_position_error_m": paper_error,
            "calibration_points": float(calibration_points),
            "held_out_points": float(test_points),
            "tau_s": PAPER_PARAMS.relaxation_time_s,
            "V0_m2_s2": PAPER_PARAMS.pedestrian_potential_m2_s2,
            "sigma_m": PAPER_PARAMS.pedestrian_range_m,
        },
        {
            "model": "fitted_small_grid",
            "calibration_mean_position_error_m": calibration_fitted,
            "held_out_mean_position_error_m": fitted_error,
            "calibration_points": float(calibration_points),
            "held_out_points": float(test_points),
            "tau_s": fitted.relaxation_time_s,
            "V0_m2_s2": fitted.pedestrian_potential_m2_s2,
            "sigma_m": fitted.pedestrian_range_m,
        },
    ]

    destination = _new_output_directory("empirical_bidirectional", 0)
    _write_csv(destination / "empirical_run_metrics.csv", run_rows)
    _write_csv(destination / "prediction_comparison.csv", prediction_rows)
    _write_csv(destination / "fit_grid.csv", grid_rows)
    (destination / "manifest.json").write_text(
        json.dumps(
            {
                "schema_version": 1,
                "project": "helbing_molnar_1995",
                "experiment": "empirical_bidirectional",
                "dataset": {
                    "title": metadata["experiment"]["title"],
                    "doi": "10.34735/ped.2009.11",
                    "license": "CC BY 4.0",
                    "trajectory_sha256": _sha256(trajectory_zip),
                    "metadata_sha256": _sha256(metadata_path),
                },
                "calibration_runs": calibration_runs,
                "held_out_runs": test_runs,
                "prediction_horizon_s": 1.0 / FPS,
                "git_commit": _git_value("rev-parse", "HEAD"),
                "git_worktree_dirty": bool(_git_value("status", "--porcelain")),
                "source_tree_sha256": _source_digest(),
                "limitations": [
                    "Observed velocity proxies the latent preferred velocity.",
                    "Desired direction uses the full trajectory endpoint trend.",
                    "The one-frame horizon strongly favors constant velocity.",
                    (
                        "This experiment postdates and does not reconstruct the "
                        "1995 protocol."
                    ),
                ],
            },
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )
    from social_physics.social_force_1995.plots import plot_empirical_check

    plot_empirical_check(destination)
    return destination
