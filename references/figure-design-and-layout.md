# Figure design, layout, and typography

A great scientific figure lets a busy reader grasp the central finding in five seconds and defend
every plotted detail under scrutiny. Every layout decision serves reader comprehension, never
decoration.

## 1. Main-text scope and evidence discipline

- **Paper figures show original computed results.** Full-size conceptual or explainer graphics
  (icon arrays, cartoon diagrams) belong in talks and videos. In an empirical or methods paper, a
  conceptual graphic may appear only as a compact inset panel inside a results figure.
  - *Exception — conceptual/framework papers:* the headline figure may carry concise explanatory
    text so it stands alone. Cut decorative sub-boxes before cutting explanation, then run a
    dedicated text-cutting pass with single line spacing.
- **Main text keeps only figures that carry the thesis.** Move calibration panels, routine
  verification plots, and dense cell-by-cell reference grids to the Supplement or appendix. If a
  figure merely lists statuses or checkmarks, replace it with a clean table.
- **Split evidence classes first when simplifying a busy figure.** Separate *held-out /
  confirmatory* results (main figure) from *calibration / tuning* (supplement, hollow markers),
  then strip extra encodings (one marker shape, exact numeric labels instead of special glyphs).
- **Draft from the figure when framing a new paper.** Locking the headline figure before drafting
  prose forces clarity on what the paper proves and which comparisons actually matter.

## 2. Headline figures and high-impact patterns

