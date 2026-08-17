#!/usr/bin/env python3
"""Check Markdown links without following external redirects.

Not following redirects is deliberate: a DOI's live 3xx response verifies that
the identifier resolves without turning publisher access controls into false
broken-link reports.
"""

from __future__ import annotations

import argparse
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import unquote, urlsplit

MARKDOWN_LINK = re.compile(r"\[[^]]*\]\(([^)]+)\)")
AUTOLINK = re.compile(r"<(https?://[^>]+)>")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: object,
        code: int,
        msg: str,
        headers: object,
        newurl: str,
    ) -> None:
        return None


def _external_status(url: str, timeout_s: float) -> int:
    opener = urllib.request.build_opener(_NoRedirect)
    request = urllib.request.Request(
        url,
        method="HEAD",
        headers={"User-Agent": "social-physics-link-check/0.1"},
    )
    try:
        with opener.open(request, timeout=timeout_s) as response:
            return int(response.status)
    except urllib.error.HTTPError as error:
        return int(error.code)


def check_file(path: Path, timeout_s: float) -> list[str]:
    """Return human-readable failures for one Markdown document."""

    failures: list[str] = []
    contents = path.read_text()
    links = dict.fromkeys(
        [*MARKDOWN_LINK.findall(contents), *AUTOLINK.findall(contents)]
    )
    for link in links:
        parsed = urlsplit(link)
        if parsed.scheme in {"http", "https"}:
            try:
                status = _external_status(link, timeout_s)
            except (OSError, urllib.error.URLError) as error:
                failures.append(f"FAIL {link}: {error}")
                continue
            if status in {401, 403, 405} or 200 <= status < 400:
                print(f"OK   {status} {link}")
            else:
                failures.append(f"FAIL {status} {link}")
        elif parsed.scheme:
            failures.append(f"FAIL unsupported scheme: {link}")
        elif parsed.path:
            target = (path.parent / unquote(parsed.path)).resolve()
            if target.exists():
                print(f"OK   local {link}")
            else:
                failures.append(f"FAIL missing local target: {link}")
    return failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("documents", nargs="+", type=Path)
    parser.add_argument("--timeout", type=float, default=15.0)
    arguments = parser.parse_args()
    failures: list[str] = []
    for document in arguments.documents:
        failures.extend(check_file(document, arguments.timeout))
    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
