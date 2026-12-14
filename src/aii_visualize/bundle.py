"""Build and independently regenerate each byte of an offline report."""

import json
from pathlib import Path

from . import figure
from .model import digest, specification, table


def build(spec: bytes, data: bytes) -> dict[str, bytes]:
    """Return a deterministic mapping from artifact names to their exact bytes."""
    if len(spec) > 65536 or len(data) > 1048576:
        raise ValueError("specification exceeds 64 KiB or data exceeds 1 MiB")
    fig = specification(spec, data)
    values = table(fig, data)
    files = {
        "figure.svg": figure.svg(fig, values, digest(data)),
        "index.html": figure.html(fig, values),
        "data.csv": data,
        "figure.json": spec,
    }
    manifest = {
        "schema": "aii-visualize-manifest/v1",
        "renderer": "aii-visualize/0.1.0",
        "sha256": {name: digest(raw) for name, raw in files.items()},
        "rows": len(values.rows),
        "marks": len(fig.series) * len(values.rows),
        "columns": list(fig.columns),
        "focus_row": values.focus + 1,
    }
    files["manifest.json"] = (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode()
    return files


def render(spec: bytes, data: bytes, out: Path) -> None:
    """Write to a fresh directory, refusing to overwrite prior evidence."""
    files = build(spec, data)
    out.mkdir(parents=True, exist_ok=False)
    for name, content in files.items():
        with (out / name).open("xb") as stream:
            stream.write(content)


def verify(spec: bytes, data: bytes, out: Path) -> None:
    """Verify from original inputs rather than trusting a supplied manifest."""
    expected = build(spec, data)
    if out.is_symlink() or {path.name for path in out.iterdir()} != set(expected):
        raise ValueError("unexpected report directory or file set")
    for name, content in expected.items():
        path = out / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"expected a regular file: {name}")
        with path.open("rb") as stream:
            if stream.read(len(content) + 1) != content:
                raise ValueError(f"report differs from regenerated {name}")
