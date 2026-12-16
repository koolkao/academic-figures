# Changelog

## 0.1.1 (2026-12-16) — Image ↔ caption ↔ referring-prose triangulation

- **Multimodal visual audit protocol (`SKILL.md`, `references/visual-audit-protocol.md`,
  `templates/figure-audit.md`, `examples/penguin-figures/figure-audit.md`, `README.md`):** upgraded
  the fresh-context proofread workflow and checklist item #18 to explicitly triangulate each
  rendered figure against **both** its full caption **and** every manuscript body sentence referring
  to it (panel letters, effect direction, sample sizes, conditions, baselines, cited numbers, plus
  row-by-row parity with companion tables), treating image/caption/body contradictions as
  `DEFECT — HOLD`.

## 0.1.0 (2026-12-13) — Initial release

- **Core skill (`SKILL.md`):** tool-neutral figure specification, data-provenance locking,
  automated checking, and multimodal visual auditing across four modes (`spec`, `audit`, `check`,
  `handoff`).
- **References (`references/`):**
  - `figure-design-and-layout.md`: results-first paper figures, headline figure patterns (defect +
    fix side by side, method generality proved with real data, causal DAG spines, one-real-object
    walkthroughs), data-direction layouts, scan headers, small-multiples diff highlighting,
    grid-cell completeness, print-size font floors, direct labels, and quiet `#3A3A3A` icons.
  - `visual-honesty-and-data.md`: script-driven provenance, `[measured data]` / `[simulation]` /
    `[model prediction]` / `[conceptual schematic]` boundary, missing ≠ zero, shared axes,
    reader's units (`%`, odds, signed bias), `"reported ..."` real-world anchors, clinical imagery
    rules, lock-step caption parity, interactive companion rules, and third-party licensing.
  - `color-and-accessibility.md`: shared `palette.json` map, print-safe Okabe–Ito variants with
    verified CVD and luminance separation, dual encoding, sequential/diverging colormaps, visible
    reference bands, and high-contrast backing boxes.
  - `visual-audit-protocol.md`: automated vs. visual boundary, 5-second test, 18-point checklist,
    and `PASS` / `REVISE` / `DEFECT — HOLD` verdicts.
  - `output-format.md` & `rendering-stacks.md`: checker markup contract plus concrete recipes for
    Python (`matplotlib`) + vector SVG/diagramming (primary) and R (`ggplot2`, secondary).
- **Templates (`templates/`):** `figure-specs.md`, `data-manifest.md`, and `figure-audit.md`.
- **Zero-dependency checker (`scripts/check_figures.py`, Python 3.9+):** audits specs, manifests,
  `palette.json`, `numbers.json`, `glossary.txt`, and rendered `.svg`, `.png`, and `.pdf` files
  with 24 rules (`IO-*`, `PRV-*`, `DAT-*`, `FONT-*`, `LAY-*`, `COL-*`, `AXS-*`, `FMT-*`, `TXT-*`).
- **Worked example & tests:** CC0-1.0 `examples/penguin-figures/` passing with `0 FAIL, 0 WARN`,
  and unit/regression/rule-sync tests in `tests/test_check_figures.py`.
