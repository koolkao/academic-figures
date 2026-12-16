# Figure audit: <Manuscript or Project Title>

## Audit Scope

- Audited artifacts: `<list exact files inspected, including rendered images, captions, and referring manuscript excerpts>`
- Mode: `<Automated + Multimodal visual proofread | Text-only spec audit>`
- Proof scale: `<100% print width (e.g., 7.0 in / 180 mm)>`
- Overall verdict: `<PASS | REVISE | DEFECT — HOLD>`

## Automated Check (`scripts/check_figures.py`)

- Command: `python3 scripts/check_figures.py <target>`
- Result: `<0 FAIL, 0 WARN>`
- Accepted waivers (`--accept`): `<None, or RULE_ID + rationale>`

## Multimodal Visual Audit Scorecard

Mark each item `PASS`, `FIX`, `N/A`, or `[visual-audit]` (when no rendered image was supplied).

| # | Check | Status | Evidence / Action |
| --- | --- | --- | --- |
| 1 | 5-second focal hierarchy matches caption opening | | |
| 2 | Thesis fit (original results; main vs. Supplement / table) | | |
| 3 | Print legibility at 100% width (no shrunk text) | | |
| 4 | Zero collisions or clipping (labels, boxes, arrows, edges) | | |
| 5 | Direct-label vertical order matches curves; clean leaders | | |
| 6 | Bold row headers, section headers, top quantity label, bold panel conclusions | | |
| 7 | Math operator spacing (`∑ ∏ ∫`), glyphs, title wrapping, visible arrowheads | | |
| 8 | Zero cryptic `(N)` codes, internal paths, debug text, or condescending terms | | |
| 9 | Shared palette & dual encoding consistent across all figures | | |
| 10 | Reference-band contrast & text backing boxes over imagery | | |
| 11 | Icons uniform dark gray (`#3A3A3A`) and unambiguously recognizable | | |
| 12 | Visual legend matches plotted marks; placed outside data | | |
| 13 | Clinical/experimental imagery: aspect, untinted grayscale, scale bar, no redaction bleed | | |
| 14 | Honest axes (one y-axis, shared ranges, no hidden data, missing ≠ 0) | | |
| 15 | All `R × C` grid cells and marker/CI asymmetries explained | | |
| 16 | Reader's units (`%`, odds, signed bias) and `"reported ..."` real-world anchors | | |
| 17 | Empirical provenance tags, dashed planned parts, exact endpoint names | | |
| 18 | Image ↔ caption ↔ referring-prose triangulation (panel letters, direction, numbers, companion table rows) | | |

## Defects & Fixes

- None.
