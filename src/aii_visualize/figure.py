"""One portrait artboard and an accessible, responsive HTML reading view."""

from decimal import ROUND_HALF_EVEN, Context, Decimal
from fractions import Fraction
from html import escape
from itertools import pairwise
from math import ceil, floor, log10
from unicodedata import east_asian_width

from .model import Figure, Table

INK = "#151515"
ACCENT = "#af1818"
DASH = ("", "18 10", "4 9")
LEFT, RIGHT, TOP, BOTTOM = 175, 1110, 515, 925


def _width(s: str) -> float:
    """Conservative width in em for the Latin captions in the print profile."""
    return sum(
        1.1
        if east_asian_width(c) in {"F", "W"} or c in "MWmw@%"
        else 0.36
        if c in " iIljtf.,:/()'|"
        else 0.79
        if c.isupper()
        else 0.62
        for c in s
    )


def _lines(text: str, size: int, count: int) -> list[str]:
    lines = [""]
    for word in text.split():
        line = (lines[-1] + " " + word).strip()
        if _width(line) * size > 1050:
            lines.append(word)
        else:
            lines[-1] = line
    if len(lines) > count or any(_width(s) * size > 1050 for s in lines):
        raise ValueError(f"shorten the text to fit {count} line(s): {text[:40]}")
    return lines


def _text(
    x: float | str,
    y: float | str,
    s: str,
    size: int,
    *,
    bold: bool = False,
    color: str = INK,
    anchor: str = "start",
    serif: bool = False,
    width: float = 1050,
) -> str:
    if _width(s) * size > width:
        raise ValueError(f"shorten the figure label: {s[:40]}")
    family = "Georgia, serif" if serif else "Arial, sans-serif"
    weight = "bold" if bold else "normal"
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" text-anchor="{anchor}" '
        f'font-weight="{weight}" font-size="{size}" fill="{color}">{escape(s)}</text>'
    )


def _line(
    x1: float | str,
    y1: float | str,
    x2: float | str,
    y2: float | str,
    color: str = INK,
    width: float = 2,
    dash: str = "",
) -> str:
    style = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1}" x2="{x2}" y1="{y1}" y2="{y2}" '
        f'stroke="{color}" stroke-width="{width}"{style}/>'
    )


def _scale(v: Fraction, lo: Fraction, hi: Fraction, a: int, b: int) -> str:
    return f"{a + (b - a) * float((v - lo) / (hi - lo)):.3f}"


def _domain(table: Table) -> tuple[Fraction, Fraction, Fraction, Fraction, int]:
    ys = [v for row in table.rows for v in row[1:]]
    low, high = min(ys), max(ys)
    if low == high:
        pad = (abs(high) or Fraction(1)) / 10
        low, high = low - pad, high + pad
    # Choose round ticks without a floating-point comparison at the data limits.
    target = (high - low) / 5
    power = Fraction(10) ** floor(log10(float(target)))
    step = next(
        mult * power for mult in (1, 2, Fraction(5, 2), 5, 10, 20) if mult * power >= target
    )
    start, end = floor(low / step), ceil(high / step)
    return table.rows[0][0], table.rows[-1][0], start * step, end * step, end - start


def _print_context(precision: int) -> Context:
    # Library callers may configure decimal.DefaultContext for their own work.
    return Context(
        prec=precision,
        rounding=ROUND_HALF_EVEN,
        Emin=-999999,
        Emax=999999,
        capitals=1,
        clamp=0,
        traps=[],
    )


def _ticks(lo: Fraction, hi: Fraction, intervals: int, *, binary: bool) -> list[str]:
    context = _print_context(4)
    step = (hi - lo) / intervals
    ticks = []
    for i in range(intervals + 1):
        value = lo + step * i
        if binary:
            # Reconstruct the original renderer only when verifying its archived bytes.
            ticks.append(f"{float(value):.4g}")
            continue
        rounded = context.divide(Decimal(value.numerator), Decimal(value.denominator))
        label = context.normalize(rounded)
        # Apply general-format notation to the rounded decimal, not the exact input.
        exponent = label.adjusted()
        if -4 <= exponent < context.prec:
            ticks.append(format(label, "f"))
        else:
            significand = format(label, "e").partition("e")[0]
            ticks.append(f"{significand}e{exponent:+03d}")
    if len(set(ticks)) != len(ticks):
        raise ValueError("axis ticks coincide after rounding, rescale the units")
    return ticks


