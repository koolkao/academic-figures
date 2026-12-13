#!/usr/bin/env python3
"""Zero-dependency publication figure checker for academic-figures.

Audits tool-neutral figure specifications (figure-specs.md, data-manifest.md,
palette.json, numbers.json, glossary.txt) and rendered artifacts (.svg, .png,
.pdf) for provenance, print-size typography, clipping, text overlap, CVD and
grayscale contrast, palette/axis consistency, DPI, embedded fonts, number
parity, and text hygiene.

Standard library only (Python 3.9+). Makes no network access.

Usage:
    python3 scripts/check_figures.py <dir-or-file>
      [--numbers numbers.json] [--palette palette.json] [--glossary glossary.txt]
      [--print-width-in 7.0] [--strict-numbers] [--accept RULE_ID ...] [--list-rules]

Exit status: 0 = zero FAILs (may have WARNs), 1 = one or more FAILs, 2 = usage error.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import struct
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

# ---------------------------------------------------------------------------
# Authoritative rule catalog (kept in sync with code & README via unit test)
# ---------------------------------------------------------------------------
RULE_CATALOG: List[Tuple[str, str, str]] = [
    ("IO-01", "FAIL", "Target or companion file missing or unparseable (JSON/SVG/PNG/PDF)"),
    ("IO-02", "FAIL", "Invalid or non-suppressible --accept rule ID"),
    ("PRV-01", "FAIL", "Figure spec or caption missing empirical provenance tag ([measured data], [simulation], [model prediction], [conceptual schematic])"),
    ("PRV-02", "FAIL", "Non-schematic figure missing source (D ID) or referencing unknown D/N ID"),
    ("PRV-03", "FAIL", "Manifest number with status 'gap' referenced in a figure spec"),
    ("PRV-04", "WARN", "Manifest number with status 'unverified' referenced in a figure spec"),
    ("PRV-05", "WARN", "Figure file referenced in figure-specs.md does not exist on disk"),
    ("DAT-01", "WARN/FAIL", "Figure number parity mismatch with numbers.json / data-manifest.md (FAIL with --strict-numbers)"),
    ("DAT-02", "WARN", "Bare decimal (0.xxx) used where percentage (%) is expected for a share/proportion/rate"),
    ("FONT-01", "FAIL/WARN", "Effective font size at final print width below floor (FAIL < 5.5 pt; WARN < 6.5 pt in-plot or < 8.0 pt axis/title)"),
    ("LAY-01", "FAIL", "Rendered SVG text bounding box extends outside canvas viewBox (edge clipping)"),
    ("LAY-02", "WARN", "Rendered SVG text bounding boxes overlap (approximate collision check)"),
    ("LAY-03", "WARN", "Rendered SVG line/leader endpoint extends outside canvas viewBox"),
    ("COL-01", "WARN", "Categorical palette pair too close under simulated CVD (protan/deutan/tritan) or grayscale"),
    ("COL-02", "WARN", "Color contrast below WCAG threshold against background (< 3.0:1 graphical / < 4.5:1 text)"),
    ("COL-03", "FAIL", "Series/entity color conflict across figures or palette.json, or undeclared entity"),
    ("AXS-01", "WARN", "Same named quantity uses conflicting axis ranges across figures"),
    ("FMT-01", "WARN", "Print width exceeds standard two-column page width (> 7.05 in / 180 mm)"),
    ("FMT-02", "WARN", "Rendered PNG effective resolution below 300 dpi at target print width"),
    ("FMT-03", "WARN", "Rendered PDF contains Type 3 bitmapped fonts (use embedded vector TrueType/Type1 fonts)"),
    ("TXT-01", "FAIL", "Internal file path or 'Source: ...' path string printed inside rendered figure"),
    ("TXT-02", "FAIL", "Banned, stale, or condescending term from glossary found in rendered figure or caption"),
    ("TXT-03", "WARN", "Cryptic bare parenthesized number code like '(4)' in rendered figure or caption"),
    ("TXT-04", "WARN", "Non-US or dated spelling in rendered figure or caption (randomisation, colour, favourable, whilst)"),
]

RULE_IDS = {rid for rid, _, _ in RULE_CATALOG}
NON_SUPPRESSIBLE_PREFIX = "IO-"
VALID_PROVENANCE_TAGS = {
    "[measured data]",
    "[simulation]",
    "[model prediction]",
    "[conceptual schematic]",
}
DEFAULT_BANNED_TERMS = ["naive", "toy", "unfaithful"]

# ---------------------------------------------------------------------------
# Regexes
# ---------------------------------------------------------------------------
HEX_RE = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
DIM_RE = re.compile(r"([0-9]+(?:\.[0-9]+)?)\s*(in|mm|cm|pt|px)\b", re.I)
FONT_ROLE_RE = re.compile(
    r"\b(title|axis|legend|in-plot|inplot|annotation|note|inset)\s*[:=]?\s*([0-9]+(?:\.[0-9]+)?)\s*pt\b",
    re.I,
)
INTERNAL_PATH_RE = re.compile(
    r"(?:(?:^|[\s(])(?:/Users/|/home/|~/|[A-Za-z]:\\|\.\./)[^\s)]+|"
    r"\bSource\s*:\s*[^\n]*?(?:/|\\|\.(?:csv|tsv|json|py|r|rds|parquet|txt)\b))",
    re.I,
)
CRYPTIC_CODE_RE = re.compile(r"(?<![A-Za-z0-9])\(([1-9]\d?)\)(?!\s*(?:%|ms|s|min|h|g|kg|mm|cm|m|pt|px|SD|SE|CI)\b)")
NON_US_RE = re.compile(
    r"\b(?:randomis(?:e|ed|ing|ation)|programmes?|analys(?:e|ed|ing)|"
    r"(?:behavio|colo|favo|tumo|labo)ur\w*|centres?|centred|fibres?|"
    r"paediatric\w*|anaesthes\w*|model(?:led|ling)|label(?:led|ling)|"
    r"whilst|amongst|grey|artefacts?)\b",
    re.I,
)
SHARE_CONTEXT_RE = re.compile(r"\b(?:share|proportion|rate|prevalence|percentage|fraction|sensitivity|specificity)\b", re.I)
BARE_DECIMAL_RE = re.compile(r"(?<![\w.])0\.\d{2,}(?!\s*%)")
NUM_TOKEN_RE = re.compile(r"(?<![\w.])[-\u2212]?\d+(?:,\d{3})*(?:\.\d+)?%?")

# Machado et al. (2009) severity 1.0 linear-RGB CVD simulation matrices
CVD_MATRICES: Dict[str, Tuple[Tuple[float, float, float], ...]] = {
    "protanopia": (
        (0.152286, 1.052583, -0.204868),
        (0.114503, 0.786281, 0.099216),
        (-0.003882, -0.048116, 1.051998),
    ),
    "deuteranopia": (
        (0.367322, 0.860646, -0.227968),
        (0.280085, 0.672501, 0.047413),
        (-0.011820, 0.042940, 0.968881),
    ),
    "tritanopia": (
        (1.255528, -0.076749, -0.178779),
        (-0.078411, 0.930809, 0.147602),
        (0.004733, 0.691367, 0.303900),
    ),
}


@dataclass
class Finding:
    rule: str
    severity: str
    location: str
    msg: str


@dataclass
class Report:
    fails: List[Finding] = field(default_factory=list)
    warns: List[Finding] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)
    accepted: Set[str] = field(default_factory=set)
    suppressed: int = 0

    def add(self, severity: str, rule: str, location: str, msg: str) -> None:
        if rule in self.accepted and not rule.startswith(NON_SUPPRESSIBLE_PREFIX):
            self.suppressed += 1
            return
        finding = Finding(rule=rule, severity=severity, location=location, msg=msg)
        if severity == "FAIL":
            self.fails.append(finding)
        else:
            self.warns.append(finding)

    def fail(self, rule: str, location: str, msg: str) -> None:
        self.add("FAIL", rule, location, msg)

    def warn(self, rule: str, location: str, msg: str) -> None:
        self.add("WARN", rule, location, msg)


# ---------------------------------------------------------------------------
# Color & perceptual distance helpers
# ---------------------------------------------------------------------------
def normalize_hex(raw: str) -> Optional[str]:
    s = raw.strip()
    if not s.startswith("#"):
        return None
    body = s[1:]
    if len(body) == 3 and all(c in "0123456789abcdefABCDEF" for c in body):
        body = "".join(c * 2 for c in body)
    if len(body) != 6 or not all(c in "0123456789abcdefABCDEF" for c in body):
        return None
    return "#" + body.upper()


def hex_to_srgb(h: str) -> Tuple[float, float, float]:
    nh = normalize_hex(h)
    if not nh:
        raise ValueError(f"Invalid hex color: {h}")
    return (
        int(nh[1:3], 16) / 255.0,
        int(nh[3:5], 16) / 255.0,
        int(nh[5:7], 16) / 255.0,
    )


def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _linear_to_xyz(r: float, g: float, b: float) -> Tuple[float, float, float]:
    x = 0.4124564 * r + 0.3575761 * g + 0.1804375 * b
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    z = 0.0193339 * r + 0.1191920 * g + 0.9503041 * b
    return x, y, z


def _xyz_to_lab(x: float, y: float, z: float) -> Tuple[float, float, float]:
    def f(t: float) -> float:
        return t ** (1.0 / 3.0) if t > 0.008856 else (7.787 * t) + (16.0 / 116.0)

    fx, fy, fz = f(x / 0.95047), f(y / 1.00000), f(z / 1.08883)
    return 116.0 * fy - 16.0, 500.0 * (fx - fy), 200.0 * (fy - fz)


def relative_luminance(h: str) -> float:
    r, g, b = (_srgb_to_linear(c) for c in hex_to_srgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(h1: str, h2: str) -> float:
    l1, l2 = relative_luminance(h1), relative_luminance(h2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def simulate_cvd_linear(h: str, mode: str) -> Tuple[float, float, float]:
    r, g, b = (_srgb_to_linear(c) for c in hex_to_srgb(h))
    m = CVD_MATRICES[mode]
    sr = max(0.0, min(1.0, m[0][0] * r + m[0][1] * g + m[0][2] * b))
    sg = max(0.0, min(1.0, m[1][0] * r + m[1][1] * g + m[1][2] * b))
    sb = max(0.0, min(1.0, m[2][0] * r + m[2][1] * g + m[2][2] * b))
    return sr, sg, sb


def cvd_delta_e(h1: str, h2: str, mode: str) -> float:
    lab1 = _xyz_to_lab(*_linear_to_xyz(*simulate_cvd_linear(h1, mode)))
    lab2 = _xyz_to_lab(*_linear_to_xyz(*simulate_cvd_linear(h2, mode)))
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(lab1, lab2)))


def is_neutral_hex(h: str) -> bool:
    r, g, b = hex_to_srgb(h)
    return (max(r, g, b) - min(r, g, b)) < 0.06


def to_inches(value: float, unit: str) -> float:
    u = unit.lower()
    if u == "in":
        return value
    if u == "mm":
        return value / 25.4
    if u == "cm":
        return value / 2.54
    if u == "pt":
        return value / 72.0
    if u == "px":
        return value / 96.0
    return value


def parse_dim_inches(text: str) -> Optional[float]:
    m = DIM_RE.search(text or "")
    if not m:
        return None
    return to_inches(float(m.group(1)), m.group(2))


# ---------------------------------------------------------------------------
# Markdown table & section parsing
# ---------------------------------------------------------------------------
def parse_md_sections(text: str) -> Dict[str, str]:
    sections: Dict[str, List[str]] = {}
    cur = "_preamble"
    sections[cur] = []
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            cur = m.group(1).strip()
            sections[cur] = []
        else:
            sections.setdefault(cur, []).append(line)
    return {k: "\n".join(v) for k, v in sections.items()}


def parse_md_table(section_text: str) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    headers: Optional[List[str]] = None
    for line in section_text.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if headers is None:
            headers = [c.lower() for c in cells]
            continue
        if all(re.fullmatch(r":?-{2,}:?", c or "-") for c in cells):
            continue
        if len(cells) >= len(headers):
            rows.append({headers[i]: cells[i] for i in range(len(headers))})
    return rows


def parse_figure_blocks(figures_section: str) -> List[Dict[str, object]]:
    blocks: List[Dict[str, object]] = []
    cur: Optional[Dict[str, object]] = None
    for line in figures_section.splitlines():
        m = re.match(r"^###\s+(F\d+)\s*[·:\-]\s*(.+?)\s*$", line)
        if m:
            if cur:
                blocks.append(cur)
            cur = {"id": m.group(1), "title": m.group(2), "fields": {}, "raw": [line]}
            continue
        if cur is None:
            continue
        cur["raw"].append(line)  # type: ignore[attr-defined]
        fm = re.match(r"^-\s+([A-Za-z][A-Za-z0-9 \-/]*):\s*(.*)$", line)
        if fm:
            key = fm.group(1).strip().lower()
            cur["fields"][key] = fm.group(2).strip()  # type: ignore[index]
    if cur:
        blocks.append(cur)
    return blocks


# ---------------------------------------------------------------------------
# Text hygiene helpers
# ---------------------------------------------------------------------------
def check_text_hygiene(
    text: str,
    location: str,
    banned_terms: Sequence[str],
    report: Report,
    *,
    is_rendered: bool,
) -> None:
    if is_rendered and INTERNAL_PATH_RE.search(text):
        m = INTERNAL_PATH_RE.search(text)
        report.fail("TXT-01", location, f"internal path or 'Source:' path printed on figure: {m.group(0)!r}")

    for term in banned_terms:
        t = term.strip()
        if not t:
            continue
        if re.search(rf"\b{re.escape(t)}\b", text, re.I):
            report.fail("TXT-02", location, f"banned or stale term '{t}' found")

    cm = CRYPTIC_CODE_RE.search(text)
    if cm:
        report.warn("TXT-03", location, f"cryptic bare parenthesized code '({cm.group(1)})'; name the item explicitly")

    nm = NON_US_RE.search(text)
    if nm:
        report.warn("TXT-04", location, f"non-US or dated spelling '{nm.group(0)}'; use US English")


def normalize_num_str(raw: str) -> str:
    return raw.replace(",", "").replace("\u2212", "-").strip()


# ---------------------------------------------------------------------------
# Rendered file checkers: SVG, PNG, PDF
# ---------------------------------------------------------------------------
def _parse_svg_length(val: Optional[str], default: float = 0.0) -> float:
    if not val:
        return default
    m = re.match(r"\s*([-\d.]+)\s*(pt|px|in|mm|cm|%)?\s*$", val, re.I)
    if not m:
        return default
    num = float(m.group(1))
    unit = (m.group(2) or "").lower()
    if unit == "in":
        return num * 72.0
    if unit == "mm":
        return num * 72.0 / 25.4
    if unit == "cm":
        return num * 72.0 / 2.54
    if unit == "px":
        return num * 72.0 / 96.0
    return num


def _parse_style_map(elem: ET.Element) -> Dict[str, str]:
    style: Dict[str, str] = {}
    raw = elem.attrib.get("style", "")
    for part in raw.split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            style[k.strip().lower()] = v.strip()
    for attr in ("font-size", "fill", "stroke", "text-anchor", "opacity", "fill-opacity"):
        if attr in elem.attrib:
            style[attr] = elem.attrib[attr].strip()
    return style


def check_svg_file(
    svg_path: Path,
    report: Report,
    *,
    target_print_width_in: float,
    inclusion_width_in: Optional[float],
    banned_terms: Sequence[str],
    expected_numbers: Optional[Set[str]],
    strict_numbers: bool,
    palette_hexes: Optional[Set[str]],
    bg_hex: str,
) -> List[str]:
    loc = svg_path.name
    try:
        tree = ET.parse(svg_path)
        root = tree.getroot()
    except Exception as exc:
        report.fail("IO-01", loc, f"could not parse SVG XML: {exc}")
        return []

    vb = root.attrib.get("viewBox", "")
    vb_parts = [float(p) for p in re.split(r"[\s,]+", vb.strip()) if p] if vb.strip() else []
    width_in = parse_dim_inches(root.attrib.get("width", ""))
    height_in = parse_dim_inches(root.attrib.get("height", ""))

    if len(vb_parts) == 4:
        vx, vy, vw, vh = vb_parts
    else:
        vx, vy = 0.0, 0.0
        vw = _parse_svg_length(root.attrib.get("width"), 504.0)
        vh = _parse_svg_length(root.attrib.get("height"), 360.0)

    saved_w_in = width_in if width_in is not None else (vw / 72.0 if vw > 0 else target_print_width_in)
    eff_w_in = inclusion_width_in if inclusion_width_in is not None else saved_w_in
    scale_factor = (eff_w_in * 72.0 / vw) if vw > 0 else 1.0

    if eff_w_in > 7.05:
        report.warn("FMT-01", loc, f"print width {eff_w_in:.2f} in exceeds standard two-column limit (7.0 in / 180 mm)")

    text_boxes: List[Tuple[str, float, float, float, float]] = []
    all_texts: List[str] = []
    svg_colors: Set[str] = set()

    for elem in root.iter():
        tag = elem.tag.split("}")[-1].lower()
        st = _parse_style_map(elem)

        for color_attr in ("fill", "stroke"):
            cval = st.get(color_attr, "")
            nh = normalize_hex(cval)
            if nh:
                svg_colors.add(nh)

        if tag == "line":
            try:
                x1, y1 = float(elem.attrib.get("x1", "0")), float(elem.attrib.get("y1", "0"))
                x2, y2 = float(elem.attrib.get("x2", "0")), float(elem.attrib.get("y2", "0"))
                tol = 1.0
                if (x1 < vx - tol or x1 > vx + vw + tol or x2 < vx - tol or x2 > vx + vw + tol
                        or y1 < vy - tol or y1 > vy + vh + tol or y2 < vy - tol or y2 > vy + vh + tol):
                    report.warn("LAY-03", loc, f"line/leader endpoint ({x1:.1f},{y1:.1f})->({x2:.1f},{y2:.1f}) extends outside viewBox")
            except ValueError:
                pass

        if tag == "text":
            txt = "".join(elem.itertext()).strip()
            if not txt:
                continue
            all_texts.append(txt)
            check_text_hygiene(txt, loc, banned_terms, report, is_rendered=True)

            # Font size check at effective print width
            fs_raw = st.get("font-size", "")
            fs_units = _parse_svg_length(fs_raw, 0.0)
            if fs_units > 0:
                eff_pt = fs_units * scale_factor
                if eff_pt < 5.5:
                    report.fail("FONT-01", loc, f"text {txt[:30]!r} has effective print size {eff_pt:.1f} pt (< 5.5 pt floor)")
                elif eff_pt < 6.5:
                    report.warn("FONT-01", loc, f"text {txt[:30]!r} has effective print size {eff_pt:.1f} pt (< 6.5 pt recommended floor)")

            # Share decimal check
            if SHARE_CONTEXT_RE.search(txt) and BARE_DECIMAL_RE.search(txt):
                report.warn("DAT-02", loc, f"share/rate label uses bare decimal instead of '%': {txt!r}")

            # Text contrast against background
            fill_hex = normalize_hex(st.get("fill", ""))
            if fill_hex and fill_hex != bg_hex:
                cr = contrast_ratio(fill_hex, bg_hex)
                if cr < 4.5:
                    report.warn("COL-02", loc, f"text {txt[:24]!r} color {fill_hex} has contrast {cr:.2f}:1 (< 4.5:1) against {bg_hex}")

            # Approximate bbox clipping & overlap check (skip rotated/transformed text)
            if "transform" not in elem.attrib and "x" in elem.attrib and "y" in elem.attrib:
                try:
                    x = float(re.split(r"[\s,]+", elem.attrib["x"].strip())[0])
                    y = float(re.split(r"[\s,]+", elem.attrib["y"].strip())[0])
                    fs = fs_units if fs_units > 0 else 8.5
                    w_est = max(fs * 0.48 * len(txt), fs * 0.6)
                    anchor = st.get("text-anchor", "start").lower()
                    if anchor == "middle":
                        x0, x1 = x - w_est / 2.0, x + w_est / 2.0
                    elif anchor == "end":
                        x0, x1 = x - w_est, x
                    else:
                        x0, x1 = x, x + w_est
                    y0, y1 = y - fs * 0.8, y + fs * 0.2
                    tol = 1.5
                    if x0 < vx - tol or x1 > vx + vw + tol or y0 < vy - tol or y1 > vy + vh + tol:
                        report.fail(
                            "LAY-01",
                            loc,
                            f"text {txt[:32]!r} bbox ({x0:.1f},{y0:.1f})-({x1:.1f},{y1:.1f}) clips outside viewBox ({vx:.0f},{vy:.0f})-({vx+vw:.0f},{vy+vh:.0f})",
                        )
                    text_boxes.append((txt, x0, y0, x1, y1))
                except ValueError:
                    pass

    # Pairwise text overlap check (require meaningful intersection > 2 pt in both axes)
    for i in range(len(text_boxes)):
        t1, ax0, ay0, ax1, ay1 = text_boxes[i]
        for j in range(i + 1, len(text_boxes)):
            t2, bx0, by0, bx1, by1 = text_boxes[j]
            ox = min(ax1, bx1) - max(ax0, bx0)
            oy = min(ay1, by1) - max(ay0, by0)
            if ox > 2.0 and oy > 2.0:
                report.warn("LAY-02", loc, f"text labels overlap: {t1[:24]!r} and {t2[:24]!r}")

    # Graphic color contrast against white (for non-neutral, non-light-chrome accents)
    for ch in sorted(svg_colors):
        if ch == bg_hex or is_neutral_hex(ch):
            continue
        cr = contrast_ratio(ch, bg_hex)
        if cr < 3.0:
            report.warn("COL-02", loc, f"graphic color {ch} has contrast {cr:.2f}:1 (< 3.0:1) against {bg_hex}")
        if palette_hexes is not None and ch not in palette_hexes:
            report.warn("COL-03", loc, f"chromatic color {ch} used in SVG is not registered in palette.json")

    # Number parity check against expected_numbers (if supplied)
    if expected_numbers:
        joined = " ".join(all_texts)
        found_nums = {normalize_num_str(m.group(0)) for m in NUM_TOKEN_RE.finditer(joined)}
        # Flag any non-trivial multi-digit or decimal/percent number not in expected set
        for tok in sorted(found_nums):
            stripped = tok.rstrip("%")
            # Ignore obvious axis ticks like 0, 50, 100, 2000, 4000, 6000, or simple integers <= 10
            if stripped in {"0", "1", "2", "3", "4", "5", "10", "20", "25", "50", "75", "100"}:
                continue
            if re.fullmatch(r"\d000?", stripped):
                continue
            if tok not in expected_numbers and stripped not in expected_numbers:
                msg = f"rendered number '{tok}' not found in verified numbers manifest"
                if strict_numbers:
                    report.fail("DAT-01", loc, msg)
                else:
                    report.warn("DAT-01", loc, msg)

    report.notes.append(f"Checked SVG {loc}: {saved_w_in:.2f} in wide, {len(all_texts)} text element(s)")
    return all_texts


def check_png_file(png_path: Path, report: Report, *, target_print_width_in: float) -> None:
    loc = png_path.name
    try:
        data = png_path.read_bytes()
    except Exception as exc:
        report.fail("IO-01", loc, f"could not read PNG: {exc}")
        return
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        report.fail("IO-01", loc, "file is not a valid PNG (invalid signature)")
        return
    width_px, height_px = struct.unpack(">II", data[16:24])

    # Parse optional pHYs chunk for embedded DPI
    embedded_dpi: Optional[float] = None
    pos = 8
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        chunk_data = data[pos + 8:pos + 8 + length]
        if ctype == b"pHYs" and length == 9:
            ppu_x, _ppu_y, unit_spec = struct.unpack(">IIB", chunk_data)
            if unit_spec == 1 and ppu_x > 0:
                embedded_dpi = ppu_x * 0.0254
            break
        if ctype == b"IEND":
            break
        pos += 12 + length

    eff_dpi = width_px / target_print_width_in if target_print_width_in > 0 else 0.0
    if eff_dpi < 295.0:
        report.warn(
            "FMT-02",
            loc,
            f"PNG width {width_px} px yields {eff_dpi:.0f} dpi at {target_print_width_in:.2f} in (< 300 dpi)",
        )
    elif embedded_dpi is not None and embedded_dpi < 295.0:
        report.warn("FMT-02", loc, f"PNG embedded pHYs metadata is {embedded_dpi:.0f} dpi (< 300 dpi)")

    report.notes.append(f"Checked PNG {loc}: {width_px}x{height_px} px (~{eff_dpi:.0f} dpi at {target_print_width_in:.2f} in)")


def check_pdf_file(pdf_path: Path, report: Report) -> None:
    loc = pdf_path.name
    try:
        raw = pdf_path.read_bytes()
    except Exception as exc:
        report.fail("IO-01", loc, f"could not read PDF: {exc}")
        return
    if not raw.startswith(b"%PDF-"):
        report.fail("IO-01", loc, "file is not a valid PDF (missing %PDF- header)")
        return
    text_latin = raw.decode("latin-1", errors="ignore")

    mb = re.search(r"/MediaBox\s*\[\s*([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s*\]", text_latin)
    if mb:
        w_pt = abs(float(mb.group(3)) - float(mb.group(1)))
        h_pt = abs(float(mb.group(4)) - float(mb.group(2)))
        w_in, h_in = w_pt / 72.0, h_pt / 72.0
        if w_in > 7.05:
            report.warn("FMT-01", loc, f"PDF MediaBox width {w_in:.2f} in exceeds standard two-column limit (7.0 in)")
        report.notes.append(f"Checked PDF {loc}: MediaBox {w_in:.2f} x {h_in:.2f} in")
    else:
        report.notes.append(f"Checked PDF {loc}: MediaBox not found in uncompressed stream")

    if re.search(r"/Subtype\s*/Type3\b", text_latin):
        report.warn("FMT-03", loc, "PDF contains Type 3 bitmapped fonts; set pdf.fonttype=42 or embed vector fonts")


# ---------------------------------------------------------------------------
# Palette & manifest checks
# ---------------------------------------------------------------------------
def check_palette_colors(entities: Dict[str, str], bg_hex: str, location: str, report: Report) -> None:
    items = [(name, normalize_hex(h)) for name, h in entities.items()]
    valid = [(name, nh) for name, nh in items if nh]
    for name, nh in valid:
        if not is_neutral_hex(nh):
            cr = contrast_ratio(nh, bg_hex)
            if cr < 3.0:
                report.warn("COL-02", location, f"entity '{name}' color {nh} has contrast {cr:.2f}:1 (< 3.0:1) against {bg_hex}")

    for i in range(len(valid)):
        n1, c1 = valid[i]
        for j in range(i + 1, len(valid)):
            n2, c2 = valid[j]
            if c1 == c2:
                report.fail("COL-03", location, f"entities '{n1}' and '{n2}' share identical hex color {c1}")
                continue
            for mode in ("protanopia", "deuteranopia", "tritanopia"):
                de = cvd_delta_e(c1, c2, mode)
                if de < 12.0:
                    report.warn(
                        "COL-01",
                        location,
                        f"'{n1}' ({c1}) and '{n2}' ({c2}) are too close under {mode} (ΔE = {de:.1f} < 12.0)",
                    )
            # Grayscale luminance separation check (only warn if BOTH CVD-close or nearly identical luminance AND same hue family)
            l_diff = abs(relative_luminance(c1) - relative_luminance(c2))
            if l_diff < 0.015:
                report.warn(
                    "COL-01",
                    location,
                    f"'{n1}' ({c1}) and '{n2}' ({c2}) have nearly identical grayscale luminance (ΔL = {l_diff:.3f}); ensure strong secondary cues",
                )


def run_checks(
    target: Path,
    *,
    numbers_path: Optional[Path] = None,
    palette_path: Optional[Path] = None,
    glossary_path: Optional[Path] = None,
    print_width_in: float = 7.0,
    strict_numbers: bool = False,
    accept: Sequence[str] = (),
) -> Report:
    report = Report()
    for rid in accept:
        if rid not in RULE_IDS or rid.startswith(NON_SUPPRESSIBLE_PREFIX):
            report.fail("IO-02", "--accept", f"invalid or non-suppressible rule ID '{rid}'")
        else:
            report.accepted.add(rid)

    if not target.exists():
        report.fail("IO-01", str(target), "target path does not exist")
        return report

    base_dir = target if target.is_dir() else target.parent
    specs_file = base_dir / "figure-specs.md" if target.is_dir() else (target if target.name == "figure-specs.md" else None)
    manifest_file = base_dir / "data-manifest.md" if target.is_dir() else None
    pal_file = palette_path or (base_dir / "palette.json" if (base_dir / "palette.json").exists() else None)
    num_file = numbers_path or (base_dir / "numbers.json" if (base_dir / "numbers.json").exists() else None)
    gloss_file = glossary_path or (base_dir / "glossary.txt" if (base_dir / "glossary.txt").exists() else None)

    # Load glossary
    banned_terms: List[str] = list(DEFAULT_BANNED_TERMS)
    if gloss_file is not None:
        if not gloss_file.exists():
            report.fail("IO-01", str(gloss_file), "glossary file does not exist")
        else:
            custom = [
                ln.strip() for ln in gloss_file.read_text(encoding="utf-8").splitlines()
                if ln.strip() and not ln.strip().startswith("#")
            ]
            banned_terms = custom

    # Load palette.json
    palette_entities: Dict[str, str] = {}
    bg_hex = "#FFFFFF"
    if pal_file is not None:
        if not pal_file.exists():
            report.fail("IO-01", str(pal_file), "palette file does not exist")
        else:
            try:
                pdata = json.loads(pal_file.read_text(encoding="utf-8"))
                bg_hex = normalize_hex(pdata.get("background", "#FFFFFF")) or "#FFFFFF"
                for ename, info in (pdata.get("entities") or {}).items():
                    h = info.get("hex") if isinstance(info, dict) else info
                    nh = normalize_hex(str(h))
                    if nh:
                        palette_entities[ename] = nh
                if palette_entities:
                    check_palette_colors(palette_entities, bg_hex, pal_file.name, report)
                report.notes.append(f"Checked palette {pal_file.name}: {len(palette_entities)} entity color(s)")
            except Exception as exc:
                report.fail("IO-01", pal_file.name, f"could not parse palette JSON: {exc}")

    # Load numbers.json
    manifest_numbers: Dict[str, Dict[str, str]] = {}
    expected_num_values: Set[str] = set()
    if num_file is not None:
        if not num_file.exists():
            report.fail("IO-01", str(num_file), "numbers file does not exist")
        else:
            try:
                ndata = json.loads(num_file.read_text(encoding="utf-8"))
                for nid, rec in ndata.items():
                    if isinstance(rec, dict):
                        val = str(rec.get("value", "")).strip()
                        manifest_numbers[nid] = {
                            "value": val,
                            "units": str(rec.get("units", "")).strip(),
                            "source": str(rec.get("source", "")).strip(),
                            "status": str(rec.get("status", "verified")).strip().lower(),
                        }
                    else:
                        val = str(rec).strip()
                        manifest_numbers[nid] = {"value": val, "units": "", "source": "", "status": "verified"}
                    if val:
                        expected_num_values.add(normalize_num_str(val))
                        expected_num_values.add(normalize_num_str(val).rstrip("%"))
                report.notes.append(f"Loaded numbers {num_file.name}: {len(manifest_numbers)} record(s)")
            except Exception as exc:
                report.fail("IO-01", num_file.name, f"could not parse numbers JSON: {exc}")

    # Parse data-manifest.md
    manifest_sources: Set[str] = set()
    if manifest_file and manifest_file.exists():
        m_secs = parse_md_sections(manifest_file.read_text(encoding="utf-8"))
        for row in parse_md_table(m_secs.get("Data Sources", "")):
            sid = row.get("id", "").strip()
            if sid:
                manifest_sources.add(sid)
        for row in parse_md_table(m_secs.get("Verified Numbers", "")):
            nid = row.get("id", "").strip()
            val = row.get("value", "").strip()
            units = row.get("units", "").strip()
            src = row.get("source", "").strip()
            status = row.get("status", "verified").strip().lower()
            if nid:
                manifest_numbers.setdefault(nid, {"value": val, "units": units, "source": src, "status": status})
                manifest_numbers[nid]["status"] = status
                if val:
                    expected_num_values.add(normalize_num_str(val))
                    expected_num_values.add(normalize_num_str(val).rstrip("%"))
                if units == "%" and BARE_DECIMAL_RE.fullmatch(val):
                    report.warn("DAT-02", f"data-manifest.md:{nid}", f"percentage quantity '{nid}' uses bare decimal '{val}'")
        report.notes.append(
            f"Checked manifest {manifest_file.name}: {len(manifest_sources)} source(s), {len(manifest_numbers)} number(s)"
        )

    # Parse figure-specs.md
    file_inclusion_widths: Dict[str, float] = {}
    if specs_file and specs_file.exists():
        s_text = specs_file.read_text(encoding="utf-8")
        s_secs = parse_md_sections(s_text)

        # Shared Palette Map check vs palette.json
        spec_palette: Dict[str, str] = {}
        for row in parse_md_table(s_secs.get("Shared Palette Map", "")):
            ent = row.get("entity", "").strip()
            hx = normalize_hex(row.get("hex", ""))
            if ent and hx:
                if ent in spec_palette and spec_palette[ent] != hx:
                    report.fail("COL-03", "figure-specs.md", f"entity '{ent}' assigned conflicting colors {spec_palette[ent]} vs {hx}")
                spec_palette[ent] = hx
                if ent in palette_entities and palette_entities[ent] != hx:
                    report.fail("COL-03", "figure-specs.md", f"entity '{ent}' hex {hx} conflicts with palette.json ({palette_entities[ent]})")
        if spec_palette and not palette_entities:
            check_palette_colors(spec_palette, bg_hex, "figure-specs.md", report)
            palette_entities = dict(spec_palette)

        # Shared Axis Ranges
        shared_axes: Dict[str, str] = {}
        for row in parse_md_table(s_secs.get("Shared Axis Ranges", "")):
            q = row.get("quantity", "").strip().lower()
            rng = row.get("range", "").strip().lower()
            if q and rng:
                shared_axes[q] = rng

        # Per-figure specs
        observed_axes: Dict[str, Tuple[str, str]] = {}
        figs = parse_figure_blocks(s_secs.get("Figures", ""))
        for fg in figs:
            fid = str(fg["id"])
            fields: Dict[str, str] = fg["fields"]  # type: ignore[assignment]
            loc = f"figure-specs.md:{fid}"

            prov = fields.get("provenance", "")
            prov_tags = {t for t in VALID_PROVENANCE_TAGS if t in prov.lower()}
            if not prov_tags:
                report.fail("PRV-01", loc, "missing empirical provenance tag ([measured data], [simulation], [model prediction], or [conceptual schematic])")

            is_pure_schematic = prov_tags == {"[conceptual schematic]"}
            src_field = fields.get("sources", "")
            src_ids = re.findall(r"\bD\d+\b", src_field)
            if not is_pure_schematic and not src_ids:
                report.fail("PRV-02", loc, "non-schematic figure missing Sources (D ID)")
            for sid in src_ids:
                if manifest_sources and sid not in manifest_sources:
                    report.fail("PRV-02", loc, f"source '{sid}' not found in data-manifest.md")

            num_ids = re.findall(r"\bN\d+\b", fields.get("numbers", ""))
            for nid in num_ids:
                if manifest_numbers and nid not in manifest_numbers:
                    report.fail("PRV-02", loc, f"number ID '{nid}' not found in manifest")
                elif nid in manifest_numbers:
                    st = manifest_numbers[nid].get("status", "verified")
                    if st == "gap":
                        report.fail("PRV-03", loc, f"number '{nid}' has status 'gap' and must not be plotted")
                    elif st == "unverified":
                        report.warn("PRV-04", loc, f"number '{nid}' is still 'unverified'")

            # Widths & effective print font sizes
            saved_w = parse_dim_inches(fields.get("saved width", "")) or print_width_in
            incl_w = parse_dim_inches(fields.get("inclusion width", "")) or saved_w
            if incl_w > 7.05:
                report.warn("FMT-01", loc, f"inclusion width {incl_w:.2f} in exceeds standard two-column limit (7.0 in)")
            scale = incl_w / saved_w if saved_w > 0 else 1.0

            for role, pt_str in FONT_ROLE_RE.findall(fields.get("font sizes", "")):
                eff_pt = float(pt_str) * scale
                rlow = role.lower()
                if eff_pt < 5.5:
                    report.fail("FONT-01", loc, f"{role} effective print size {eff_pt:.1f} pt (< 5.5 pt floor)")
                elif rlow in {"title", "axis"} and eff_pt < 8.0:
                    report.warn("FONT-01", loc, f"{role} effective print size {eff_pt:.1f} pt (< 8.0 pt floor)")
                elif eff_pt < 6.5:
                    report.warn("FONT-01", loc, f"{role} effective print size {eff_pt:.1f} pt (< 6.5 pt floor)")

            # Entity palette membership
            if palette_entities and fields.get("entities"):
                for ent in [e.strip() for e in fields["entities"].split(",") if e.strip()]:
                    if ent not in palette_entities:
                        report.fail("COL-03", loc, f"entity '{ent}' not declared in Shared Palette Map / palette.json")

            # Axis consistency
            if fields.get("axes"):
                for part in fields["axes"].split(";"):
                    if ":" not in part:
                        continue
                    q_raw, r_raw = part.split(":", 1)
                    q, r = q_raw.strip().lower(), r_raw.strip().lower()
                    if q in shared_axes and shared_axes[q] != r:
                        report.warn("AXS-01", loc, f"axis '{q_raw.strip()}' range '{r_raw.strip()}' differs from Shared Axis Ranges ('{shared_axes[q]}')")
                    if q in observed_axes and observed_axes[q][1] != r:
                        report.warn("AXS-01", loc, f"axis '{q_raw.strip()}' range '{r_raw.strip()}' differs from {observed_axes[q][0]} ('{observed_axes[q][1]}')")
                    observed_axes.setdefault(q, (fid, r))

            # Caption provenance & text hygiene
            caption = fields.get("caption", "")
            if caption:
                if not any(t in caption.lower() for t in VALID_PROVENANCE_TAGS):
                    report.fail("PRV-01", loc, "caption missing trailing empirical provenance tag")
                check_text_hygiene(caption, f"{loc}:caption", banned_terms, report, is_rendered=False)

            # File existence + map inclusion widths
            for fname in [f.strip() for f in fields.get("file", "").split(",") if f.strip()]:
                file_inclusion_widths[fname] = incl_w
                if target.is_dir() and not (base_dir / fname).exists():
                    report.warn("PRV-05", loc, f"referenced figure file '{fname}' does not exist in {base_dir.name}/")

        report.notes.append(f"Checked specs {specs_file.name}: {len(figs)} figure(s)")

    # Check rendered files
    rendered_files: List[Path] = []
    if target.is_dir():
        for ext in ("*.svg", "*.png", "*.pdf"):
            rendered_files.extend(sorted(target.glob(ext)))
    elif target.suffix.lower() in {".svg", ".png", ".pdf"}:
        rendered_files.append(target)

    palette_hex_set = set(palette_entities.values()) if palette_entities else None
    for rf in rendered_files:
        ext = rf.suffix.lower()
        incl_w = file_inclusion_widths.get(rf.name)
        if ext == ".svg":
            check_svg_file(
                rf,
                report,
                target_print_width_in=print_width_in,
                inclusion_width_in=incl_w,
                banned_terms=banned_terms,
                expected_numbers=expected_num_values or None,
                strict_numbers=strict_numbers,
                palette_hexes=palette_hex_set,
                bg_hex=bg_hex,
            )
        elif ext == ".png":
            check_png_file(rf, report, target_print_width_in=incl_w or print_width_in)
        elif ext == ".pdf":
            check_pdf_file(rf, report)

    return report


def format_report(report: Report) -> str:
    status = "FAIL" if report.fails else ("PASS WITH WARNINGS" if report.warns else "PASS")
    lines = [
        "# Figure Check Report",
        "",
        f"**Status:** {status} ({len(report.fails)} FAIL, {len(report.warns)} WARN"
        + (f", {report.suppressed} suppressed" if report.suppressed else "")
        + ")",
        "",
        "## Summary",
    ]
    for n in report.notes or ["No files checked."]:
        lines.append(f"- {n}")
    lines.extend(["", "## FAIL"])
    if report.fails:
        for f in report.fails:
            lines.append(f"- [FAIL:{f.rule}] {f.location}: {f.msg}")
    else:
        lines.append("- None.")
    lines.extend(["", "## WARN"])
    if report.warns:
        for w in report.warns:
            lines.append(f"- [WARN:{w.rule}] {w.location}: {w.msg}")
    else:
        lines.append("- None.")
    lines.extend([
        "",
        "## Visual-Audit Reminders (`[visual-audit]`)",
        "- Automated checks do not verify 5-second focal hierarchy, curve-to-label vertical order, icon recognizability, arrowhead visibility, math operator spacing, or semantic endpoint accuracy. Inspect every rendered figure at 100% print width using `references/visual-audit-protocol.md`.",
    ])
    return "\n".join(lines) + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Check academic figure specs, manifests, and rendered SVG/PNG/PDF files.")
    ap.add_argument("target", nargs="?", type=Path, help="Figure directory or single file (.svg, .png, .pdf, .md)")
    ap.add_argument("--numbers", type=Path, help="Path to verified numbers.json")
    ap.add_argument("--palette", type=Path, help="Path to shared palette.json")
    ap.add_argument("--glossary", type=Path, help="Path to banned/stale terms glossary.txt")
    ap.add_argument("--print-width-in", type=float, default=7.0, help="Target print width in inches (default: 7.0)")
    ap.add_argument("--strict-numbers", action="store_true", help="Treat unmapped rendered numbers as FAIL instead of WARN")
    ap.add_argument("--accept", action="append", default=[], help="Suppress a verified non-IO rule ID (repeatable)")
    ap.add_argument("--list-rules", action="store_true", help="Print the authoritative rule catalog and exit")
    args = ap.parse_args(argv)

    if args.list_rules:
        for rid, sev, desc in RULE_CATALOG:
            print(f"- `{rid}` ({sev}): {desc}")
        return 0

    if args.target is None:
        ap.error("target path is required unless --list-rules is passed")

    report = run_checks(
        args.target,
        numbers_path=args.numbers,
        palette_path=args.palette,
        glossary_path=args.glossary,
        print_width_in=args.print_width_in,
        strict_numbers=args.strict_numbers,
        accept=args.accept,
    )
    print(format_report(report), end="")
    return 1 if report.fails else 0


if __name__ == "__main__":
    sys.exit(main())
