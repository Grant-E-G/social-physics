"""Figures regenerated exclusively from saved CSV and manifest data."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np

from social_physics.visualization import DEFAULT_STYLE, plot_context, save_figure


def _read_numeric_csv(path: Path) -> np.ndarray[Any, np.dtype[Any]]:
    data = np.genfromtxt(path, delimiter=",", names=True, dtype=float)
    return np.atleast_1d(data)


def _trajectory_by_agent(data: np.ndarray[Any, np.dtype[Any]]) -> dict[int, Any]:
    grouped: dict[int, list[Any]] = defaultdict(list)
    for row in data:
        grouped[int(row["agent_id"])].append(row)
    return grouped


def plot_run(run_directory: Path) -> list[Path]:
    """Regenerate every simulation plot using only persisted artifacts."""

    manifest = json.loads((run_directory / "manifest.json").read_text())
    trajectories = _read_numeric_csv(run_directory / "trajectories.csv")
    metrics = _read_numeric_csv(run_directory / "metrics.csv")
    figures = run_directory / "figures"
    sources = ["trajectories.csv", "metrics.csv", "manifest.json"]
    written: list[Path] = []
    experiment = manifest["experiment"]

    with plot_context():
        figure, axis = plt.subplots()
        final_time = float(np.max(trajectories["time_s"]))
        final = trajectories[np.isclose(trajectories["time_s"], final_time)]
        rightward = final["desired_vx_m_s"] > 0
        axis.scatter(
            final["x_m"][rightward],
            final["y_m"][rightward],
            s=32,
            color=DEFAULT_STYLE.positive,
            label="desired direction: right",
            alpha=0.85,
        )
        axis.scatter(
            final["x_m"][~rightward],
            final["y_m"][~rightward],
            s=32,
            facecolors="none",
            edgecolors=DEFAULT_STYLE.negative,
            label="desired direction: left",
        )
        geometry = manifest["geometry"]
        if experiment == "lane_formation":
            axis.set(xlim=(0, geometry["length_m"]), ylim=(0, geometry["width_m"]))
        else:
            axis.set(
                xlim=(-geometry["length_m"] / 2, geometry["length_m"] / 2),
                ylim=(-geometry["width_m"] / 2, geometry["width_m"] / 2),
            )
            half_width = geometry["width_m"] / 2
            half_door = geometry["door_width_m"] / 2
            axis.plot([0, 0], [-half_width, -half_door], color="black", linewidth=4)
            axis.plot([0, 0], [half_door, half_width], color="black", linewidth=4)
        axis.set(
            title=f"{experiment.replace('_', ' ').title()} at t={final_time:g} s",
            xlabel="x (m)",
            ylabel="y (m)",
            aspect="equal",
        )
        axis.legend(loc="best")
        written += save_figure(
            figure,
            figures / "snapshot",
            description="Final sampled agent positions, colored by desired direction.",
            sources=sources,
            metadata={"experiment": experiment, "time_s": final_time},
        )
        plt.close(figure)

        figure, axis = plt.subplots()
        grouped = _trajectory_by_agent(trajectories)
        length = float(geometry["length_m"])
        for rows in grouped.values():
            x = np.array([row["x_m"] for row in rows])
            y = np.array([row["y_m"] for row in rows])
            if experiment == "lane_formation":
                jumps = np.flatnonzero(np.abs(np.diff(x)) > length / 2)
                x = x.astype(float)
                y = y.astype(float)
                x[jumps + 1] = np.nan
                y[jumps + 1] = np.nan
            color = (
                DEFAULT_STYLE.positive
                if rows[0]["desired_vx_m_s"] > 0
                else DEFAULT_STYLE.negative
            )
            axis.plot(x, y, color=color, alpha=0.25, linewidth=0.9)
        axis.set(title="Sampled trajectories", xlabel="x (m)", ylabel="y (m)")
        axis.set_aspect("equal")
        written += save_figure(
            figure,
            figures / "trajectories",
            description="Sampled paths; color indicates desired walking direction.",
            sources=sources,
            metadata={"experiment": experiment},
        )
        plt.close(figure)

        if experiment == "lane_formation":
            figure, axes = plt.subplots(2, 1, sharex=True, figsize=(7.2, 6.2))
            axes[0].plot(
                metrics["time_s"],
                metrics["lane_count"],
                color=DEFAULT_STYLE.reference,
                alpha=0.7,
                label="bin sign runs",
            )
            axes[0].plot(
                metrics["time_s"],
                metrics["kernel_lane_count"],
                color=DEFAULT_STYLE.positive,
                label="kernel profile",
            )
            axes[0].set(ylabel="estimated lanes", title="Lane organization over time")
            axes[0].legend()
            axes[1].plot(
                metrics["time_s"],
                metrics["lane_order"],
                color=DEFAULT_STYLE.reference,
                alpha=0.7,
                label="bin order",
            )
            axes[1].plot(
                metrics["time_s"],
                metrics["kernel_lane_order"],
                color=DEFAULT_STYLE.accent,
                label="kernel order",
            )
            axes[1].set(xlabel="time (s)", ylabel="local order", ylim=(0, 1.02))
            axes[1].legend()
            written += save_figure(
                figure,
                figures / "lane_metrics",
                description=(
                    "Transparent transverse-bin lane count and local alignment metric."
                ),
                sources=sources,
                metadata={
                    "estimators": [
                        "direction-sign runs in 0.5 m bins",
                        "sign runs in a 0.5 m Gaussian-kernel direction profile",
                    ]
                },
            )
            plt.close(figure)
        else:
            figure, axes = plt.subplots(2, 1, sharex=True, figsize=(7.2, 6.2))
            axes[0].step(
                metrics["time_s"],
                metrics["signed_flux_per_s"],
                where="post",
                color=DEFAULT_STYLE.accent,
            )
            axes[0].axhline(0.0, color=DEFAULT_STYLE.reference, linewidth=1)
            axes[0].set(ylabel="signed crossings/s", title="Doorway flow direction")
            axes[1].plot(
                metrics["time_s"],
                metrics["cumulative_positive"],
                color=DEFAULT_STYLE.positive,
                label="left to right",
            )
            axes[1].plot(
                metrics["time_s"],
                metrics["cumulative_negative"],
                color=DEFAULT_STYLE.negative,
                label="right to left",
            )
            axes[1].set(xlabel="time (s)", ylabel="cumulative crossings")
            axes[1].legend()
            written += save_figure(
                figure,
                figures / "doorway_flux",
                description=(
                    "Signed sample-to-sample flux and cumulative crossings at x=0."
                ),
                sources=sources,
                metadata={"positive_direction": "left to right"},
            )
            plt.close(figure)
    return written


def plot_lane_sweep(run_directory: Path) -> list[Path]:
    rows = list(csv.DictReader((run_directory / "sweep_metrics.csv").open()))
    groups: dict[tuple[bool, float], dict[float, list[float]]] = defaultdict(
        lambda: defaultdict(list)
    )
    for row in rows:
        key = (
            bool(float(row.get("periodic_x", "0"))),
            float(row.get("integration_dt_s", "0")),
        )
        groups[key][float(row["width_m"])].append(
            float(row["mean_kernel_lane_count_final_quarter"])
        )
    with plot_context():
        figure, axis = plt.subplots()
        all_widths: list[float] = []
        for (periodic, dt), by_width in sorted(groups.items()):
            widths = np.array(sorted(by_width))
            all_widths.extend(widths.tolist())
            means = np.array([np.mean(by_width[width]) for width in widths])
            deviations = np.array(
                [
                    np.std(by_width[width], ddof=1) if len(by_width[width]) > 1 else 0.0
                    for width in widths
                ]
            )
            boundary = "periodic" if periodic else "random reentry"
            axis.errorbar(
                widths,
                means,
                yerr=deviations,
                marker="o",
                capsize=4,
                label=f"{boundary}, dt={dt:g} s",
            )
        minimum_width = min(all_widths)
        maximum_width = max(all_widths)
        dense_widths = np.linspace(minimum_width, maximum_width, 100)
        axis.plot(
            dense_widths,
            0.36 * dense_widths + 0.59,
            linestyle="--",
            color=DEFAULT_STYLE.reference,
            label="paper relation (reference)",
        )
        axis.set(
            title="Lane count versus corridor width",
            xlabel="corridor width (m)",
            ylabel="mean estimated lane count",
        )
        axis.legend()
        written = save_figure(
            figure,
            run_directory / "figures" / "lane_width_sweep",
            description=(
                "Seed variation in simulated lane estimates and the published relation."
            ),
            sources=["sweep_metrics.csv", "manifest.json", "runs/*/metrics.csv"],
            metadata={"error_bar": "sample standard deviation across seeds"},
        )
        plt.close(figure)
    return written


def plot_lane_estimator_validation(output_directory: Path) -> list[Path]:
    data = _read_numeric_csv(output_directory / "validation_summary.csv")
    with plot_context():
        figure, axes = plt.subplots(1, 2, figsize=(9.2, 4.2))
        axes[0].plot(
            data["true_lane_count"],
            data["bin_accuracy"],
            marker="o",
            color=DEFAULT_STYLE.reference,
            label="bin sign runs",
        )
        axes[0].plot(
            data["true_lane_count"],
            data["kernel_accuracy"],
            marker="o",
            color=DEFAULT_STYLE.positive,
            label="kernel profile",
        )
        axes[0].set(
            title="Exact-count accuracy",
            xlabel="known lane count",
            ylabel="fraction exact",
            ylim=(-0.02, 1.02),
        )
        axes[0].legend()
        axes[1].plot(
            data["true_lane_count"],
            data["bin_mean_absolute_error"],
            marker="o",
            color=DEFAULT_STYLE.reference,
            label="bin sign runs",
        )
        axes[1].plot(
            data["true_lane_count"],
            data["kernel_mean_absolute_error"],
            marker="o",
            color=DEFAULT_STYLE.positive,
            label="kernel profile",
        )
        axes[1].set(
            title="Count error",
            xlabel="known lane count",
            ylabel="mean absolute error",
            ylim=(0, None),
        )
        axes[1].legend()
        written = save_figure(
            figure,
            output_directory / "figures" / "lane_estimator_validation",
            description=(
                "Estimator accuracy on jittered synthetic scenes with known lane "
                "membership and five percent direction-label noise."
            ),
            sources=[
                "validation_trials.csv",
                "validation_summary.csv",
                "manifest.json",
            ],
            metadata={"scope": "synthetic construct validation"},
        )
        plt.close(figure)
    return written


def plot_door_sweep(run_directory: Path) -> list[Path]:
    rows = list(csv.DictReader((run_directory / "sweep_metrics.csv").open()))
    grouped: dict[tuple[int, float], list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[
            (int(float(row["agents_per_direction"])), float(row["door_width_m"]))
        ].append(row)
    populations = sorted({key[0] for key in grouped})
    widths = sorted({key[1] for key in grouped})
    with plot_context():
        figure, axes = plt.subplots(1, 3, figsize=(12.0, 4.2), sharex=True)
        for population in populations:
            throughput = []
            switches = []
            artifact_rate = []
            throughput_error = []
            switches_error = []
            for width in widths:
                selected = grouped[(population, width)]
                throughput_values = np.array(
                    [float(row["throughput_per_s"]) for row in selected]
                )
                switch_values = np.array(
                    [float(row["direction_switches"]) for row in selected]
                )
                throughput.append(float(np.mean(throughput_values)))
                switches.append(float(np.mean(switch_values)))
                artifact_rate.append(
                    float(
                        np.mean(
                            [float(row["barrier_crossings"]) > 0 for row in selected]
                        )
                    )
                )
                throughput_error.append(
                    float(np.std(throughput_values, ddof=1))
                    if len(selected) > 1
                    else 0.0
                )
                switches_error.append(
                    float(np.std(switch_values, ddof=1)) if len(selected) > 1 else 0.0
                )
            label = f"{population} agents/direction"
            axes[0].errorbar(
                widths,
                throughput,
                yerr=throughput_error,
                marker="o",
                capsize=3,
                label=label,
            )
            axes[1].errorbar(
                widths,
                switches,
                yerr=switches_error,
                marker="o",
                capsize=3,
                label=label,
            )
            axes[2].plot(widths, artifact_rate, marker="o", label=label)
        axes[0].set(title="Aperture throughput", ylabel="crossings/s")
        axes[1].set(title="Direction changes", ylabel="switches per run")
        axes[2].set(
            title="Barrier-crossing artifacts",
            ylabel="fraction of seeds",
            ylim=(-0.02, 1.02),
        )
        for axis in axes:
            axis.set_xlabel("door width (m)")
        axes[0].legend()
        written = save_figure(
            figure,
            run_directory / "figures" / "doorway_sensitivity",
            description=(
                "Seed means and standard deviations for doorway throughput and "
                "direction switches, plus the fraction of runs with sampled wall "
                "tunneling."
            ),
            sources=[
                "sweep_metrics.csv",
                "manifest.json",
                "runs/*/metrics.csv",
                "runs/*/audit.json",
            ],
            metadata={"error_bar": "sample standard deviation across seeds"},
        )
        plt.close(figure)
    return written


def plot_empirical_check(output_directory: Path) -> list[Path]:
    run_data = _read_numeric_csv(output_directory / "empirical_run_metrics.csv")
    prediction_rows = list(
        csv.DictReader((output_directory / "prediction_comparison.csv").open())
    )
    with plot_context():
        figure, axes = plt.subplots(1, 2, figsize=(10.0, 4.4))
        for width in sorted(set(run_data["corridor_width_m"])):
            selected = run_data[np.isclose(run_data["corridor_width_m"], width)]
            axes[0].scatter(
                selected["mean_pedestrians_in_frame"],
                selected["mean_kernel_lane_order"],
                s=48,
                label=f"{width:g} m corridor",
                alpha=0.8,
            )
        axes[0].set(
            title="Observed transverse organization",
            xlabel="mean pedestrians in sampled frame",
            ylabel="mean kernel lane order",
            ylim=(0, 1),
        )
        axes[0].legend()
        models = [row["model"] for row in prediction_rows]
        errors = [
            float(row["held_out_mean_position_error_m"]) for row in prediction_rows
        ]
        colors = [
            DEFAULT_STYLE.reference,
            DEFAULT_STYLE.negative,
            DEFAULT_STYLE.positive,
        ]
        axes[1].bar(models, errors, color=colors)
        axes[1].set(
            title="Held-out one-frame prediction",
            ylabel="mean position error (m)",
        )
        axes[1].tick_params(axis="x", rotation=20)
        written = save_figure(
            figure,
            output_directory / "figures" / "empirical_check",
            description=(
                "Observed lane order across Juelich bidirectional corridor runs and "
                "held-out 1/16-second prediction error for three models."
            ),
            sources=[
                "empirical_run_metrics.csv",
                "prediction_comparison.csv",
                "manifest.json",
            ],
            metadata={
                "dataset_doi": "10.34735/ped.2009.11",
                "license": "CC BY 4.0",
            },
        )
        plt.close(figure)
    return written


def plot_convergence(output_directory: Path) -> list[Path]:
    data = _read_numeric_csv(output_directory / "convergence.csv")
    with plot_context():
        figure, axis = plt.subplots()
        axis.loglog(
            data["integration_dt_s"],
            data["final_position_error_m"],
            marker="o",
            color=DEFAULT_STYLE.positive,
            label="position error",
        )
        axis.loglog(
            data["integration_dt_s"],
            data["final_velocity_error_m_s"],
            marker="s",
            color=DEFAULT_STYLE.negative,
            label="velocity error",
        )
        axis.set(
            title="Relaxation-only timestep convergence",
            xlabel="integration timestep (s)",
            ylabel="absolute final error",
        )
        axis.legend()
        written = save_figure(
            figure,
            output_directory / "figures" / "timestep_convergence",
            description=(
                "Euler errors against the analytic relaxation solution at t=2 s."
            ),
            sources=["convergence.csv", "audit.json"],
        )
        plt.close(figure)
    return written