def _chart(fig: Figure, table: Table, colors: tuple[str, ...], *, binary: bool) -> list[str]:
    x0, x1, y0, y1, intervals = _domain(table)
    xs = [_scale(row[0], x0, x1, LEFT, RIGHT) for row in table.rows]
    if len(set(xs)) != len(xs):
        raise ValueError("x coordinates coincide in the figure, rescale the data")
    nodes = [_text(72, 471, fig.y_label, 26, bold=True)]
    for i, label in enumerate(_ticks(y0, y1, intervals, binary=binary)):
        y = BOTTOM - (BOTTOM - TOP) * i / intervals
        nodes.append(_line(LEFT, y, RIGHT, y, "#cecece"))
        nodes.append(_text(LEFT - 20, y + 8, label, 23, anchor="end", width=139))
    for i, label in enumerate(_ticks(x0, x1, 4, binary=binary)):
        x = LEFT + (RIGHT - LEFT) * i / 4
        nodes.append(_line(x, BOTTOM, x, BOTTOM + 9))
        nodes.append(_text(x, BOTTOM + 43, label, 23, anchor="middle", width=150))
    nodes.append(_text((RIGHT + LEFT) / 2, 1018, fig.x_label, 26, bold=True, anchor="middle"))
    xf = xs[table.focus]
    nodes.append(_line(xf, TOP, xf, BOTTOM, INK, 2, "3 6"))
    markers = []
    for i, line in enumerate(fig.series):
        dash = f' stroke-dasharray="{DASH[i]}"' if DASH[i] else ""
        ys = [_scale(r[i + 1], y0, y1, BOTTOM, TOP) for r in table.rows]
        points = " ".join(f"{x},{y}" for x, y in zip(xs, ys))
        color = colors[i]
        nodes.append(f'<g data-column="{line.column}"><title>{escape(line.label)}</title>')
        nodes.append(
            f'<polyline points="{points}" fill="none" stroke="{color}" '
            f'stroke-width="5" stroke-linejoin="round"{dash}/>'
        )
        for j, (px, py) in enumerate(zip(xs, ys)):
            value = table.cells[j][i + 1]
            nodes.append(
                f'<circle cx="{px}" cy="{py}" r="3" fill="{color}" '
                f'data-x="{table.cells[j][0]}" data-y="{value}"/>'
            )
        nodes.append("</g>")
        # Concentric rings keep a shared focus point visible at an exact tie.
        markers.append(
            f'<circle cx="{xf}" cy="{ys[table.focus]}" r="{13 - i * 4}" '
            f'fill="white" stroke="{color}" stroke-width="4"/>'
        )
    return nodes + markers


def _focus_labels(values: tuple[Fraction, ...], width: float, *, legacy: bool) -> list[str]:
    """Preserve the order of exact samples, including ties, in the printed comparison."""
    distinct = sorted(set(values))
    for precision in range(6, 21):
        if precision == 6:
            # Keep existing editions byte-identical when their ordering is faithful.
            labels = [f"{float(v):.6g}" for v in distinct]
        else:
            # Archived 0.1.0 reports used the caller's Decimal defaults, including
            # exponent capitalization. The new format fixes both operations.
            context = Context(prec=precision) if legacy else _print_context(precision)
            labels = []
            for value in distinct:
                rounded = context.divide(Decimal(value.numerator), Decimal(value.denominator))
                labels.append(str(rounded) if legacy else context.to_sci_string(rounded))
        printed = [Fraction(label) for label in labels]
        if all(a < b for a, b in pairwise(printed)) and all(
            _width(label) * 48 <= width for label in labels
        ):
            by_value = dict(zip(distinct, labels, strict=True))
            return [by_value[value] for value in values]
    raise ValueError("cannot distinguish focus values in print, rescale or plot the difference")


