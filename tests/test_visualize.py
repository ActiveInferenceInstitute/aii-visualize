import csv
import hashlib
import json
import math
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from decimal import ROUND_UP, DefaultContext, Inexact, localcontext
from html.parser import HTMLParser
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

from aii_visualize import build, render, verify
from aii_visualize.cli import main

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
SPEC = (EXAMPLES / "bound.json").read_bytes()
CSV = (EXAMPLES / "bound.csv").read_bytes()
NS = "{http://www.w3.org/2000/svg}"


def spec(data=CSV, **changes):
    obj = json.loads(SPEC)
    obj["data_sha256"] = hashlib.sha256(data).hexdigest()
    obj.update(changes)
    return json.dumps(obj).encode()


class TableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.scopes = []
        self.cell = False

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.rows.append([])
        if tag == "th":
            self.scopes.append(dict(attrs)["scope"])
        self.cell = tag in {"td", "th"}

    def handle_endtag(self, tag):
        self.cell = False

    def handle_data(self, data):
        if self.cell:
            self.rows[-1].append(data)


class FigureTest(unittest.TestCase):
    def test_reconstruct_variational_identity_and_marks(self):
        output = build(SPEC, CSV)
        self.assertEqual(CSV, output["data.csv"])
        self.assertEqual(SPEC, output["figure.json"])
        manifest = json.loads(output["manifest.json"])
        self.assertEqual(manifest["rows"], 41)
        self.assertEqual(manifest["marks"], 82)
        self.assertEqual(manifest["focus_row"], 31)
        for key in ("index.html", "figure.svg", "figure.json", "data.csv"):
            self.assertEqual(manifest["sha256"][key], hashlib.sha256(output[key]).hexdigest())
        rows = list(csv.reader(CSV.decode().splitlines()))
        chart = ET.fromstring(output["figure.svg"])
        self.assertEqual(chart.get("role"), "img")
        self.assertEqual(chart.get("aria-labelledby"), "title summary")
        self.assertIn("posterior", chart.find(f"{NS}desc").text)
        self.assertIn("bound", chart.find(f"{NS}title").text)
        groups = chart.findall(f"{NS}g")
        self.assertEqual([g.get("data-column") for g in groups], rows[0][1:])
        axes = {node.text for node in chart.findall(f"{NS}text")}
        self.assertTrue({"0.5", "1", "1.5", "2", "2.5"}.issubset(axes))
        for series, group in enumerate(groups, start=1):
            marks = group.findall(f"{NS}circle")
            self.assertEqual(len(marks), 41)
            path = group.find(f"{NS}polyline").get("points").split()
            self.assertEqual(len(path), 41)
            for i, (row, mark) in enumerate(zip(rows[1:], marks, strict=True)):
                b = i / 40
                q = (b, 1 - b)
                kl = sum(w * math.log(w / p) for w, p in zip(q, (0.75, 0.25)) if w)
                val = math.log(2) + (kl if series == 1 else 0)
                self.assertAlmostEqual(float(row[series]), val, places=11)
                self.assertEqual(mark.get("data-x"), row[0])
                self.assertEqual(mark.get("data-y"), row[series])
                # 0..1 maps onto 175..1110. Bounds of 0.5..2.5 map onto 925..515.
                self.assertAlmostEqual(float(mark.get("cx")), 175 + 935 * b, delta=0.000501)
                self.assertAlmostEqual(
                    float(mark.get("cy")), 925 - 205 * (val - 0.5), delta=0.000501
                )
                self.assertEqual(path[i], f"{mark.get('cx')},{mark.get('cy')}")
        parsed = TableParser()
        parsed.feed(output["index.html"].decode())
        self.assertEqual(parsed.scopes, ["col"] * 3 + ["row"] * 41)
        rows[31][0] += " (focus)"
        self.assertEqual(parsed.rows[1:], rows[1:])

    def test_generator_repeats_table(self):
        raw = subprocess.check_output([sys.executable, str(EXAMPLES / "generate_bound.py")])
        self.assertEqual(raw.replace(b"\r\n", b"\n"), CSV)

    def test_reporting_channel_interchange(self):
        raw = b"erasure,fixed,independent,selective\n0,0.2,0.3,0.3\n1/5,0.2,0.1,0.3\n"
        params = json.loads((EXAMPLES / "erasure.json").read_bytes())
        self.assertEqual(
            params["data_sha256"],
            "2571b5992c39e316fba834413017b23b5fd9df99a6ef28cd179dd855b31e2d8e",
        )
        params["data_sha256"] = hashlib.sha256(raw).hexdigest()
        chart = build(json.dumps(params).encode(), raw)
        self.assertEqual(json.loads(chart["manifest.json"])["focus_row"], 2)
        self.assertEqual(chart["figure.svg"].count(b'data-x="1/5"'), 3)
        self.assertIn(b"1/5 (focus)", chart["index.html"])

    def test_escape_labels_and_keep_affiliation_separate(self):
        data = spec(
            theme="mono",
            title="A & B <script>",
            author="Daniel Ari Friedman",
            affiliation="Active Inference Institute",
        )
        report = build(data, CSV)
        chart = ET.fromstring(report["figure.svg"])
        self.assertEqual(chart.find(f"{NS}title").text, "A & B <script>")
        self.assertNotIn(b"<script>", report["index.html"])
        self.assertNotIn(b"#af1818", report["figure.svg"])
        self.assertIn(b"Daniel Ari Friedman", report["index.html"])
        self.assertIn(b"Active Inference Institute", report["index.html"])
        self.assertIn(b"stroke-dasharray", report["figure.svg"])

    def test_invalid_fields(self):
        for change in [
            {"schema": "unrecognized"},
            {"theme": "blue"},
            {"author": "only"},
            {"unexpected": True},
            {"title": "\x00"},
            {"source": "W" * 150},
            {"title": "X" * 180},
            {"series": []},
            {"x": "free_energy"},
            {"x": "=unsafe"},
            {"series": [{"column": "y", "label": "Y"}] * 2},
            {"focus": "0.123"},
            {"series": [None]},
            {"note": None},
        ]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                build(spec(**change), CSV)
        with self.assertRaisesRegex(ValueError, "digest"):
            build(SPEC, CSV + b" ")
        with self.assertRaisesRegex(ValueError, "repeated"):
            build(b'{"title":"A","title":"B"}', CSV)
        with self.assertRaisesRegex(ValueError, "missing"):
            build(b'{"title":"A"}', CSV)
        with self.assertRaisesRegex(ValueError, "exceeds"):
            build(SPEC, b" " * 1048577)

    def test_invalid_data(self):
        for row in [
            b"1,NaN,0",
            b"1,1/0,1",
            b"1,+2,0",
            b"1,=1,0",
            b"1,1,1,0",
            b"1,0",
            b"0,1,0",
            b"-1,2,1",
            b'1,"1",bad',
            b'1,"1,0',
            b"1,1e999,0",
            b"1,0,1\n1.000000001,0,1",
        ]:
            data = b"belief,free_energy,surprisal\n0,1,0\n" + row + b"\n"
            with self.subTest(row=row), self.assertRaises(ValueError):
                build(spec(data, focus="0"), data)
        for data in (b"wrong\n", b"belief,free_energy,surprisal\n0,0,0\n"):
            with self.assertRaises(ValueError):
                build(spec(data), data)

    def test_axis_ticks_round_exact_coordinates_without_changing_evidence(self):
        for start, end, expected in [
            (
                "1.000500000000000001",
                "1.004500000000000001",
                ["1.001", "1.002", "1.003", "1.004", "1.005"],
            ),
            ("1.0005", "1.0125", ["1", "1.004", "1.006", "1.01", "1.012"]),
            ("-10000", "10000", ["-1e+04", "-5000", "0", "5000", "1e+04"]),
            (
                "0.000019995",
                "0.000099995",
                ["2e-05", "4e-05", "6e-05", "8e-05", "0.0001"],
            ),
        ]:
            with self.subTest(start=start, end=end):
                data = f"x,y\n{start},0\n{end},2\n".encode()
                params = spec(
                    data, x="x", x_label="X", series=[{"column": "y", "label": "Y"}], focus=start
                )
                out = build(params, data)
                chart = ET.fromstring(out["figure.svg"])
                self.assertEqual(
                    [node.text for node in chart.findall(f'{NS}text[@y="968"]')], expected
                )
                self.assertEqual(
                    [
                        (mark.get("cx"), mark.get("cy"), mark.get("data-x"), mark.get("data-y"))
                        for mark in chart.findall(f"{NS}g/{NS}circle")
                    ],
                    [("175.000", "925.000", start, "0"), ("1110.000", "515.000", end, "2")],
                )
                self.assertEqual(out["data.csv"], data)
                parsed = TableParser()
                parsed.feed(out["index.html"].decode())
                self.assertEqual(parsed.rows, [["X", "Y"], [f"{start} (focus)", "0"], [end, "2"]])

    def test_inexact_tick_rounding_ignores_callers_decimal_traps(self):
        data = b"x,y\n1/3,0\n2/3,2\n"
        params = spec(data, x="x", series=[{"column": "y", "label": "Y"}], focus="1/3")
        expected = build(params, data)
        trap = DefaultContext.traps[Inexact]
        try:
            DefaultContext.traps[Inexact] = True
            self.assertEqual(build(params, data), expected)
        finally:
            DefaultContext.traps[Inexact] = trap

    def test_coincident_axis_tick_labels_still_rejected(self):
        data = b"x,y\n1.0001,0\n1.0002,2\n"
        params = spec(data, x="x", series=[{"column": "y", "label": "Y"}], focus="1.0001")
        with self.assertRaisesRegex(ValueError, "axis ticks coincide after rounding"):
            build(params, data)

    def test_near_optimum_is_not_a_printed_tie(self):
        belief = 0.7499
        energy = belief * math.log(belief / (3 / 8)) + (1 - belief) * math.log(
            (1 - belief) / (1 / 8)
        )
        surprise = math.log(2)
        self.assertGreater(energy, surprise)
        self.assertEqual(f"{energy:.6g}", f"{surprise:.6g}")
        data = CSV.replace(b"0.750,", f"{belief},{energy:.12f},{surprise:.12f}\n0.750,".encode())
        out = build(spec(data, focus=str(belief)), data)
        root = ET.fromstring(out["figure.svg"])
        labels = [node.text for node in root.findall(NS + "text") if node.get("y") == "1219"]
        self.assertEqual(len(labels), 2)
        self.assertGreater(float(labels[0]), float(labels[1]))
        self.assertEqual(out["data.csv"], data)
        self.assertIn(f"{energy:.12f}", out["index.html"].decode())

    def test_focus_preserves_negative_fractions_and_rational_ties(self):
        for first, second in [
            ("-1/3", "-0.3333334"),
            ("1/2", "0.5"),
            ("0.9999999", "1"),
        ]:
            with self.subTest(first=first, second=second):
                data = (
                    f"belief,free_energy,surprisal\n0,-1,0\n3/4,{first},{second}\n1,2,2\n".encode()
                )
                out = build(spec(data), data)
                root = ET.fromstring(out["figure.svg"])
                labels = [
                    node.text for node in root.findall(NS + "text") if node.get("y") == "1219"
                ]
                a, b = map(float, labels)
                if first == "1/2":
                    self.assertEqual(labels, ["0.5", "0.5"])
                elif first == "-1/3":
                    self.assertGreater(a, b)
                else:
                    self.assertLess(a, b)

    def test_unrepresentable_precision_refuses_before_writing(self):
        data = b"belief,free_energy,surprisal\n0,0,0\n3/4,1.000000000000000000000001,1\n1,2,2\n"
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "edition"
            with self.assertRaisesRegex(ValueError, "focus"):
                render(spec(data), data, path)
            self.assertFalse(path.exists())

    def test_constant_y_and_rational_x(self):
        data = b"belief,free_energy,surprisal\n0,0,0\n3/4,0,0\n"
        report = build(spec(data), data)
        self.assertEqual(json.loads(report["manifest.json"])["focus_row"], 2)


