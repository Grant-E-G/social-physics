"""Equation-level teaching datasets and figures."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from social_physics.social_force_1995.model import (
    PAPER_PARAMS,
    Params,
    elliptical_distance,
    pedestrian_force,
    pedestrian_potential,
    perception_weight,
)
from social_physics.visualization import DEFAULT_STYLE, plot_context, save_figure


def _write_rows(path: Path, fields: list[str], rows: list[list[float]]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(fields)
        writer.writerows(rows)


def generate_explainers(
    output_directory: Path, params: Params = PAPER_PARAMS
) -> list[Path]:
    output_directory.mkdir(parents=True, exist_ok=True)
    figures = output_directory / "figures"
    written: list[Path] = []

    distances = np.linspace(0.05, 3.0, 180)
    interaction_rows = [
        [
            float(distance),
            float(pedestrian_potential(distance, params)),
            float(
                np.linalg.norm(
                    pedestrian_force(
                        np.array([distance, 0.0]), 0.0, np.array([1.0, 0.0]), params
                    )
                )
            ),
        ]
        for distance in distances
    ]
    _write_rows(
        output_directory / "interaction_curve.csv",
        ["distance_m", "potential_m2_s2", "force_m_s2"],
        interaction_rows,
    )

    coordinates = np.linspace(-3.0, 3.0, 61)
    geometry_rows: list[list[float]] = []
    for y in coordinates:
        for x in coordinates:
            relative = np.array([x, y])
            b = float(
                elliptical_distance(
                    relative,
                    params.desired_speed_mean_m_s,
                    np.array([1.0, 0.0]),
                    params,
                )
            )
            force = pedestrian_force(
                relative,
                params.desired_speed_mean_m_s,
                np.array([1.0, 0.0]),
                params,
            )
            geometry_rows.append(
                [x, y, b, float(pedestrian_potential(b, params)), force[0], force[1]]
            )
    _write_rows(
        output_directory / "elliptical_geometry.csv",
        ["x_m", "y_m", "b_m", "potential_m2_s2", "force_x_m_s2", "force_y_m_s2"],
        geometry_rows,
    )

    angles = np.linspace(-180.0, 180.0, 361)
    perception_rows = []
    for angle in angles:
        direction_to_source = np.array(
            [np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))]
        )
        force = -direction_to_source
        perception_rows.append(
            [angle, perception_weight(np.array([1.0, 0.0]), force, params)]
        )
    _write_rows(
        output_directory / "perception.csv",
        ["source_angle_deg", "weight"],
        perception_rows,
    )

    times = np.linspace(0.0, 3.0, 151)
    desired_speed = params.desired_speed_mean_m_s
    velocities = desired_speed * (1.0 - np.exp(-times / params.relaxation_time_s))
    _write_rows(
        output_directory / "relaxation.csv",
        ["time_s", "velocity_m_s", "desired_velocity_m_s"],
        [
            [float(time), float(velocity), desired_speed]
            for time, velocity in zip(times, velocities, strict=True)
        ],
    )
    (output_directory / "manifest.json").write_text(
        json.dumps(
            {
                "experiment": "equation_explainers",
                "parameters": params.to_dict(),
                "note": "Every figure is derived from the adjacent CSV files.",
            },
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )

    with plot_context():
        curve = np.asarray(interaction_rows)
        figure, axis_left = plt.subplots()
        axis_right = axis_left.twinx()
        axis_left.plot(
            curve[:, 0], curve[:, 1], color=DEFAULT_STYLE.positive, label="V(b)"
        )
        axis_right.plot(
            curve[:, 0], curve[:, 2], color=DEFAULT_STYLE.negative, label="|F(b)|"
        )
        axis_left.set(
            title="Exponential pair interaction",
            xlabel="separation b (m)",
            ylabel="potential (m²/s²)",
        )
        axis_right.set_ylabel("force magnitude (m/s²)")
        lines = axis_left.lines + axis_right.lines
        axis_left.legend(lines, [str(line.get_label()) for line in lines])
        written += save_figure(
            figure,
            figures / "interaction_curve",
            description="Eq. (13) pedestrian potential and stationary radial force.",
            sources=["interaction_curve.csv", "manifest.json"],
        )
        plt.close(figure)

        grid = np.asarray(geometry_rows)
        size = len(coordinates)
        x_grid = grid[:, 0].reshape(size, size)
        y_grid = grid[:, 1].reshape(size, size)
        b_grid = grid[:, 2].reshape(size, size)
        figure, axis = plt.subplots(figsize=(7.2, 6.0))
        contours = axis.contour(x_grid, y_grid, b_grid, levels=np.arange(0.5, 3.1, 0.5))
        axis.clabel(contours, inline=True, fontsize=8, fmt="b=%.1f m")
        skip = 4
        axis.quiver(
            x_grid[::skip, ::skip],
            y_grid[::skip, ::skip],
            grid[:, 4].reshape(size, size)[::skip, ::skip],
            grid[:, 5].reshape(size, size)[::skip, ::skip],
            color=DEFAULT_STYLE.negative,
            alpha=0.7,
        )
        axis.scatter(
            [0], [0], color=DEFAULT_STYLE.foreground, label="moving pedestrian β"
        )
        axis.arrow(0, 0, 0.8, 0, width=0.025, color=DEFAULT_STYLE.positive)
        axis.set(
            title="Elliptical look-ahead geometry",
            xlabel="relative x (m)",
            ylabel="relative y (m)",
            aspect="equal",
        )
        axis.legend()
        written += save_figure(
            figure,
            figures / "elliptical_geometry",
            description=(
                "Eq. (4) contours and Eq. (3) force around a right-moving pedestrian."
            ),
            sources=["elliptical_geometry.csv", "manifest.json"],
        )
        plt.close(figure)

        perception = np.asarray(perception_rows)
        figure, axis = plt.subplots(subplot_kw={"projection": "polar"})
        axis.plot(
            np.deg2rad(perception[:, 0]), perception[:, 1], color=DEFAULT_STYLE.accent
        )
        axis.set(title="Direction-dependent perception weight", rlim=(0, 1.1))
        written += save_figure(
            figure,
            figures / "perception_weight",
            description=(
                "Eqs. (7)-(8): full influence within +/-100 degrees and c outside."
            ),
            sources=["perception.csv", "manifest.json"],
        )
        plt.close(figure)

        figure, axis = plt.subplots()
        axis.plot(
            times, velocities, color=DEFAULT_STYLE.positive, label="actual velocity"
        )
        axis.axhline(
            desired_speed,
            color=DEFAULT_STYLE.reference,
            linestyle="--",
            label="desired velocity",
        )
        axis.set(
            title="Exponential relaxation toward desired velocity",
            xlabel="time (s)",
            ylabel="velocity (m/s)",
        )
        axis.legend()
        written += save_figure(
            figure,
            figures / "relaxation",
            description="Analytic interaction-free solution of Eq. (2) for τ=0.5 s.",
            sources=["relaxation.csv", "manifest.json"],
        )
        plt.close(figure)
    return written