def svg(fig: Figure, table: Table, sha: str, *, binary_ticks: bool = False) -> bytes:
    accent = ACCENT if fig.theme == "red" else INK
    colors = (accent, INK, "#505050")
    out = [
        (
            '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1500" '
            'viewBox="0 0 1200 1500" role="img" aria-labelledby="title summary">'
        ),
        f'<title id="title">{escape(fig.title)}</title>',
        f'<desc id="summary">{escape(fig.subtitle)} {escape(fig.note)} '
        f"Horizontal axis, {escape(fig.x_label)}. Vertical axis, {escape(fig.y_label)}. "
        + " ".join(
            f"{escape(s.label)}, {table.cells[table.focus][i + 1]}."
            for i, s in enumerate(fig.series)
        )
        + f" Values shown at {escape(fig.x_label)} = {fig.focus}.</desc>",
        '<rect width="1200" height="1500" fill="white"/>',
        _line(72, 51, 190, 51, accent, 10),
        _line(190, 51, 1128, 51),
        _text(
            72,
            99,
            f"{len(table.rows)} SAMPLES   /   {len(fig.series)} SERIES",
            22,
            bold=True,
            color=accent,
        ),
        _text(1128, 99, "SHA-256   /   " + sha[:12], 21, anchor="end"),
    ]
    title = _lines(fig.title, 70, 2)
    out.extend(_text(68, 189 + i * 76, s, 70, bold=True, serif=True) for i, s in enumerate(title))
    out.extend(_text(72, 322 + i * 38, s, 28) for i, s in enumerate(_lines(fig.subtitle, 28, 3)))
    out.extend(_chart(fig, table, colors, binary=binary_ticks))
    out.append(_line(72, 1055, 1128, 1055))
    out.append(_text(72, 1100, f"{fig.x_label} = {fig.focus}", 25, bold=True))
    column = 1056 / len(fig.series)
    labels = _focus_labels(table.rows[table.focus][1:], column - 14, legacy=binary_ticks)
    for i, series in enumerate(fig.series):
        x = 72 + i * column
        out.append(_line(x, 1143, x + 68, 1143, colors[i], 5, DASH[i]))
        out.append(_text(x + 82, 1151, series.label, 22, width=column - 90))
        out.append(
            _text(
                x,
                1219,
                labels[i],
                48,
                bold=True,
                color=colors[i],
                width=column - 14,
            )
        )
    out.extend(_text(72, 1280 + i * 38, s, 28) for i, s in enumerate(_lines(fig.note, 28, 3)))
    out.extend([_line(72, 1395, 1128, 1395), _text(72, 1436, fig.source, 22)])
    if fig.author:
        out.append(_text(72, 1473, f"{fig.author}   /   {fig.affiliation}", 21))
    out.append("</svg>")
    return ("\n".join(out) + "\n").encode()


def html(fig: Figure, table: Table) -> bytes:
    title = escape(fig.title)
    byline = ""
    if fig.author:
        byline = f"<p>{escape(fig.author)} · {escape(fig.affiliation)}</p>"
    headers = "".join(f'<th scope="col">{escape(s.label)}</th>' for s in fig.series)
    body = []
    for i, row in enumerate(table.cells):
        cells = "".join(f"<td>{v}</td>" for v in row[1:])
        marker = " (focus)" if i == table.focus else ""
        body.append(f'<tr><th scope="row">{row[0]}{marker}</th>{cells}</tr>')
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
body {{ margin: 2rem auto; max-width: 55rem; padding: 0 1rem; font: 1.1rem/1.5 sans-serif }}
img {{ width: 100%; height: auto }} a {{ color: #151515 }}
table {{ border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums }}
th,td {{ text-align: right; padding: .45rem; border-bottom: 1px solid #888 }}
div {{ overflow-x: auto }} caption {{ text-align: left; font-weight: bold }}
</style></head><body><main>
<h1>{title}</h1>{byline}
<p>{escape(fig.subtitle)}</p>
<p>{escape(fig.note)}</p>
<a href="#table">Skip to numerical values</a>
<img src="figure.svg" alt="Line chart of {escape(fig.y_label)} against {escape(fig.x_label)}. The table below lists every point.">
<p>{escape(fig.source)}</p>
<p><a href="data.csv">CSV</a> · <a href="figure.svg">Editable SVG</a> · <a href="manifest.json">Manifest</a></p>
<div role="region" aria-label="Source values" tabindex="0" id="table"><table>
<caption>{escape(fig.y_label)} by {escape(fig.x_label)}</caption>
<thead><tr><th scope="col">{escape(fig.x_label)}</th>{headers}</tr></thead>
<tbody>{"".join(body)}</tbody></table></div>
</main></body></html>
""".encode()
