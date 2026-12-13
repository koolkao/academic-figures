#!/usr/bin/env python3
"""Unit, regression, rule-sync, and golden tests for scripts/check_figures.py."""
from __future__ import annotations

import json
import re
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_figures as cf  # noqa: E402


def _make_minimal_png(width_px: int, height_px: int, dpi: Optional[int] = None) -> bytes:
    """Build a minimal valid PNG header + optional pHYs chunk + IEND."""
    sig = b"\x89PNG\r\n\x1a\n"
    ihdr_data = struct.pack(">IIBBBBB", width_px, height_px, 8, 2, 0, 0, 0)
    ihdr = struct.pack(">I", len(ihdr_data)) + b"IHDR" + ihdr_data + b"\x00\x00\x00\x00"
    phys = b""
    if dpi is not None:
        ppu = int(round(dpi / 0.0254))
        phys_data = struct.pack(">IIB", ppu, ppu, 1)
        phys = struct.pack(">I", len(phys_data)) + b"pHYs" + phys_data + b"\x00\x00\x00\x00"
    iend = struct.pack(">I", 0) + b"IEND" + b"\x00\x00\x00\x00"
    return sig + ihdr + phys + iend


def _make_minimal_pdf(width_in: float, height_in: float, type3: bool = False) -> bytes:
    w_pt = width_in * 72.0
    h_pt = height_in * 72.0
    font_str = "/Subtype /Type3" if type3 else "/Subtype /TrueType"
    body = f"%PDF-1.4\n1 0 obj << /Type /Page /MediaBox [0 0 {w_pt:.1f} {h_pt:.1f}] >> endobj\n2 0 obj << /Type /Font {font_str} >> endobj\n%%EOF\n"
    return body.encode("latin-1")


class TestCheckFigures(unittest.TestCase):
    def test_golden_worked_example_passes_cleanly(self) -> None:
        rep = cf.run_checks(ROOT / "examples" / "penguin-figures")
        self.assertEqual(rep.fails, [], rep.fails)
        self.assertEqual(rep.warns, [], rep.warns)

        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "check_figures.py"), str(ROOT / "examples" / "penguin-figures")],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("**Status:** PASS (0 FAIL, 0 WARN)", proc.stdout)

    def test_svg_clipping_overlap_font_floor_and_text_hygiene(self) -> None:
        svg = """<svg xmlns="http://www.w3.org/2000/svg" width="7.0in" height="3.0in" viewBox="0 0 504 216">
          <rect x="0" y="0" width="504" height="216" fill="#FFFFFF"/>
          <text x="10" y="20" font-size="4.8" fill="#191919">Tiny footnote</text>
          <text x="470" y="40" font-size="10" fill="#191919">Clipped title running right off edge</text>
          <text x="100" y="80" font-size="9" fill="#191919">Label A</text>
          <text x="104" y="82" font-size="9" fill="#191919">Label B</text>
          <text x="20" y="120" font-size="9" fill="#191919">Source: /Users/example/data/out.csv</text>
          <text x="20" y="140" font-size="9" fill="#191919">The naive estimator (4) has favourable share 0.425</text>
          <line x1="10" y1="10" x2="530" y2="10" stroke="#191919"/>
        </svg>"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.svg"
            p.write_text(svg, encoding="utf-8")
            rep = cf.run_checks(p)
            fail_rules = {f.rule for f in rep.fails}
            warn_rules = {w.rule for w in rep.warns}
            self.assertTrue({"FONT-01", "LAY-01", "TXT-01", "TXT-02"} <= fail_rules, rep.fails)
            self.assertTrue({"LAY-02", "LAY-03", "TXT-03", "TXT-04", "DAT-02"} <= warn_rules, rep.warns)

    def test_svg_number_parity_strict_mode(self) -> None:
        svg = """<svg xmlns="http://www.w3.org/2000/svg" width="5.0in" height="2.0in" viewBox="0 0 360 144">
          <text x="20" y="40" font-size="9" fill="#191919">Verified: 44.2% and unverified: 88.7%</text>
        </svg>"""
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "fig.svg").write_text(svg, encoding="utf-8")
            (d / "numbers.json").write_text(json.dumps({"N01": "44.2%"}), encoding="utf-8")
            warn_rep = cf.run_checks(d)
            self.assertIn("DAT-01", {w.rule for w in warn_rep.warns})
            strict_rep = cf.run_checks(d, strict_numbers=True)
            self.assertIn("DAT-01", {f.rule for f in strict_rep.fails})

    def test_palette_cvd_contrast_and_duplicate_checks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            pal = {
                "entities": {
                    "Method A": {"hex": "#0072B2"},
                    "Method B": {"hex": "#3366CC"},  # confusable under CVD
                    "Method C": {"hex": "#F0E442"},  # < 3:1 contrast on white
                    "Method D": {"hex": "#0072B2"},  # duplicate hex
                },
                "background": "#FFFFFF",
            }
            (d / "palette.json").write_text(json.dumps(pal), encoding="utf-8")
            rep = cf.run_checks(d)
            self.assertIn("COL-03", {f.rule for f in rep.fails})
            self.assertIn("COL-01", {w.rule for w in rep.warns})
            self.assertIn("COL-02", {w.rule for w in rep.warns})

    def test_specs_provenance_scaling_font_floor_and_axis_conflict(self) -> None:
        specs = """# Figure specifications: Test

