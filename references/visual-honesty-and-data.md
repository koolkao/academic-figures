# Visual honesty, data provenance, and captions

A publication figure is an empirical record, not an illustration. Every pixel that looks like data
must trace to real, verified analysis outputs, and every visual simplification must be disclosed
honestly.

## 1. Script-driven provenance (zero hand-typed numbers)

- **Every number on a figure is read by script from saved results files.** That includes real
  result cards inside method schematics. Never hand-type numbers into plotting scripts, SVG text, or
  annotations.
- **Verified number registry (`data-manifest.md` / `numbers.json`):** record the source file,
  commit/version, and exact formatted display value for every printed number (`N01`, `N02`, …).
  Where critical quantities are derived, assert exact agreement (e.g., recomputing an exact bound
  from counts to machine precision, or cross-checking against an independent implementation) before
  drawing.
- **Verified recomputation of intermediate steps:** when a visual expands an unstored intermediate
  step (e.g., one real object's state matrix), import and call the project's *own* analysis code —
  never reimplement the model — and verify exact equality with the stored headline output first.
- **Derive annotations from data, never hard-code them:** hard-coded markers (like `"fallback"` or
  old subset labels) silently survive across builds and become false.
- **Read metadata before calling a figure final:** inspect any `about` / run-status field in source
  data files so draft, exploratory, or failed runs never masquerade as final results.
- **Keep internal paths off the figure:** never print local file paths, commit hashes, or
  `"Source: /path/to/file.csv"` strings on the graphic itself. Store machine provenance in
  `data-manifest.md`, hidden file metadata, or the build log.

## 2. Empirical boundary: measured vs. schematic

Tag every panel and caption explicitly with one of four provenance tags:

- **`[measured data]`** — directly observed or experimentally measured values.
- **`[simulation]`** — outputs computed from a specified simulation model and run record.
- **`[model prediction]`** — analytical or fitted model curves/projections.
- **`[conceptual schematic]`** — structural diagrams, causal DAGs, or workflow illustrations with
  no data (`DATA: no data (schematic)`).

Enforce the boundary rigorously:
- **Never draw invented shapes that look like computed outputs:** compute contours and density
  boundaries from stored arrays (never sketch approximate ellipses); never draw smooth illustrative
  curves with numeric axis ticks.
- **Mark non-scaled or planned elements explicitly:** label schematic widths/diameters `"not to
  scale"`, mark synthetic geometry boundaries in the legend, and draw planned/unbuilt system
  components with **dashed** borders/lines.
- **Name the exact endpoint plotted:** never label a cumulative-exposure contour as an
  instantaneous threshold, or a surrogate metric as a clinical outcome. State unknowns transparently
  in the caption when a threshold or mechanism is unmeasured.
- **Label exploratory, post hoc, and illustrative panels clearly** both on the figure and in the
  caption, keeping prespecified and post hoc results visually distinct (e.g., separate marker or
  explicit superscript note).

## 3. Honest axes, encodings, and units

- **One y-axis per panel:** never use dual y-axes; use aligned small multiples instead.
- **Shared scales across compared panels:** never auto-range two compared panels or heat maps
  separately. Keep identical axes, domains, crops, and colormap limits for the same named quantity
  across figures in the paper.
- **Missing data stays missing — never plot as zero:** unscored, missing, or unrun cells must be
  omitted or drawn with a distinct neutral `"No data"` / `"Not run"` crosshatch, never plotted at
  `0`.
- **Axis limits never hide data:** verify `data_min ≥ axis_min` and `data_max ≤ axis_max`. If an
  off-scale outlier would crush the main range, clip it to the panel edge using the same marker
  plus its **exact numeric label** rather than silently dropping it or inventing an opaque glyph.
- **Reader's units:**
  - Show proportions, rates, and shares as **percentages** (`0%–100%`, `14.5%`), not bare decimals
    (`0.145`). (`p`-values and significance levels `α` stay decimal.)
  - Label odds explicitly as **odds** (`12:1`) with the plain quantity name (`"odds of a false
    positive"`).
  - Show bias with its **sign**; use log or square-root scales whenever values span decades or
    crowd near zero, and label the transformed scale explicitly on the axis.
  - When two axes represent a tradeoff, add a directional cue (*"Lower-left is better on both"*).
  - Keep no hidden smoothing or extrapolation; keep uncertainty (CI, SE, IQR, or individual points
    where `n` allows) visible.
- **Mark where real-world cases sit:** on parameter or sensitivity axes, shade or mark published
  real-world values and label them `"reported …"` (e.g., `"reported healthy range"`) so they are
  not mistaken for universal bounds.
- **Explain every mark and CI asymmetry:** if some points show confidence intervals and others do
  not, or if observed values appear alongside model estimates, explain the distinction visibly in
  the legend and caption (e.g., `"hollow marker = too few events to estimate CI; upper bound
  only"`, `"open circle = observed"`).
- **Status glyphs:** when encoding qualitative status (supported / partial / unsupported / unknown),
  prefer clean geometric fill progressions (filled / half-filled / open or contrasting circle, with
  neutral gray outline for unknown, named in the key) over cluttered check/cross soup.

## 4. Clinical, biological, and experimental imagery

- Preserve **intrinsic aspect ratio** — never stretch, arbitrarily flip, or re-center anatomical
  or experimental images purely for composition.
- Always include an adjacent **scale bar** and clear **orientation markers** (e.g., anatomical or
  spatial axes).
- **Never tint clinical or experimental grayscale imagery** (e.g., X-ray, fluoroscopy, ultrasound,
  microscopy) with decorative false color.
- Label any magnified trace or inset explicitly so it never reads as a larger physical magnitude.

## 5. Captions, lock-step revisions, and interactive companions

- **Finding-first captions:** open with the main empirical conclusion, define every symbol, line
  style, marker, and color, state counts paired with their baselines (`k of n; baseline m of n`)
  and reference conditions, quote formal criteria verbatim (paraphrased criteria drift), and close
  with the provenance tag (`[measured data]`, `[simulation]`, `[model prediction]`, or
  `[conceptual schematic]`).
- **Protect captions during prose edits:** run the same number-preservation check on figure legends
  and captions as on body prose. If an LLM rewrite corrupts a caption, restore it from the verified
  version rather than patching.
- **Lock-step regeneration:** rebuild all affected figures whenever a number, method, terminology
  choice, or spelling changes, and list every changed on-screen value. Never leave a known-wrong
  figure in a draft — mark un-rebuilt figures `pending` or `DEFECT` until replaced. Shared
  collaborator copies always come from the current manuscript build, never separately edited files.
- **Interactive / animated companions:** deliver as a single self-contained file with embedded
  fonts, support both row and column comparisons, use varied concrete domain examples per scenario
  (shared with manuscript tables and videos), and **never let a displayed metric transiently reset
  to `0` or show a wrong intermediate value during replay** (keep data markers fixed while
  explanatory animations run).

## 6. Third-party and reproduced figures

- Verify the exact license before reproducing any external figure:
  - **CC BY / CC BY-NC:** reusable with full attribution (confirm venue accepts NC if applicable).
  - **No-Derivatives (ND):** cropping, relabeling, or adding callout marks counts as an adaptation —
    cite the work instead of modifying the image.
- Read the original figure caption carefully: individual sub-panels in a published paper may belong
  to a third party under a different license.
- **Copyrighted textbooks and atlases** are strictly for internal study — never place them in a
  manuscript figure.
