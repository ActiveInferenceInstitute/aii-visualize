"""Command line interface for aii-visualize."""

import argparse
from pathlib import Path

from .bundle import render, verify


def _read(path: Path, limit: int) -> bytes:
    if not path.is_file():
        raise ValueError(f"expected input file: {path.name}")
    with path.open("rb") as file:
        return file.read(limit + 1)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("render", "verify"))
    parser.add_argument("spec", type=Path, help="figure JSON specification")
    parser.add_argument("csv", type=Path, help="numerical CSV input")
    parser.add_argument("--out", required=True, type=Path, help="report directory")
    args = parser.parse_args(argv)
    command = render if args.command == "render" else verify
    try:
        command(_read(args.spec, 65536), _read(args.csv, 1048576), args.out)
    except (ValueError, TypeError, OSError, RecursionError) as exc:
        parser.error(str(exc))
    print(f"{args.command} OK  {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
