# aii-visualize

Turn a small numerical CSV and an editorial specification into an editable portrait SVG, a keyboard-accessible HTML table and a verifiable record of the inputs. Use the figure as a graphical abstract or as an illustration on a manuscript cover. The same command runs offline on Python 3.11 or later with no runtime dependencies.

## Draw the variational bound

From a checkout with [uv](https://docs.astral.sh/uv/), run the following commands with a fresh output path.

```sh
uv sync --frozen
report="$(mktemp -d)/bound"
uv run --frozen aii-visualize render examples/bound.json examples/bound.csv --out "$report"
uv run --frozen aii-visualize verify examples/bound.json examples/bound.csv --out "$report"
printf '%s\n' "$report/index.html"
```

Open the printed path in a browser. The trial belief can differ from the exact posterior. At a belief of 0.75 the two curves meet at ln 2 nats. Select **Skip to numerical values** to read all 41 rows. The [derivation](docs/examples.md) shows why the curves meet.

For a standalone installation, run `python -m pip install .` in an activated virtual environment. The installed `aii-visualize` command and `python -m aii_visualize` accept the same arguments. The example inputs live in the checkout.

## Reuse a figure

1. Prepare a CSV with one increasing horizontal variable and one to three series. Give both axes a readable label and supply units.
2. Copy [the example specification](examples/bound.json). Pin the exact bytes of the reviewed CSV, name a measured row to highlight and explain why it matters. [Input and output reference](docs/contract.md)
3. Render into a fresh directory. Examine the SVG at its actual print size and read the table with a keyboard. Use the `mono` theme to check that dash patterns carry the distinctions.
4. Run `verify` with the independently retained specification and CSV. It reconstructs the entire bundle and compares every byte, including the manifest. Review any change to the scientific interpretation separately.

For a second study, [compare reporting channels](docs/examples.md#compare-reporting-channels) using the unmodified rational CSV published by [gnn-viz](https://github.com/ActiveInferenceInstitute/gnn-viz).

[Contributor checks](AGENTS.md) · [License](LICENSE)
