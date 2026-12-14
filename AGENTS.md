# Working on aii-visualize

Preserve numeric inputs and deterministic output. Exercise the accessible data table and check the positions of marks against their declared data. Use black, white and optional red.

## Check a change

Use Python 3.11 and 3.15. Run these commands at the repository root with uv.

```sh
uv lock --check
uv sync --frozen
uv run --frozen ruff check
uv run --frozen ruff format --check
uv run --frozen mypy src
uv run --frozen pytest --cov=aii_visualize --cov-fail-under=75 --durations=5
uv build --wheel
```

Keep the CLI examples runnable offline once installed. Add a regression test for each behavior change. Keep generated reports outside the source tree. Review each dependency change against the locked baseline, run both interpreter versions, then compare representative outputs. A dependency proposal alone cannot establish scientific equivalence.
