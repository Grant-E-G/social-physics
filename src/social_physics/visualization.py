"""Small, reusable Matplotlib conventions with figure provenance."""

from __future__ import annotations

import json
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class PlotStyle:
    """Public-facing defaults shared by social-physics projects."""

    figure_width_in: float = 7.2
    figure_height_in: float = 4.5
    dpi: int = 160
    font_size: float = 11.0
    foreground: str = "#17202A"
    grid: str = "#D5D8DC"
    positive: str = "#0072B2"
    negative: str = "#D55E00"
    accent: str = "#009E73"
    reference: str = "#6C757D"


DEFAULT_STYLE = PlotStyle()


@contextmanager
def plot_context(style: PlotStyle = DEFAULT_STYLE) -> Iterator[None]:
    """Apply one accessible plotting style without mutating global settings."""

    import matplotlib as mpl

    settings = {
        "figure.figsize": (style.figure_width_in, style.figure_height_in),
        "figure.dpi": style.dpi,
        "savefig.dpi": style.dpi,
        "font.size": style.font_size,
        "axes.labelcolor": style.foreground,
        "axes.edgecolor": style.foreground,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": style.grid,
        "grid.alpha": 0.65,
        "grid.linewidth": 0.7,
        "xtick.color": style.foreground,
        "ytick.color": style.foreground,
        "text.color": style.foreground,
        "legend.frameon": False,
        "lines.linewidth": 2.0,
    }
    with mpl.rc_context(settings):
        yield


def save_figure(
    figure: Any,
    destination: Path,
    *,
    description: str,
    sources: Sequence[str],
    metadata: Mapping[str, Any] | None = None,
    formats: Sequence[str] = ("png", "svg"),
    style: PlotStyle = DEFAULT_STYLE,
) -> list[Path]:
    """Save display and vector versions plus a sidecar provenance record."""

    destination.parent.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for extension in formats:
        path = destination.with_suffix(f".{extension}")
        figure.savefig(path, bbox_inches="tight", dpi=style.dpi)
        written.append(path)

    sidecar = destination.with_suffix(".figure.json")
    record = {
        "description": description,
        "sources": list(sources),
        "formats": [path.name for path in written],
        "style": asdict(style),
        "metadata": dict(metadata or {}),
    }
    sidecar.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    written.append(sidecar)
    return written
