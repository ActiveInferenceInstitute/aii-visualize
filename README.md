# aii-visualize

Turn a small numerical CSV and an editorial specification into an editable portrait SVG, a keyboard-accessible HTML table and a verifiable record of the inputs. Use the figure as a graphical abstract or as an illustration on a manuscript cover. The same command runs offline on Python 3.11 or later with no runtime dependencies.

## Follow one observation from data to print

The [worked data](examples/bound.csv) contain a trial belief and two quantities in nats. The [specification](examples/bound.json) chooses the series and highlights the exact posterior. The CLI checks the input digest before drawing.

## Draw the variational bound

From a checkout with [uv](https://docs.astral.sh/uv/), run the following commands with a fresh output path.

```sh
uv sync --frozen
report="$(mktemp -d)/bound"
uv run --frozen aii-visualize render examples/bound.json examples/bound.csv --out "$report"
uv run --frozen aii-visualize verify examples/bound.json examples/bound.csv --out "$report"
printf '%s\n' "$report/index.html"
```

Expect `render OK` and `verify OK`. Open the printed path in a browser. The trial belief can differ from the exact posterior. At a belief of 0.75 the two curves meet at ln 2 nats. Select **Skip to numerical values** to read all 41 rows. The [derivation](docs/examples.md) shows why the curves meet.

| File in the report | What to check |
| --- | --- |
| `figure.svg` | At print size, the two line styles remain distinguishable without color |
| `index.html` | The caption and keyboard-accessible table explain the highlighted point |
| `manifest.json` | 41 rows, 82 marks, focus row 31 and four file digests |
| `figure.json`, `data.csv` | Exact copies of both inputs, including any text or data you intend to share |

Keep the five files together. Editing the SVG by hand breaks verification. To change a title or caption, edit the source specification and render a new bundle. If verification fails, inspect the original inputs and the existing report before retrying in a new directory. A nonzero result can indicate an extra file as well as a changed value.

For a standalone installation, run `python -m pip install .` in an activated virtual environment. The installed `aii-visualize` command and `python -m aii_visualize` accept the same arguments. The example inputs live in the checkout.

## Reuse a figure

1. Prepare a CSV with one increasing horizontal variable and one to three series. Give both axes a readable label and supply units.
2. Copy [the example specification](examples/bound.json). Pin the exact bytes of the reviewed CSV, name a measured row to highlight and explain why it matters. [Input and output reference](docs/contract.md)
3. Render into a fresh directory. Examine the SVG at its actual print size and read the table with a keyboard. Use the `mono` theme to check that dash patterns carry the distinctions.
4. Run `verify` with the independently retained specification and CSV. It reconstructs the entire bundle and compares every byte, including the manifest. Review any change to the scientific interpretation separately.

## Connect the figure to a manuscript

In [aii-config](https://github.com/ActiveInferenceInstitute/aii-config), use a figure record to pin the source CSV by repository, revision and digest. Supply alt text that explains the result. In the host manuscript, link the image to its table and keep the source revision with the caption. Use [aii-publish](https://github.com/ActiveInferenceInstitute/aii-publish) for references to the equations behind the plot. The host layout controls figure placement.

For a second study, [compare reporting channels](docs/examples.md#compare-reporting-channels) using the unmodified rational CSV published by [gnn-viz](https://github.com/ActiveInferenceInstitute/gnn-viz).

[Contributor checks](AGENTS.md) · [License](LICENSE)

## Distribution versions

The package uses the UTC release date. Git tags use `vYYYY.MM.DD` and Python metadata omits leading zeros. Further releases on the same day append `.1`, `.2` and so on. For example, the tag `v2027.01.04.1` corresponds to Python version `2027.1.4.1`. Earlier tags and published artifacts retain their original identities.

The renderer identifier in the bundle is a separate byte-format contract. New bundles use `aii-visualize/0.2.0` for axis labels rounded directly from exact numbers. `verify` also reconstructs `aii-visualize/0.1.0` bundles with their original binary rounding. Keep the original manifest and record the installed package version separately when archiving a run.

## Active Inference Skills

See the [repository skill bundle](skills/README.md) for portable procedures, pinned sources, and installation instructions.
