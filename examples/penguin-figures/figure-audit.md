# Figure audit: Palmer Archipelago Penguin Body Mass (Worked Example)

## Audit Scope

- Audited artifacts: `figure-specs.md`, `data-manifest.md`, `palette.json`, `numbers.json`,
  `glossary.txt`, `fig1-species-mass.svg`
- Mode: Automated check + worked-example spec audit
- Proof scale: 100% print width (`7.0 in` / `178 mm`)
- Overall verdict: `PASS`

## Automated Check (`scripts/check_figures.py`)

- Command: `python3 scripts/check_figures.py examples/penguin-figures`
- Result: `0 FAIL, 0 WARN`
- Accepted waivers (`--accept`): None.

## Multimodal Visual Audit Scorecard

| # | Check | Status | Evidence / Action |
| --- | --- | --- | --- |
| 1 | 5-second focal hierarchy matches caption opening | PASS | Gentoo mass separation (5076 g vs. ~3700 g) dominates Panel A immediately. |
| 2 | Thesis fit (original results; main vs. Supplement / table) | PASS | Original computed summary results in both panels. |
| 3 | Print legibility at 100% width (no shrunk text) | PASS | Drawn at exact 7.0 in width; all text ≥ 7.5 pt, primary labels ≥ 8.5 pt. |
| 4 | Zero collisions or clipping (labels, boxes, arrows, edges) | PASS | Verified by SVG bbox/viewBox check and visual inspection. |
| 5 | Direct-label vertical order matches curves; clean leaders | PASS | Direct value labels align horizontally with each species row. |
| 6 | Bold row headers, section headers, top quantity label, bold panel conclusions | PASS | Bold species row headers and bold panel conclusion lines present. |
| 7 | Math operator spacing (`∑ ∏ ∫`), glyphs, title wrapping, visible arrowheads | N/A | No complex math operators or DAG arrowheads in F01. |
| 8 | Zero cryptic `(N)` codes, internal paths, debug text, or condescending terms | PASS | Verified clean by `TXT-01`–`TXT-04`. |
| 9 | Shared palette & dual encoding consistent across all figures | PASS | Validated Okabe–Ito (`#0072B2`, `#D55E00`, `#009E73`) + circle/square/triangle. |
| 10 | Reference-band contrast & text backing boxes over imagery | N/A | No shaded reference bands or raster imagery. |
| 11 | Icons uniform dark gray (`#3A3A3A`) and unambiguously recognizable | N/A | No category icons used. |
| 12 | Visual legend matches plotted marks; placed outside data | PASS | Direct labels and species row headers eliminate legend clutter. |
| 13 | Clinical/experimental imagery: aspect, untinted grayscale, scale bar, no redaction bleed | N/A | Vector data chart only. |
| 14 | Honest axes (one y-axis, shared ranges, no hidden data, missing ≠ 0) | PASS | Single axis per panel; 0–6000 g and 0%–100% cover all values cleanly. |
| 15 | All `R × C` grid cells and marker/CI asymmetries explained | PASS | All 3 species present with ±1 SD intervals. |
| 16 | Reader's units (`%`, odds, signed bias) and `"reported ..."` real-world anchors | PASS | Shares rendered as `%` (`44.2%`, `36.0%`, `19.9%`). |
| 17 | Empirical provenance tags, dashed planned parts, exact endpoint names | PASS | `[measured data]` tagged in footer and caption. |
| 18 | Image ↔ caption ↔ referring-prose triangulation (panel letters, direction, numbers, companion table rows) | PASS | Every plotted value, panel letter, and direction matches caption and `numbers.json` (`N01`–`N08`) verbatim (standalone figure example; no external manuscript text). |

## Defects & Fixes

- None.
