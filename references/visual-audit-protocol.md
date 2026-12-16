# Multimodal visual audit protocol

Automated checks catch geometry, font-floor math, clipping, CVD distance, DPI, and number drift,
but they cannot see whether a curve label sits in the wrong order, an icon looks like a
speedometer instead of a microscope, or an arrow pierces the last letter of a panel title. Every
publication figure requires **both** `scripts/check_figures.py` and a visual proofread at final
print size.

## 1. Automated vs. visual boundary

| Failure class | Automated (`check_figures.py`) | Visual audit (`figure-audit.md`) |
| --- | --- | --- |
| Effective font pt below print floor (`font_pt × inclusion / saved`) | **Yes** (`FONT-01`) | Confirm legibility at 100% print scale |
| Text/elements clipped at canvas or panel edge | **Yes** (`LAY-01` in SVG) | Confirm raster PNG/PDF edges & gutters |
| Overlapping text boxes / axis title colliding with header | **Yes** (`LAY-02` in SVG) | Confirm against plotted marks/curves/arrows |
| Leaders ending outside panel or crossing text | Partial (`LAY-03` in SVG) | **Yes** — verify clean routing & arrowheads |
| Vertical order of direct labels matching curves | No | **Yes** — check top-to-bottom endpoint order |
| Colorblind (protan/deutan/tritan) & grayscale ΔE / contrast | **Yes** (`COL-01`, `COL-02`) | Confirm perceptual separation & band visibility |
| Series-to-color consistency across figures | **Yes** (`COL-03`) | Confirm visual legend matches plotted marks |
| Shared axis ranges across comparable figures | **Yes** (`AXS-01`) | Confirm axis limits never hide data |
| Print width, DPI (`≥ 300`), embedded PDF fonts (no Type 3) | **Yes** (`FMT-01`, `FMT-02`, `FMT-03`) | Confirm crisp rendering & no raster blur |
| Number parity vs. `numbers.json`, stale/banned terms, cryptic `(4)`, internal paths | **Yes** (`DAT-01`, `TXT-01`–`TXT-04`) | Confirm exact reference condition & caption fidelity |
| Decimals where percentages belong on shares | **Yes** (`DAT-02`) | Confirm unit clarity (`%`, odds, signed bias) |
| Provenance tags (`[measured data]` vs. `[conceptual schematic]`) | **Yes** (`PRV-01`, `PRV-02`) | Confirm schematics never masquerade as data |
| Ambiguous icons, indistinguishable series, wrong endpoint label, blur/redaction eating text, math spacing (`∑ ∏ ∫`), 5-second hierarchy | No | **Yes** — visual & semantic inspection |
| **Image ↔ caption ↔ referring-prose triangulation** (panel letters, effect direction, cited numbers, companion table rows) | No | **Yes** — inspect rendered image alongside full caption and all body sentences referencing the figure |

## 2. Fresh-context proofread workflow

When auditing finished figures before submission or sharing:

1. **Render at final print size** (e.g., 180 mm / 7.0 in wide PNG at 300 dpi, or a contact sheet
   grouping all figures for cross-figure comparison).
2. **Run `scripts/check_figures.py` first** and resolve every mechanical `FAIL`.
3. **Inspect the rendered images directly — with full caption and referring prose** (ideally in a
   fresh subagent or second review pass that receives the rendered images, their full captions,
   every manuscript body-text sentence referencing each figure, `figure-specs.md`,
   `data-manifest.md`, and this rubric — without drafting rationalizations). Triangulating the
   rendered graphic against both caption and referring body text catches misassigned panel letters
   (`Fig. 2B` vs. `2C`), inverted direction claims, and stale prose numbers that checking a figure
   in isolation misses.
4. **In text-only mode** (when rendered image files are not supplied), audit specs, data bindings,
   palette consistency, and captions, and explicitly mark all image-only items **`[visual-audit]`**
   rather than guessing.

## 3. The 5-second test + 18-point visual audit checklist

Open each figure at 100% print width and record concrete evidence in `figure-audit.md`:

### A. First-glance 5-second test
1. **Focal hierarchy:** What jumps out first? Does the visual focal anchor match the caption's
   opening conclusion sentence?
