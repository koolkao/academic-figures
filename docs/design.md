# Design: academic-figures

Date: 2026-12-13 (v0.1.0).

## Why

Scientific manuscripts and talks live or die on their figures, yet AI-assisted figure workflows fail
in predictable, repeatable ways: tiny fonts after print scaling, clipped edges and colliding labels,
drifting series colors across figures, stale hand-typed numbers after manuscript revisions,
conceptual cartoons posing as results, unlabelled missing data plotted as zero, and dense grids
with unexplained empty cells.

Within the companion skill suite:
- [`academic-manuscript-writer`](https://github.com/koolkao/academic-manuscript-writer) owns the
  story spine, section architecture, Claims-Evidence Ledger, and high-level figure sequencing, but
  explicitly treats publication-figure engineering and detailed visual QC as out of scope.
- [`academic-humanizer`](https://github.com/koolkao/academic-humanizer) owns sentence-level prose
  scrubbing and token-level preservation.
- [`academic-video-scriptwriter`](https://github.com/koolkao/academic-video-scriptwriter) owns
  tool-neutral video scripts and storyboards.

`academic-figures` fills the missing layer: **tool-neutral publication figure specification, data
provenance locking, visual/multimodal auditing, and automated pre-submission checking** — paired
with clean rendering-stack conventions so any engineer or plotting script (Python `matplotlib` +
SVG/diagramming primary, R `ggplot2` secondary) can produce crisp, verifiable figures.

## Goals

- Produce **tool-neutral, build-ready figure specifications** (`figure-specs.md`) and a **verified
  data manifest** (`data-manifest.md` + optional `numbers.json` / `palette.json` / `glossary.txt`)
  where every plotted value traces to a real analysis output and every panel declares its
  empirical status (`[measured data]`, `[simulation]`, `[model prediction]`, or
  `[conceptual schematic]`).
- Enforce **print-size legibility, visual clarity, and color accessibility** before submission:
  effective font floors at actual print width, consistent entity-to-color mapping across all
  figures, dual encoding, CVD (protan, deutan, tritan) and grayscale contrast checks, and shared
  axis scales across comparable panels.
- Catch mechanical defects automatically via a zero-dependency stdlib Python 3.9+ checker
  (`scripts/check_figures.py`) covering **both** structured specs/manifests **and** rendered
  artifacts (`.svg`, `.png`, `.pdf`), while pairing it with a crisp **multimodal visual audit
  protocol** (`figure-audit.md`) for semantic and perceptual checks code cannot judge.
- Keep `academic-figures` cleanly tool-neutral: specifications describe visual intent, encodings,
  exact data bindings, print dimensions, and layout contracts without tying the workflow to one
  plotting library, while `references/rendering-stacks.md` supplies concrete implementation recipes
  for Python (`matplotlib`) + SVG/diagramming (primary) and R (`ggplot2`, secondary).

## Non-goals

- Generating or executing plotting code directly inside the skill checker, running statistical
  analyses on raw data, or inventing placeholder/illustrative data values.
- Using AI raster image generation for data plots or measurements (purely decorative art has no
  place in measured figures).
- Replacing domain peer review or a human proofread at final print size.

## Key decisions

| Topic | Decision |
| --- | --- |
| Core scope | Tool-neutral figure specification, provenance tracking, automated artifact/spec checking, and multimodal visual auditing (modeled on `academic-video-scriptwriter`'s clean spec + checker separation). |
| Rendering stacks | Tool-neutral core; `references/rendering-stacks.md` provides primary recipes for Python (`matplotlib` + vector SVG/diagramming for schematics & composites) and secondary guidance for R (`ggplot2`). |
| Automated checker | Stdlib-only `scripts/check_figures.py` (Python 3.9+; zero external dependencies). Audits `figure-specs.md`, `data-manifest.md`, optional `numbers.json` / `palette.json` / `glossary.txt`, and rendered `.svg`, `.png`, and `.pdf` files with two tiers (`FAIL` / `WARN`), exact Rule IDs, `--accept`, and `--list-rules`. |
| Visual audit boundary | Automated checks handle geometry, print font math, clipping, text overlaps, CVD ΔE / contrast, DPI, embedded fonts, forbidden paths/stale terms, and number parity; the multimodal audit handles semantic meaning, icon recognizability, curve-to-label order, arrowhead clarity, and 5-second hierarchy. |
| Cross-skill alignment | Uses the same provenance tags (`[measured data]`, `[conceptual schematic]`, plus `[simulation]` and `[model prediction]`), the same `D`/`C` evidence-status discipline (`verified | unverified | gap`), plain US English, and neutral method naming as `academic-manuscript-writer`, `academic-humanizer`, and `academic-video-scriptwriter`. |
| Licensing | 100% original text and code under MIT. Worked example uses synthetic summary statistics derived from CC0-1.0 Palmer Penguins. |
