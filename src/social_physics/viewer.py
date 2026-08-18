"""Small local web server for browsing and replaying saved simulations."""

from __future__ import annotations

import json
import mimetypes
import threading
import webbrowser
from contextlib import suppress
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, quote, unquote, urlparse

ASSET_ROOT = Path(__file__).with_name("viewer_assets")


def _read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return {}
    return value if isinstance(value, dict) else {}


def _file_url(relative_path: Path) -> str:
    return "/files/" + quote(relative_path.as_posix(), safe="/")


def discover_runs(output_root: Path) -> list[dict[str, Any]]:
    """Return viewer metadata for every manifest below an output directory."""

    root = output_root.resolve()
    runs: list[dict[str, Any]] = []
    for manifest_path in sorted(root.rglob("manifest.json"), reverse=True):
        directory = manifest_path.parent
        relative = directory.relative_to(root)
        manifest = _read_json(manifest_path)
        figures: list[dict[str, str]] = []
        figure_root = directory / "figures"
        if figure_root.is_dir():
            images: dict[str, Path] = {}
            preference = {".jpg": 0, ".jpeg": 0, ".png": 1, ".svg": 2}
            for candidate in figure_root.iterdir():
                suffix = candidate.suffix.lower()
                if suffix not in preference:
                    continue
                existing = images.get(candidate.stem)
                if (
                    existing is None
                    or preference[suffix] > preference[existing.suffix.lower()]
                ):
                    images[candidate.stem] = candidate
            for image in sorted(images.values()):
                sidecar = image.with_suffix(".figure.json")
                metadata = _read_json(sidecar) if sidecar.exists() else {}
                figures.append(
                    {
                        "name": image.stem.replace("_", " ").title(),
                        "url": _file_url(image.relative_to(root)),
                        "description": str(metadata.get("description", "")),
                    }
                )
        trajectory = directory / "trajectories.csv"
        metrics = directory / "metrics.csv"
        audit = directory / "audit.json"
        identifier = relative.as_posix()
        if identifier == ".":
            identifier = ""
        runs.append(
            {
                "id": identifier,
                "name": directory.name,
                "path": identifier or ".",
                "experiment": manifest.get("experiment", "unknown"),
                "seed": manifest.get("seed"),
                "duration_s": manifest.get("duration_s"),
                "geometry": manifest.get("geometry", {}),
                "manifest": manifest,
                "audit": _read_json(audit) if audit.exists() else {},
                "trajectory_url": (
                    _file_url(trajectory.relative_to(root))
                    if trajectory.exists()
                    else None
                ),
                "metrics_url": (
                    _file_url(metrics.relative_to(root)) if metrics.exists() else None
                ),
                "figures": figures,
            }
        )
    return runs


def safe_output_path(output_root: Path, requested: str) -> Path | None:
    """Resolve a requested artifact path while keeping it inside output_root."""

    root = output_root.resolve()
    candidate = (root / unquote(requested)).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        return None
    return candidate


def make_handler(output_root: Path) -> type[BaseHTTPRequestHandler]:
    """Create an HTTP handler bound to one output tree."""

    root = output_root.resolve()

    class ViewerHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/api/runs":
                self._json(
                    {
                        "root": str(root),
                        "runs": discover_runs(root),
                    }
                )
                return
            if parsed.path.startswith("/files/"):
                self._serve_file(
                    safe_output_path(root, parsed.path.removeprefix("/files/"))
                )
                return
            asset_name = (
                "index.html"
                if parsed.path in {"/", "/index.html"}
                else parsed.path.lstrip("/")
            )
            if asset_name in {"index.html", "styles.css", "app.js"}:
                self._serve_file(ASSET_ROOT / asset_name, cache=False)
                return
            if parsed.path == "/api/health":
                self._json({"ok": True, "query": parse_qs(parsed.query)})
                return
            self.send_error(HTTPStatus.NOT_FOUND)

        def _json(self, value: Any) -> None:
            payload = json.dumps(value).encode()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            with suppress(BrokenPipeError, ConnectionResetError):
                self.wfile.write(payload)

        def _serve_file(self, path: Path | None, *, cache: bool = True) -> None:
            if path is None or not path.is_file():
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            payload = path.read_bytes()
            content_type = (
                mimetypes.guess_type(path.name)[0] or "application/octet-stream"
            )
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.send_header(
                "Cache-Control", "public, max-age=60" if cache else "no-store"
            )
            self.end_headers()
            with suppress(BrokenPipeError, ConnectionResetError):
                self.wfile.write(payload)

        def log_message(self, format: str, *args: object) -> None:
            return

    return ViewerHandler


def serve_viewer(
    output_directory: Path,
    *,
    host: str = "127.0.0.1",
    port: int = 8000,
    open_browser: bool = True,
) -> None:
    """Serve the result viewer until interrupted."""

    root = output_directory.expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Output directory does not exist: {root}")
    if not any(root.rglob("manifest.json")):
        raise ValueError(f"No experiment manifests found below: {root}")
    server = ThreadingHTTPServer((host, port), make_handler(root))
    actual_port = int(server.server_address[1])
    url = f"http://{host}:{actual_port}"
    print(f"Visualizing {root}")
    print(f"Open {url} (Ctrl+C to stop)")
    if open_browser:
        threading.Timer(0.25, webbrowser.open, args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nViewer stopped")
    finally:
        server.server_close()