Plan a **headline figure** for every full paper. Avoid dull study-pipeline flowcharts ("data →
model → output"); instead, prove the paper's core contribution with real numbers:

1. **Defect + fix side by side ("before → after" contrast):** show current practice and the
   proposed remedy together on the same axes (e.g., a forest-style chart with a dot + ambiguity
   interval for today's rule, an arrow pointing to the proposed fix's diamond, and plain-language
   advice where no simple fix exists).
2. **Method generality proved with real data:** for a statistical or computational methods paper,
   anchor on the *abstract methodological property* (e.g., plug-and-play modularity across
   detectors/models) using a consistent visual chip/color per plug-in, and close with a row of real
   result cards read from the results files — proving generality rather than merely asserting it.
3. **Causal graph (DAG) as the spine:** open with the causal structure being analyzed, draw the
   main and most surprising results directly onto or beside the graph, and pair a contrast panel
   showing what happens under the usual study design versus the principled design.
4. **One real object, step by step:** for a subtle algorithmic or statistical step, walk one real,
   recognizable data object through **fan-out → local detail (including real dropped/failing cases)
   → collapse → pull back to the population headline**.
5. **Show scale visually, not as a bulleted list:** when the core point is "there are many
   confounders/mechanisms", draw the full structure (e.g., a large DAG or spatial grid) alongside a
   concrete context inset (pedigree, population map) so viewers feel the scale directly.
6. **Put old and new on the same axes:** whenever a figure shows where an existing approach breaks,
   show the proposed approach side by side or overlaid on identical axes.

## 3. Layout, orientation, and small multiples

- **Layout follows the data's direction.** Arrange text columns to match where marks fall: if the
  proposed fix plots on the left (lower error) and current practice on the right, place the
  recommendation column on the left and current practice on the right.
- **Scan-first orientation hierarchy:**
  - Put identical **bold row headers** on every row of every text column (both columns, not one).
  - Group rows belonging to the same test, instrument, or family under a larger **section header**.
  - Name the **key measured quantity in plain words above the plot** (not only beneath the x-axis).
  - State **exact-condition panel titles** (*"Day 30, unconverged"*), never vague phrases (*"More
    drift"*).
  - Give every panel or section **one bold conclusion line** (`→ …`) summarizing its takeaway.
  - Put the **measured key word in bold** in DAG/diagram node labels (*"**Treatment** intensity"*),
    using the shortest accurate term.
- **Small multiples & graphical headers:**
  - Share axes, domain, crop, aspect ratio, and one unified legend across all panels.
  - **Diff-highlighting:** draw shared baseline structure in neutral gray and highlight *only* what
    differs between columns/panels in color.
  - Replace wordy column headers with compact graphical mini-diagrams when comparing structured
    scenarios.
  - **Account for every grid cell:** readers multiply `R rows × C columns`. Every empty or unrun
    cell must be explained explicitly in the legend (never silently blank).
- **Wasted space & portrait expansion:** eliminate empty horizontal regions; if a dense results
  grid needs per-cell mini-graphs, give it its own portrait figure (or web appendix / interactive
  companion) rather than cramping it into one panel.

## 4. Typography and print-size font floors

**Draw every figure at its final journal print width** — never draw wide and rely on LaTeX or Word
to shrink the canvas.

| Target print width | Typical venue slot |
| --- | --- |
| **3.3–3.5 in** (~85–90 mm) | Single-column figure |
| **5.0–6.5 in** (~125–165 mm) | 1.5-column / standalone single-panel figure |
| **6.8–7.0 in** (~175–180 mm) | Full two-column page width (hard upper bound for standard print) |

**Effective print font floors** (`effective_pt = drawn_pt × inclusion_width / saved_width`):

| Text role | Recommended target | Minimum floor (check) |
| --- | --- | --- |
| Figure & panel titles | 10–11 pt | **≥ 8.5 pt** (target ≥ 10 pt) |
| Axis titles & tick labels | 9–10 pt | **≥ 8.0 pt** (target ≥ 9 pt) |
| Legend & in-plot direct labels | 8.5–9 pt | **≥ 7.0 pt** (warn `< 6.5 pt`) |
| Tertiary inset notes / provenance tags | 6.5–7.5 pt | **≥ 5.5 pt** (hard floor) |

- **Fix crowding by layout, never by shrinking fonts.** Stack panels vertically, move secondary
  panels to the Supplement, use full page width, tighten text to single spacing, or move a dense
  multi-column legend outside the plot area.
- **Font consistency & weights:** use one clean font family across figures, tables, web pages, and
  videos (sans-serif such as Helvetica/Arial/Source Sans for plots, or serif + Computer Modern math
  matching LaTeX when required). Never request a font weight the family lacks. Embed all fonts in
  vector outputs (`pdf.fonttype = 42` / embedded SVG/HTML fonts).
- **Math & glyph hygiene:** wrap long titles cleanly; inspect spacing around large math operators
  (`∑`, `∏`, `∫`) at full size; watch for missing-glyph fallback warnings (e.g., use mathtext
  `\checkmark` instead of a bare Unicode symbol when a font lacks it).
- **Phone / web adaptation:** never shrink a desktop multi-panel sheet onto a phone screen — design
  mobile sheets with ≥ 12–13 CSS px effective text.

## 5. Labels, legends, icons, and line weights

- **Direct labels first:** label curves and points directly, in the **exact vertical order** of
  their endpoints, using short leader lines (≤ 1 bend, ending inside the panel, clear of data marks)
  when curves converge. If direct labeling is infeasible, supply a **visual legend** (showing the
  exact marker/line/color, never a text-only key) placed outside the data region — never across data
  or imagery. Show a legend whenever ≥ 2 series appear.
- **No cryptic codes or condescending labels:** never print bare `"(4)"` cross-references to a
  numbered list in the text, internal project/run IDs, paper-named comparator labels (`"Smith-style"`
  → use neutral method name and cite in text), or evaluative labels (`"naive"`, `"toy"`,
  `"unfaithful"`, generic `"comparator"`).
- **Quiet, unambiguous icons:** when category icons aid scanning, render all icons in one uniform
  dark gray (`#3a3a3a`) so they never compete with data colors, and verify every icon is instantly
  recognizable (e.g., clear double helix for genetics, microscope/ruler for measurement — never an
  ambiguous gauge).
- **Crisp chrome, cards, and arrowheads:**
  - Open top and right spines; light axes (~0.75–1 pt) and sparse subtle gridlines (~15–20% ink)
    drawn *below* data; no legend frame; no 3D effects or drop shadows.
  - Schematics use clean white rounded cards with light borders (not muddy gray fills), left-aligned
    bold titles, numbered panel headers with a thin underline rule, a small tinted inset for a subtle
    sub-concept, and key formulas boxed cleanly.
  - **Visible arrowheads:** scale DAG and flow arrowheads generously relative to font size so
    direction is unmistakable at print width.
  - **Line-weight hierarchy:** primary series noticeably heavier (~2.0–2.25 pt) than comparison
    series (~1.5–1.75 pt, dashed) and leader lines (~1.0–1.25 pt).
