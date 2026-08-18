"""One-command interface for simulations, audits, and figure regeneration."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from datetime import datetime, timezone
from pathlib import Path

from social_physics.social_force_1995.audit import write_audit
from social_physics.social_force_1995.empirical import run_empirical_check
from social_physics.social_force_1995.experiments import (
    PROJECT_ROOT,
    run_config,
    run_door_sweep,
    run_lane_estimator_validation,
    run_lane_sweep,
)
from social_physics.viewer import serve_viewer


def _dated_output(label: str) -> Path:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    return PROJECT_ROOT / "outputs" / f"{timestamp}_{label}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="social-physics",
        description="Auditable Helbing-Molnar social-force replication",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="run one JSON simulation config")
    run.add_argument("config", type=Path)
    sweep = commands.add_parser("lane-sweep", help="run a width/seed lane suite")
    sweep.add_argument("config", type=Path)
    door_sweep = commands.add_parser(
        "door-sweep", help="run a doorway width/population/seed suite"
    )
    door_sweep.add_argument("config", type=Path)
    replot = commands.add_parser("replot", help="regenerate figures from saved data")
    replot.add_argument("run_directory", type=Path)
    commands.add_parser("audit", help="run equation and numerical checks")
    commands.add_parser("explain", help="generate equation-level teaching figures")
    commands.add_parser(
        "validate-lanes", help="benchmark lane estimators on known synthetic scenes"
    )
    empirical = commands.add_parser(
        "empirical", help="evaluate against downloaded Juelich corridor trajectories"
    )
    empirical.add_argument("trajectory_zip", type=Path)
    empirical.add_argument("metadata", type=Path)
    visualize = commands.add_parser(
        "visualize", help="browse figures and play simulations in a local web app"
    )
    visualize.add_argument("output_directory", type=Path)
    visualize.add_argument("--host", default="127.0.0.1")
    visualize.add_argument("--port", type=int, default=8000)
    visualize.add_argument(
        "--no-open", action="store_true", help="do not open a browser automatically"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    arguments = build_parser().parse_args(argv)
    if arguments.command == "run":
        output = run_config(arguments.config)
    elif arguments.command == "lane-sweep":
        output = run_lane_sweep(arguments.config)
    elif arguments.command == "door-sweep":
        output = run_door_sweep(arguments.config)
    elif arguments.command == "validate-lanes":
        output = run_lane_estimator_validation()
    elif arguments.command == "empirical":
        output = run_empirical_check(arguments.trajectory_zip, arguments.metadata)
    elif arguments.command == "replot":
        from social_physics.social_force_1995.plots import plot_run

        plot_run(arguments.run_directory)
        output = arguments.run_directory
    elif arguments.command == "visualize":
        serve_viewer(
            arguments.output_directory,
            host=arguments.host,
            port=arguments.port,
            open_browser=not arguments.no_open,
        )
        return 0
    elif arguments.command == "audit":
        from social_physics.social_force_1995.plots import plot_convergence

        output = _dated_output("audit")
        audit = write_audit(output)
        plot_convergence(output)
        if not audit["passed"]:
            print(f"Audit failed; inspect {output / 'audit.json'}")
            return 1
    else:
        from social_physics.social_force_1995.explain import generate_explainers

        output = _dated_output("equation_explainers")
        generate_explainers(output)
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
