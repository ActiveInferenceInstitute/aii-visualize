# Figure contract

## Data and identity

Specify a UTF-8 JSON object of at most 64 KiB. Duplicate and unknown fields fail. Each string must contain visible text. The following fields are required except for the final pair.

| Field | Meaning |
| --- | --- |
| `schema` | `aii-visualize/v1` |
| `data_sha256` | Lowercase SHA-256 hex digest of the exact CSV bytes, including line endings |
| `title` | Central claim or question, up to two printed lines |
| `subtitle` | Assumptions or experiment design, up to three lines |
| `x` | First CSV column |
| `x_label`, `y_label` | Reader-facing axis names with units |
| `series` | Array of one to three objects with `column` and `label`. Column and display names are unique within the list. |
| `focus` | A numeric string selecting an observed x value. For example, `"1/5"` also matches `0.2`. |
| `note` | Interpretation of the highlighted row, up to three lines |
| `source` | A short source or revision credit printed at the foot |
| `theme` | `mono` or `red` |
| `author`, `affiliation` | Optional pair of separate strings, such as Daniel Ari Friedman and Active Inference Institute |

Use 200 characters or fewer per field and at most 24 for each series label. The print layout rejects text that exceeds its estimated line widths. The estimate targets Latin text. Font substitution and glyph coverage still require inspection on the target system.

The CSV header must contain precisely `x`'s column name followed by the listed series columns in order. Names begin with an ASCII letter and may contain up to 39 further letters, digits, spaces, periods, underscores and hyphens. Use 2 to 2,000 complete rows of numeric data and at most 1 MiB of UTF-8. No gaps or duplicate x values are allowed. For numeric fields use up to 40 characters, an optional leading minus and one of the following forms.

- Integers, decimals such as `0.05`, or scientific notation with a one or two digit exponent.
- Ratios of integers such as `-3/4` with a positive denominator.

Calculate a candidate digest after reviewing a new dataset.

```sh
python -c 'import hashlib, pathlib, sys; print(hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest())' examples/bound.csv
```

## Geometry and accessibility

The SVG has a 1200 × 1500 view box. Both axes use linear scales. The x domain spans the measured values. The y axis encloses the combined range on rounded tick boundaries and may exclude zero. Constant series receive padding. Coordinates round to 0.001 view units and tick labels to four significant digits. Highlighted values use six significant digits when their printed order agrees with the exact CSV numbers. If distinct values would print as a tie or reverse order, the renderer tries 7 through 20 significant digits at a common precision. It checks the available width and compares the printed numbers as exact fractions. Equal inputs keep identical labels. If no supported precision fits, rendering stops before writing a bundle. Rescale or plot the difference. See the [small variational gap](examples.md#read-a-small-positive-variational-gap). A connecting segment is a visual guide. The measured points alone carry `data-x` and `data-y` in their original notation. Coincident curves and dense samples can overlap. Use the HTML table to compare exact values.

Keep the SVG title and description when embedding. Provide alt text in the host manuscript and link to the full table. Use the HTML page for a reflowable caption, a keyboard-focusable table and a download of the numerical data. Test with the actual reader and print process before publication.

Axis labels round once, directly from the rational tick value, using ties to even. For example, `1.000500000000000001` prints as `1.001`, while exactly `1.0005` prints as `1`. If adjacent labels still coincide, rescale the units.

## Evidence and verification

`render` writes a fresh directory. An existing path is refused. The five files are `figure.svg`, `index.html`, the exact input copies `data.csv` and `figure.json`, and `manifest.json`. The latter follows `aii-visualize-manifest/v1` and records SHA-256 digests of the first four files, the renderer identity, column names, row and mark counts and the one-based focus row excluding the header.

`verify` requires exactly those five files, rejects symlinked report files and compares each artifact with a fresh build from the supplied inputs. Success returns exit code 0 and invalid input or discrepancies return 2. If storage fails during a write, preserve or inspect any partial output and retry using another fresh destination.

Verification checks fidelity to the supplied sources. Keep a separately trusted copy or revision of each input. A digest cannot establish authorship, validate the scientific assumptions or prove the interpretation. The bundle includes both inputs unchanged. Only publish material cleared for public distribution.

For integration, `aii_visualize.build(spec_bytes, csv_bytes)` returns a mapping from these filenames to bytes. The Python functions `render(spec_bytes, csv_bytes, out)` and `verify(spec_bytes, csv_bytes, out)` take a `pathlib.Path` as their last argument.