class EvidenceTest(unittest.TestCase):
    def test_verify_archived_binary_ticks_without_mixing_renderers(self):
        data = b"x,y\n1.000500000000000001,0\n2,2\n"
        params = spec(data, x="x", series=[{"column": "y", "label": "Y"}], focus="2")
        with TemporaryDirectory() as root:
            folder = Path(root) / "output"
            render(params, data, folder)
            chart = folder / "figure.svg"
            manifest = folder / "manifest.json"
            record = json.loads(manifest.read_bytes())
            self.assertEqual(record["renderer"], "aii-visualize/0.2.0")
            # The old first tick converted this value to binary 1.0005, just below half.
            svg = chart.read_bytes()
            self.assertEqual(svg.count(b">1.001</text>"), 1)
            historical = svg.replace(b">1.001</text>", b">1</text>")
            chart.write_bytes(historical)
            record["sha256"]["figure.svg"] = hashlib.sha256(historical).hexdigest()
            manifest.write_bytes((json.dumps(record, sort_keys=True, indent=2) + "\n").encode())
            with self.assertRaisesRegex(ValueError, "figure.svg"):
                verify(params, data, folder)
            record["renderer"] = "aii-visualize/0.1.0"
            manifest.write_bytes((json.dumps(record, sort_keys=True, indent=2) + "\n").encode())
            verify(params, data, folder)
            chart.write_bytes(svg)
            with self.assertRaisesRegex(ValueError, "figure.svg"):
                verify(params, data, folder)

    def test_legacy_focus_labels_keep_the_archived_decimal_settings(self):
        data = b"belief,free_energy,surprisal\n0,0,1\n3/4,1.2345671e-7,1.2345681e-7\n"
        params = spec(data)
        with TemporaryDirectory() as root, localcontext() as active:
            folder = Path(root) / "output"
            render(params, data, folder)
            svg = (folder / "figure.svg").read_bytes()
            self.assertIn(b">1.234567E-7</text>", svg)
            self.assertIn(b">1.234568E-7</text>", svg)
            active.capitals = 0
            rounding = DefaultContext.rounding
            try:
                DefaultContext.rounding = ROUND_UP
                self.assertEqual(build(params, data)["figure.svg"], svg)
                archived = svg.replace(b">1.234568E-7<", b">1.234569e-7<").replace(
                    b">1.234567E-7<", b">1.234568e-7<"
                )
                (folder / "figure.svg").write_bytes(archived)
                manifest = folder / "manifest.json"
                record = json.loads(manifest.read_bytes())
                record["renderer"] = "aii-visualize/0.1.0"
                record["sha256"]["figure.svg"] = hashlib.sha256(archived).hexdigest()
                manifest.write_bytes((json.dumps(record, sort_keys=True, indent=2) + "\n").encode())
                verify(params, data, folder)
            finally:
                DefaultContext.rounding = rounding

    def test_cli_refuses_clobber_and_changed_report(self):
        with TemporaryDirectory() as root, redirect_stderr(StringIO()), redirect_stdout(StringIO()):
            folder = Path(root) / "output"
            args = [str(EXAMPLES / "bound.json"), str(EXAMPLES / "bound.csv"), "--out", str(folder)]
            self.assertEqual(main(["render", *args]), 0)
            self.assertEqual(main(["verify", *args]), 0)
            with self.assertRaises(SystemExit) as exc:
                main(["render", *args])
            self.assertEqual(exc.exception.code, 2)
            (folder / "figure.svg").write_bytes(b"altered")
            manifest = json.loads((folder / "manifest.json").read_bytes())
            manifest["sha256"]["figure.svg"] = hashlib.sha256(b"altered").hexdigest()
            (folder / "manifest.json").write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError, "figure.svg"):
                verify(SPEC, CSV, folder)
            with self.assertRaises(SystemExit):
                main(["verify", *args])

    def test_no_trust_in_extra_or_linked_evidence(self):
        with TemporaryDirectory() as root:
            folder = Path(root) / "output"
            render(SPEC, CSV, folder)
            extra = folder / "other.txt"
            extra.write_bytes(b"unknown")
            with self.assertRaisesRegex(ValueError, "file set"):
                verify(SPEC, CSV, folder)
            extra.unlink()
            data = folder / "data.csv"
            data.unlink()
            data.symlink_to(EXAMPLES / "bound.csv")
            with self.assertRaisesRegex(ValueError, "regular file"):
                verify(SPEC, CSV, folder)
