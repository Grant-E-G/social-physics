"""Configuration, auditable outputs, and experiment orchestration."""

from __future__ import annotations

import csv
import hashlib
import json
import platform
import subprocess
from dataclasses import asdict
from datetime import datetime, timezone
from itertools import pairwise
from pathlib import Path
from typing import Any, cast

import numpy as np

from social_physics import __version__
from social_physics.social_force_1995.metrics import (
    doorway_time_series,
    lane_time_series,
    minimum_pair_distance,
    minimum_wall_distance,
    synthetic_lane_validation,
)
from social_physics.social_force_1995.model import PAPER_PARAMS, Params
from social_physics.social_force_1995.simulate import (
    Geometry,
    SimulationResult,
    corridor_geometry,
    doorway_geometry,
    doorway_initial_state,
    lane_initial_state,
    simulate,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
PROJECT_ROOT = REPOSITORY_ROOT / "projects" / "helbing_molnar_1995"


def _display_path(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(REPOSITORY_ROOT))
    except ValueError:
        return str(path.resolve())


def _source_digest() -> str:
    """Identify the exact Python source tree even when Git is dirty."""

    digest = hashlib.sha256()
    source_root = REPOSITORY_ROOT / "src"
    for path in sorted(source_root.rglob("*.py")):
        digest.update(str(path.relative_to(REPOSITORY_ROOT)).encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


def load_config(path: Path) -> dict[str, Any]:
    config = cast(dict[str, Any], json.loads(path.read_text()))
    required = {
        "experiment",
        "seed",
        "integration_dt_s",
        "duration_s",
        "sample_every_steps",
        "geometry",
        "parameters",
    }
    missing = required - config.keys()
    if missing:
        raise ValueError(f"Configuration is missing: {', '.join(sorted(missing))}")
    return config


def _git_value(*arguments: str) -> str:
    try:
        return subprocess.run(
            ["git", *arguments],
            cwd=REPOSITORY_ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unavailable"


def _new_output_directory(experiment: str, seed: int) -> Path:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = PROJECT_ROOT / "outputs" / f"{timestamp}_{experiment}_seed{seed:04d}"
    destination.mkdir(parents=True, exist_ok=False)
    return destination


def _parameter_differences(params: Params) -> dict[str, dict[str, float]]:
    paper = asdict(PAPER_PARAMS)
    actual = asdict(params)
    return {
        key: {"paper": paper[key], "run": value}
        for key, value in actual.items()
        if value != paper[key]
    }


def _assumptions(experiment: str, geometry: dict[str, Any]) -> list[str]:
    common = [
        "Semi-implicit Euler integration; the paper does not state an integrator.",
        "The integration timestep is independent of Eq. (4)'s 2 s look-ahead.",
        "The Eq. (10) fluctuation term is zero, matching the reported simulations.",
        (
            "Attraction is omitted because Eq. (6) has no specified potential "
            "and the paper simulations omit it."
        ),
        "Agents are points; the paper's exponential potential has no hard core.",
    ]
    if experiment == "lane_formation":
        boundary = (
            "A fixed balanced population is periodic along x."
            if geometry.get("periodic_x", False)
            else (
                "A fixed balanced population is randomly respawned at its entry "
                "end after exiting; the paper's arrival process is unspecified."
            )
        )
        return [
            *common,
            boundary,
            (
                "Lane count is the number of direction-sign runs across 0.5 m "
                "transverse bins."
            ),
        ]
    return [
        *common,
        (
            "The centered doorway and fixed opposing populations are added "
            "geometry/protocol choices."
        ),
        "Agents are not respawned after crossing.",
    ]


def _build_experiment(
    config: dict[str, Any], params: Params
) -> tuple[Geometry, SimulationResult]:
    geometry_config = config["geometry"]
    rng = np.random.default_rng(int(config["seed"]))
    experiment = str(config["experiment"])
    if experiment == "lane_formation":
        geometry = corridor_geometry(
            float(geometry_config["length_m"]),
            float(geometry_config["width_m"]),
            periodic_x=bool(geometry_config.get("periodic_x", False)),
        )
        initial = lane_initial_state(
            rng, geometry, float(geometry_config["density_per_m2"]), params
        )
    elif experiment == "alternating_doorway":
        geometry = doorway_geometry(
            float(geometry_config["length_m"]),
            float(geometry_config["width_m"]),
            float(geometry_config["door_width_m"]),
        )
        initial = doorway_initial_state(
            rng, geometry, int(geometry_config["agents_per_direction"]), params
        )
    else:
        raise ValueError(f"Unknown simulation experiment: {experiment}")
    result = simulate(
        initial,
        geometry,
        duration_s=float(config["duration_s"]),
        integration_dt_s=float(config["integration_dt_s"]),
        sample_every_steps=int(config["sample_every_steps"]),
        params=params,
        rng=rng,
    )
    return geometry, result


def _write_trajectories(destination: Path, result: SimulationResult) -> None:
    fields = [
        "time_s",
        "agent_id",
        "x_m",
        "y_m",
        "preferred_vx_m_s",
        "preferred_vy_m_s",
        "vx_m_s",
        "vy_m_s",
        "desired_vx_m_s",
        "desired_vy_m_s",
        "desired_force_x_m_s2",
        "desired_force_y_m_s2",
        "pedestrian_force_x_m_s2",
        "pedestrian_force_y_m_s2",
        "wall_force_x_m_s2",
        "wall_force_y_m_s2",
    ]
    with destination.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(fields)
        desired_velocity = result.desired_speeds[:, None] * result.desired_directions
        for time_index, time_s in enumerate(result.times_s):
            for agent_id in range(len(result.desired_speeds)):
                writer.writerow(
                    [
                        float(time_s),
                        agent_id,
                        *result.positions[time_index, agent_id],
                        *result.preferred_velocities[time_index, agent_id],
                        *result.realized_velocities[time_index, agent_id],
                        *desired_velocity[agent_id],
                        *result.desired_forces[time_index, agent_id],
                        *result.pedestrian_forces[time_index, agent_id],
                        *result.wall_forces[time_index, agent_id],
                    ]
                )


def _write_metrics(destination: Path, rows: list[dict[str, float]]) -> None:
    with destination.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _run_diagnostics(
    result: SimulationResult, geometry: Geometry, params: Params
) -> dict[str, Any]:
    periodic = geometry.length_m if geometry.periodic_x else None
    minimum_distance = min(
        minimum_pair_distance(snapshot, periodic_length_m=periodic)
        for snapshot in result.positions
    )
    minimum_border_distance = min(
        minimum_wall_distance(snapshot, geometry.wall_segments)
        for snapshot in result.positions
    )
    realized_speeds = np.linalg.norm(result.realized_velocities, axis=-1)
    maximum = params.maximum_speed_factor * result.desired_speeds[None, :]
    diagnostics = {
        "all_values_finite": bool(
            all(
                np.all(np.isfinite(array))
                for array in (
                    result.positions,
                    result.preferred_velocities,
                    result.realized_velocities,
                    result.desired_forces,
                    result.pedestrian_forces,
                    result.wall_forces,
                )
            )
        ),
        "speed_cap_respected": bool(np.all(realized_speeds <= maximum + 1e-10)),
        "maximum_realized_speed_m_s": float(np.max(realized_speeds)),
        "minimum_sampled_pair_distance_m": minimum_distance,
        "minimum_sampled_wall_distance_m": minimum_border_distance,
        "near_overlap_warning": minimum_distance < 0.1,
        "near_wall_warning": minimum_border_distance < 0.02,
        "note": (
            "Distances and crossings use saved samples, not continuous-time "
            "collision checks."
        ),
    }
    if geometry.door_width_m is not None:
        doorway_rows = doorway_time_series(result, geometry.door_width_m)
        diagnostics["sampled_barrier_crossings"] = int(
            sum(row["barrier_crossings"] for row in doorway_rows)
        )
    return diagnostics


def run_config(
    config_path: Path,
    output_directory: Path | None = None,
    *,
    make_figures: bool = True,
) -> Path:
    config_path = config_path.resolve()
    config = load_config(config_path)
    params = Params(**config["parameters"])
    experiment = str(config["experiment"])
    seed = int(config["seed"])
    destination = output_directory or _new_output_directory(experiment, seed)
    destination.mkdir(parents=True, exist_ok=True)

    manifest = {
        "schema_version": 1,
        "project": "helbing_molnar_1995",
        "experiment": experiment,
        "seed": seed,
        "integration_dt_s": config["integration_dt_s"],
        "duration_s": config["duration_s"],
        "sample_every_steps": config["sample_every_steps"],
        "parameters": params.to_dict(),
        "paper_parameter_differences": _parameter_differences(params),
        "geometry": config["geometry"],
        "assumptions": _assumptions(experiment, config["geometry"]),
        "source_config": _display_path(config_path),
        "git_commit": _git_value("rev-parse", "HEAD"),
        "git_worktree_dirty": bool(_git_value("status", "--porcelain")),
        "source_tree_sha256": _source_digest(),
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "social_physics": __version__,
            "platform": platform.platform(),
        },
    }
    (destination / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    geometry, result = _build_experiment(config, params)
    _write_trajectories(destination / "trajectories.csv", result)
    if experiment == "lane_formation":
        rows = lane_time_series(result, geometry.width_m)
    else:
        assert geometry.door_width_m is not None
        rows = doorway_time_series(result, geometry.door_width_m)
    _write_metrics(destination / "metrics.csv", rows)
    diagnostics = _run_diagnostics(result, geometry, params)
    (destination / "audit.json").write_text(
        json.dumps(diagnostics, indent=2, sort_keys=True) + "\n"
    )

    if make_figures:
        from social_physics.social_force_1995.plots import plot_run

        plot_run(destination)
    return destination


def run_lane_estimator_validation(seed: int = 2026) -> Path:
    """Benchmark both lane metrics against randomized scenes with known truth."""

    destination = _new_output_directory("lane_estimator_validation", seed)
    rows = synthetic_lane_validation(seed=seed)
    _write_metrics(destination / "validation_trials.csv", rows)
    summary: list[dict[str, float]] = []
    for truth in sorted({int(row["true_lane_count"]) for row in rows}):
        selected = [row for row in rows if int(row["true_lane_count"]) == truth]
        bin_errors = np.array(
            [row["bin_lane_count"] - row["true_lane_count"] for row in selected]
        )
        kernel_errors = np.array(
            [row["kernel_lane_count"] - row["true_lane_count"] for row in selected]
        )
        summary.append(
            {
                "true_lane_count": float(truth),
                "trials": float(len(selected)),
                "bin_accuracy": float(np.mean(bin_errors == 0.0)),
                "bin_mean_absolute_error": float(np.mean(np.abs(bin_errors))),
                "kernel_accuracy": float(np.mean(kernel_errors == 0.0)),
                "kernel_mean_absolute_error": float(np.mean(np.abs(kernel_errors))),
            }
        )
    _write_metrics(destination / "validation_summary.csv", summary)
    (destination / "manifest.json").write_text(
        json.dumps(
            {
                "schema_version": 1,
                "project": "helbing_molnar_1995",
                "experiment": "lane_estimator_validation",
                "seed": seed,
                "trials_per_lane_count": 40,
                "known_lane_counts": list(range(1, 7)),
                "agents_per_lane": 24,
                "label_noise": 0.05,
                "git_commit": _git_value("rev-parse", "HEAD"),
                "git_worktree_dirty": bool(_git_value("status", "--porcelain")),
                "source_tree_sha256": _source_digest(),
                "scope": (
                    "Synthetic construct validation only; it does not establish "
                    "validity on simulated or observed pedestrian scenes."
                ),
            },
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )
    from social_physics.social_force_1995.plots import plot_lane_estimator_validation

    plot_lane_estimator_validation(destination)
    return destination


def run_lane_sweep(config_path: Path) -> Path:
    """Run each width/seed, retaining raw child runs and one summary."""

    sweep = json.loads(config_path.read_text())
    required = {"widths_m", "seeds", "geometry", "parameters"}
    if missing := required - sweep.keys():
        raise ValueError(
            f"Sweep configuration is missing: {', '.join(sorted(missing))}"
        )
    destination = _new_output_directory("lane_width_sweep", int(sweep["seed"]))
    summary: list[dict[str, float]] = []
    periodic_values = sweep.get(
        "periodic_x_values", [bool(sweep["geometry"].get("periodic_x", False))]
    )
    integration_dts = sweep.get("integration_dts_s", [sweep["integration_dt_s"]])
    base_sample_interval = float(sweep.get("sample_interval_s", 0.5))
    for periodic_x in periodic_values:
        for integration_dt in integration_dts:
            for width in sweep["widths_m"]:
                for seed in sweep["seeds"]:
                    child_config = dict(sweep)
                    child_config["experiment"] = "lane_formation"
                    child_config["seed"] = int(seed)
                    child_config["integration_dt_s"] = float(integration_dt)
                    child_config["sample_every_steps"] = max(
                        1, round(base_sample_interval / float(integration_dt))
                    )
                    child_config["geometry"] = {
                        **sweep["geometry"],
                        "width_m": float(width),
                        "periodic_x": bool(periodic_x),
                    }
                    label = (
                        f"periodic{int(bool(periodic_x))}_dt{float(integration_dt):g}_"
                        f"width{float(width):g}_seed{int(seed):04d}"
                    )
                    temporary = destination / f"config_{label}.json"
                    temporary.write_text(json.dumps(child_config, indent=2) + "\n")
                    child = destination / "runs" / label
                    run_config(temporary, child, make_figures=False)
                    metric_rows = list(csv.DictReader((child / "metrics.csv").open()))
                    tail = metric_rows[max(0, len(metric_rows) * 3 // 4) :]
                    diagnostics = json.loads((child / "audit.json").read_text())
                    summary.append(
                        {
                            "width_m": float(width),
                            "seed": float(seed),
                            "periodic_x": float(bool(periodic_x)),
                            "integration_dt_s": float(integration_dt),
                            "mean_lane_count_final_quarter": float(
                                np.mean([float(row["lane_count"]) for row in tail])
                            ),
                            "mean_lane_order_final_quarter": float(
                                np.mean([float(row["lane_order"]) for row in tail])
                            ),
                            "mean_kernel_lane_count_final_quarter": float(
                                np.mean(
                                    [float(row["kernel_lane_count"]) for row in tail]
                                )
                            ),
                            "mean_kernel_lane_order_final_quarter": float(
                                np.mean(
                                    [float(row["kernel_lane_order"]) for row in tail]
                                )
                            ),
                            "minimum_sampled_pair_distance_m": float(
                                diagnostics["minimum_sampled_pair_distance_m"]
                            ),
                        }
                    )
    _write_metrics(destination / "sweep_metrics.csv", summary)
    (destination / "manifest.json").write_text(
        json.dumps(
            {
                "schema_version": 1,
                "project": "helbing_molnar_1995",
                "experiment": "lane_width_sweep",
                "source_config": _display_path(config_path),
                "configuration": sweep,
                "git_commit": _git_value("rev-parse", "HEAD"),
                "git_worktree_dirty": bool(_git_value("status", "--porcelain")),
                "source_tree_sha256": _source_digest(),
                "widths_m": sweep["widths_m"],
                "seeds": sweep["seeds"],
                "paper_relation": "N(W) = 0.36 m^-1 W + 0.59",
                "child_runs": "runs/",
            },
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )
    from social_physics.social_force_1995.plots import plot_lane_sweep

    plot_lane_sweep(destination)
    return destination


def _door_switch_count(metric_rows: list[dict[str, float]]) -> int:
    signs = [
        int(np.sign(row["signed_flux_per_s"]))
        for row in metric_rows
        if row["signed_flux_per_s"] != 0.0
    ]
    return sum(current != previous for previous, current in pairwise(signs))


def run_door_sweep(config_path: Path) -> Path:
    """Sweep doorway width, group size, and seed while retaining raw child runs."""

    sweep = cast(dict[str, Any], json.loads(config_path.read_text()))
    required = {"door_widths_m", "agents_per_directions", "seeds", "geometry"}
    if missing := required - sweep.keys():
        raise ValueError(
            f"Door sweep configuration is missing: {', '.join(sorted(missing))}"
        )
    destination = _new_output_directory("doorway_sweep", int(sweep["seed"]))
    summary: list[dict[str, float]] = []
    for door_width in sweep["door_widths_m"]:
        for agents_per_direction in sweep["agents_per_directions"]:
            for seed in sweep["seeds"]:
                child_config = dict(sweep)
                child_config["experiment"] = "alternating_doorway"
                child_config["seed"] = int(seed)
                child_config["geometry"] = {
                    **sweep["geometry"],
                    "door_width_m": float(door_width),
                    "agents_per_direction": int(agents_per_direction),
                    "periodic_x": False,
                }
                label = (
                    f"width{float(door_width):g}_agents{int(agents_per_direction):02d}_"
                    f"seed{int(seed):04d}"
                )
                temporary = destination / f"config_{label}.json"
                temporary.write_text(json.dumps(child_config, indent=2) + "\n")
                child = destination / "runs" / label
                run_config(temporary, child, make_figures=False)
                metric_rows = [
                    {key: float(value) for key, value in row.items()}
                    for row in csv.DictReader((child / "metrics.csv").open())
                ]
                diagnostics = json.loads((child / "audit.json").read_text())
                positive = metric_rows[-1]["cumulative_positive"]
                negative = metric_rows[-1]["cumulative_negative"]
                total = positive + negative
                summary.append(
                    {
                        "door_width_m": float(door_width),
                        "agents_per_direction": float(agents_per_direction),
                        "seed": float(seed),
                        "positive_crossings": positive,
                        "negative_crossings": negative,
                        "total_crossings": total,
                        "throughput_per_s": total / float(sweep["duration_s"]),
                        "direction_switches": float(_door_switch_count(metric_rows)),
                        "direction_imbalance": abs(positive - negative)
                        / max(total, 1.0),
                        "barrier_crossings": float(
                            diagnostics["sampled_barrier_crossings"]
                        ),
                        "minimum_pair_distance_m": float(
                            diagnostics["minimum_sampled_pair_distance_m"]
                        ),
                        "minimum_wall_distance_m": float(
                            diagnostics["minimum_sampled_wall_distance_m"]
                        ),
                    }
                )
    _write_metrics(destination / "sweep_metrics.csv", summary)
    (destination / "manifest.json").write_text(
        json.dumps(
            {
                "schema_version": 1,
                "project": "helbing_molnar_1995",
                "experiment": "doorway_sweep",
                "source_config": _display_path(config_path),
                "configuration": sweep,
                "git_commit": _git_value("rev-parse", "HEAD"),
                "git_worktree_dirty": bool(_git_value("status", "--porcelain")),
                "source_tree_sha256": _source_digest(),
                "child_runs": "runs/",
            },
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )
    from social_physics.social_force_1995.plots import plot_door_sweep

    plot_door_sweep(destination)
    return destination
