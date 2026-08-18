from __future__ import annotations

import json
from pathlib import Path

from social_physics.viewer import discover_runs, safe_output_path


def test_discover_runs_finds_nested_simulations_and_figures(tmp_path: Path) -> None:
    run = tmp_path / "sweep" / "runs" / "seed_1"
    figures = run / "figures"
    figures.mkdir(parents=True)
    (run / "manifest.json").write_text(
        json.dumps({"experiment": "lane_formation", "seed": 1})
    )
    (run / "trajectories.csv").write_text("time_s,agent_id\n0,0\n")
    (figures / "snapshot.svg").write_text("<svg></svg>")
    (figures / "snapshot.figure.json").write_text(
        json.dumps({"description": "A final snapshot."})
    )

    runs = discover_runs(tmp_path)

    assert len(runs) == 1
    assert runs[0]["id"] == "sweep/runs/seed_1"
    assert runs[0]["trajectory_url"].endswith("trajectories.csv")
    assert runs[0]["figures"][0]["description"] == "A final snapshot."


def test_safe_output_path_rejects_parent_traversal(tmp_path: Path) -> None:
    assert safe_output_path(tmp_path, "run/manifest.json") == (
        tmp_path / "run" / "manifest.json"
    )
    assert safe_output_path(tmp_path, "../secret") is None
