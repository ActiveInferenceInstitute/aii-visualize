# Working on aii-visualize

## Preserve a figure’s evidence

- Validate specifications and numeric fields in [model.py](src/aii_visualize/model.py). Include a fractional coordinate, a repeated x value and a constant y series when changing parsing or scale rules. The [contract](docs/contract.md) defines admissible ranges and units.
- For a change in [figure.py](src/aii_visualize/figure.py), compare mark positions with independently calculated coordinates and exact table values. Check a near tie and a true tie in the focus row. Compare the printed order with exact fractions from the CSV. Inspect the SVG at print size and tab through the HTML. Use black, white and optional red. Keep labels and dash patterns meaningful in monochrome.
- Keep the byte comparison in [bundle.py](src/aii_visualize/bundle.py) independent of the destination. Exercise a stale digest, extra file, linked file and existing output path. Never refresh expected hashes solely to make a failing check pass.

## Check the numerical example

```sh
out=$(mktemp -d)
uv run --frozen python examples/generate_bound.py > "$out/bound.csv"
cmp examples/bound.csv "$out/bound.csv"
```

Regenerate the [bound illustration](README.md#draw-the-variational-bound) and verify it against the independently retained inputs. The manifest should record 41 rows, 82 marks and focus row 31. Document intentional changes to assumptions, data and visible labels in the [worked studies](docs/examples.md).

## Run the full checks

Run from the checkout root with uv. Repeat with Python 3.11 and 3.15 using separate project environments. The [verification workflow](.github/workflows/verify.yml) defines the matrix.

```sh
uv lock --check
uv sync --frozen
uv run --frozen ruff check
uv run --frozen ruff format --check
uv run --frozen mypy src
uv run --frozen pytest --cov=aii_visualize --cov-fail-under=75 --durations=5
uv build --wheel
```

Add a regression test for each behavior change. Keep the examples runnable offline after installation. Compare a dependency update with the locked baseline on both interpreters and retain the commands, versions and observed changes.
