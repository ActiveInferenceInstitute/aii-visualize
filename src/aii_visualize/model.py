"""Validate the data and the editorial specification before plotting."""

import csv
import hashlib
import io
import json
import re
import unicodedata
from dataclasses import dataclass
from fractions import Fraction


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _unique(pairs: list[tuple[str, object]]) -> dict:
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("repeated JSON field")
    return fields


def _check_fields(item: object, required: set[str], optional: set[str]) -> None:
    if not isinstance(item, dict) or not item:
        raise ValueError("expected a JSON object")
    if missing := required.difference(item):
        raise ValueError(f"missing fields {sorted(missing)}")
    if extra := item.keys() - required - optional:
        raise ValueError(f"unknown fields {sorted(extra)}")


def _text(value: object, limit: int = 200) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"expected text of 1 to {limit} characters")
    if any(unicodedata.category(c).startswith("C") for c in value):
        raise ValueError("control or unsupported characters in text")
    return value.strip()


def _number(s: str) -> Fraction:
    if len(s) > 40 or not re.fullmatch(
        r"-?(?:[0-9]+/[0-9]+|[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]{1,2})?)", s
    ):
        raise ValueError(f"invalid number {s[:40]!r}")
    try:
        return Fraction(s)
    except ZeroDivisionError as exc:
        raise ValueError("zero denominator") from exc


@dataclass(frozen=True)
class Series:
    column: str
    label: str


@dataclass(frozen=True)
class Figure:
    title: str
    subtitle: str
    x: str
    x_label: str
    y_label: str
    series: tuple[Series, ...]
    focus: str
    note: str
    source: str
    theme: str
    author: str = ""
    affiliation: str = ""
    annotate_focus: bool = False

    @property
    def columns(self) -> tuple[str, ...]:
        return (self.x, *(s.column for s in self.series))


def specification(raw: bytes, data: bytes) -> Figure:
    spec = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
    required = {
        "schema",
        "title",
        "subtitle",
        "x",
        "x_label",
        "y_label",
        "series",
        "focus",
        "source",
        "note",
        "theme",
        "data_sha256",
    }
    _check_fields(spec, required, {"author", "affiliation", "annotate_focus"})
    if spec.pop("schema") != "aii-visualize/v1":
        raise ValueError("unsupported figure schema")
    if spec.pop("data_sha256") != digest(data):
        raise ValueError("CSV digest differs from data_sha256")
    if ("author" in spec) != ("affiliation" in spec):
        raise ValueError("supply author and affiliation together")
    if spec["theme"] not in ("red", "mono"):
        raise ValueError("theme must be red or mono")
    annotate_focus = spec.pop("annotate_focus", False)
    if not isinstance(annotate_focus, bool):
        raise TypeError("annotate_focus must be a boolean")
    series = spec.pop("series")
    if not isinstance(series, list) or not 1 <= len(series) <= 3:
        raise ValueError("provide one to three series")
    lines = []
    for item in series:
        _check_fields(item, {"column", "label"}, set())
        lines.append(Series(_text(item["column"], 40), _text(item["label"], 24)))
    if len({s.label for s in lines}) != len(lines):
        raise ValueError("duplicate series labels")
    fig = Figure(
        series=tuple(lines),
        annotate_focus=annotate_focus,
        **{k: _text(v) for k, v in spec.items()},
    )
    if len(set(fig.columns)) != len(fig.columns):
        raise ValueError("duplicate column names")
    if not all(re.fullmatch(r"[a-zA-Z][a-zA-Z0-9 _.-]{0,39}", c) for c in fig.columns):
        raise ValueError("use plain CSV column names starting with a letter")
    return fig


@dataclass(frozen=True)
class Table:
    cells: tuple[tuple[str, ...], ...]
    rows: tuple[tuple[Fraction, ...], ...]
    focus: int


def table(fig: Figure, data: bytes) -> Table:
    reader = csv.reader(io.StringIO(data.decode("utf-8"), newline=""), strict=True)
    try:
        if tuple(next(reader, [])) != fig.columns:
            raise ValueError(f"expected CSV columns in this order {fig.columns}")
        cells = []
        numbers: list[tuple[Fraction, ...]] = []
        for row in reader:
            if len(row) != len(fig.columns) or len(numbers) >= 2000:
                raise ValueError("unexpected CSV width or more than 2000 rows")
            values = tuple(map(_number, row))
            if numbers and values[0] <= numbers[-1][0]:
                raise ValueError("x values must strictly increase")
            cells.append(tuple(row))
            numbers.append(values)
    except csv.Error as exc:
        raise ValueError(f"invalid CSV at line {reader.line_num}") from exc
    if len(numbers) < 2:
        raise ValueError("at least two rows are required")
    focus = _number(fig.focus)
    for i, record in enumerate(numbers):
        if record[0] == focus:
            return Table(tuple(cells), tuple(numbers), i)
    raise ValueError("focus must identify a measured row")