2. **Thesis fit:** Does this figure earn its main-text slot (original computed results carrying the
   story), or should it move to the Supplement or become a table?

### B. Text, layout, and chrome
3. **Print legibility:** Are titles, axis labels, tick values, direct labels, and inset notes
   effortlessly readable at 100% print scale without zooming?
4. **No collisions or clipping:** Any text touching or overlapping another label, a box edge, an
   arrow, a plotted curve/marker, a badge/chip, or the canvas border?
5. **Direct-label order & leaders:** Do direct labels sit in the exact vertical order of their
   curves, with clean leaders (≤ 1 bend, ending inside the panel)?
6. **Orientation & succinctness:** Are row headers bold on *both* columns, section headers clearly
   grouped, plain key quantity named *above* the plot, exact-condition panel titles used, and one
   bold conclusion line (`→ …`) visible per panel without excessive text or wasted empty space?
7. **Math, glyphs, & arrowheads:** Any cramped spacing around large operators (`∑`, `∏`, `∫`),
   missing-glyph fallback boxes, unwrapped titles, or arrowheads too small at print width?
8. **No cryptic codes or clutter:** Zero bare `"(4)"` codes, internal file paths, `"Source: ..."`,
   dev/debug labels, or condescending terms (`naive`, `toy`, `unfaithful`)?

### C. Color, marks, and imagery
9. **Palette & dual encoding:** Does every recurring entity keep its exact color + secondary cue
   (shape/dash/hatch) across all figures? Are distinct curves clearly distinguishable?
10. **Contrast & bands:** Are shaded reference bands clearly visible (never faint gray)? Do text
    labels over images or dark heatmap cells sit on a high-contrast backing box or switch ink?
11. **Icons & glyphs:** Are all category icons rendered in uniform dark gray (`#3a3a3a`) and
    instantly recognizable without ambiguity?
12. **Legend integrity:** Does every legend entry carry a visual mark matching the plotted mark,
    with no orphaned legend entries and no legend placed over data?
13. **Imagery honesty:** For clinical/experimental images, are aspect ratio preserved, grayscale
    untinted, and scale bar + orientation markers present? Any blur/redaction artifacts clipping
    real text?

### D. Data honesty and caption lock-step
14. **Axis & scale honesty:** One y-axis per panel; comparable panels share identical axes and
    colormap ranges; no data point hidden past axis limits; off-scale clips carry exact labels;
    missing/unscored cells never plotted as `0`.
15. **Grid & mark completeness:** Are all `R × C` grid cells accounted for? Is every marker/CI
    asymmetry (e.g., hollow dot = too few events; open circle = observed) explained in the key and
    caption?
16. **Reader's units & real-world anchors:** Are shares shown as percentages (`%`), odds as odds,
    bias signed, and published real-world parameter ranges labeled `"reported …"`?
17. **Empirical boundary & endpoint naming:** Does every panel declare `[measured data]`,
    `[simulation]`, `[model prediction]`, or `[conceptual schematic]`? Are planned parts dashed,
    non-scaled drawings marked `"not to scale"`, and exact physical/statistical endpoints named?
18. **Image ↔ caption ↔ referring-prose triangulation:** Inspect the rendered image side-by-side
    with **both** its full caption **and** every body-text sentence that references it (`"Figure 2A
    shows…"`, `"Fig. 3"`). Confirm that panel letters, effect directions, sample sizes, conditions,
    baselines (`k of n; baseline m of n`), verbatim criteria, and cited numbers agree across all
    three surfaces and `data-manifest.md`. When a figure summarizes or parallels a manuscript table,
    spot-check the corresponding table rows row-by-row for parity.

## 4. Audit verdict tiers

Assign one mutually exclusive verdict per figure (and overall):

- **`PASS`** — Zero open `FAIL` checks, zero blocking visual defects; ready for manuscript
  inclusion or collaborator sharing.
- **`REVISE`** — Minor or moderate layout/typography/contrast fixes needed; regenerate from script
  and re-check.
- **`DEFECT — HOLD`** — Wrong/stale number, image/caption/body-text contradiction, mislabelled
  endpoint, unverified data, hidden missing data, or missing provenance; **do not include or share**
  until regenerated and re-verified.