## Shared Palette Map

| Entity | Hex | Secondary cue | Figures |
| --- | --- | --- | --- |
| Group A | #0072B2 | solid | F01, F02 |

## Shared Axis Ranges

| Quantity | Units | Range | Scale | Figures |
| --- | --- | --- | --- | --- |
| Error rate | % | 0% to 50% | linear | F01, F02 |

## Figures

### F01 · Bad Spec
- File: missing.svg
- Provenance: [measured data]
- Sources: D99
- Numbers: N01, N02
- Saved width: 14.0 in
- Inclusion width: 7.0 in
- Font sizes: title 10.0 pt; in-plot 8.0 pt
- Entities: Group A, Undeclared Group
- Axes: Error rate: 0% to 100%
- Caption: Missing provenance tag here.

### F02 · Missing Provenance
- File: missing2.svg
- Provenance: none
- Caption: Still missing tag.
"""
        manifest = """# Data manifest: Test

## Data Sources

| ID | Path or citation | Commit / version | Notes |
| --- | --- | --- | --- |
| D01 | results.csv | abc123 | ok |

## Verified Numbers

| ID | Quantity | Value | Units | Source | Location | Status |
| --- | --- | --- | --- | --- | --- | --- |
| N01 | Missing metric | 12 | count | D01 | r1 | gap |
| N02 | Draft rate | 0.25 | % | D01 | r2 | unverified |
"""
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "figure-specs.md").write_text(specs, encoding="utf-8")
            (d / "data-manifest.md").write_text(manifest, encoding="utf-8")
            rep = cf.run_checks(d)
            fails = {f.rule for f in rep.fails}
            warns = {w.rule for w in rep.warns}
            # Saved 14 in -> included 7 in shrinks 8.0 pt in-plot to 4.0 pt (FAIL < 5.5) and 10.0 pt title to 5.0 pt
            self.assertTrue({"PRV-01", "PRV-02", "PRV-03", "FONT-01", "COL-03"} <= fails, rep.fails)
            self.assertTrue({"PRV-04", "PRV-05", "AXS-01", "DAT-02"} <= warns, rep.warns)

    def test_png_dpi_and_pdf_checks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "lowres.png").write_bytes(_make_minimal_png(1000, 600, dpi=150))
            (d / "hires.png").write_bytes(_make_minimal_png(2100, 1200, dpi=300))
            (d / "wide_type3.pdf").write_bytes(_make_minimal_pdf(8.5, 4.0, type3=True))
            (d / "clean.pdf").write_bytes(_make_minimal_pdf(7.0, 4.0, type3=False))

            rep_low = cf.run_checks(d / "lowres.png", print_width_in=7.0)
            self.assertIn("FMT-02", {w.rule for w in rep_low.warns})
            rep_hi = cf.run_checks(d / "hires.png", print_width_in=7.0)
            self.assertEqual(rep_hi.warns, [])

            rep_pdf_bad = cf.run_checks(d / "wide_type3.pdf")
            self.assertTrue({"FMT-01", "FMT-03"} <= {w.rule for w in rep_pdf_bad.warns})
            rep_pdf_ok = cf.run_checks(d / "clean.pdf")
            self.assertEqual(rep_pdf_ok.warns, [])

    def test_accept_and_non_suppressible_io_rules(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "wide.pdf"
            p.write_bytes(_make_minimal_pdf(8.5, 4.0))
            rep_waived = cf.run_checks(p, accept=["FMT-01"])
            self.assertEqual(rep_waived.warns, [])
            self.assertEqual(rep_waived.suppressed, 1)

            rep_bad_accept = cf.run_checks(p, accept=["IO-01", "BOGUS-99"])
            self.assertEqual(len([f for f in rep_bad_accept.fails if f.rule == "IO-02"]), 2)

    def test_rule_catalog_sync_with_code_and_readme(self) -> None:
        catalog_ids = {rid for rid, _, _ in cf.RULE_CATALOG}
        src = (ROOT / "scripts" / "check_figures.py").read_text(encoding="utf-8")
        code_ids = set(re.findall(r'"([A-Z]{2,4}-\d{2})"', src))
        self.assertTrue(code_ids <= catalog_ids, f"Rules in code missing from RULE_CATALOG: {code_ids - catalog_ids}")

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        readme_ids = set(re.findall(r"`([A-Z]{2,4}-\d{2})`", readme))
        self.assertTrue(readme_ids <= catalog_ids, f"Unknown rule IDs in README.md: {readme_ids - catalog_ids}")

        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "check_figures.py"), "--list-rules"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertIn("`FONT-01`", proc.stdout)
        self.assertIn("`COL-01`", proc.stdout)


if __name__ == "__main__":
    unittest.main()
