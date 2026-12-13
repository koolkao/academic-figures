# Rendering stack conventions (implementation handoff)

`academic-figures` keeps specifications and audits tool-neutral. When handing approved specs to a
plotting script, follow the stack conventions below — **Python (`matplotlib`) + vector
SVG/diagramming** as the primary path, and **R (`ggplot2`)** as the secondary path.

---

## 1. Primary stack: Python (`matplotlib`) + vector SVG / diagramming

### A. Print-size canvas & font embedding (`rcParams`)
Draw at the **exact final journal print width** so LaTeX/Word never scales the figure down:

```python
import matplotlib as mpl

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Source Sans 3", "Helvetica", "Arial", "DejaVu Sans"],
    "mathtext.fontset": "dejavusans",  # or "cm" when matching LaTeX serif text
    "font.size": 8.5,                  # base in-plot / annotation floor
    "axes.titlesize": 10.5,
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8.5,
    "axes.linewidth": 0.85,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.axisbelow": True,            # grid drawn below data
    "grid.color": "#D0D0D0",
    "grid.linewidth": 0.6,
    "legend.frameon": False,
    "pdf.fonttype": 42,                # embed TrueType (editable, never Type 3)
    "ps.fonttype": 42,
    "svg.fonttype": "none",            # preserve crisp SVG text for check_figures.py
    "savefig.dpi": 300,
})
```

### B. Export both vector submission and PNG review proofs
- Save **PDF** (for LaTeX submission) and **SVG** (for automated text/bbox/color verification via
  `scripts/check_figures.py`) plus **300-dpi PNG** (for Word/`.docx` and multimodal visual audit).
- Avoid blind `bbox_inches="tight"` when exact journal width matters — `tight` silently changes the
  canvas width, which changes effective print font size when LaTeX scales to `\textwidth`. Instead,
  size `figsize=(7.0, height)` cleanly with `constrained_layout=True` or tuned `subplots_adjust`,
  and assert the saved bounding box stays inside the canvas.
- **Recompute height from row count** on forest/row charts (`height = top_margin + n_rows * row_h + bottom_margin`) so adding rows never clips the bottom labels.

### C. Shared palette & data-driven scripts
- Load `palette.json` and `numbers.json` / results CSVs directly in every figure script — never
  hard-code hex strings or printed statistics inside plotting code.
- Assert data integrity before plotting:
  - `assert data_min >= ax_min and data_max <= ax_max` (or explicitly clip with exact edge label).
  - `assert not np.any(unscored_mask & (values == 0))` (missing data stays `NaN`, never `0`).
  - Recompute critical derived values to tolerance before annotating.
- **Math & glyph pitfalls in `matplotlib`:**
  - Use mathtext `\checkmark` rather than bare Unicode `✓` if the font logs `"Glyph missing"`
    warnings.
  - Inspect rendered spacing around large operators (`\sum`, `\prod`, `\int`) at full size and pad
    with `\,` where needed.
  - Keep `font.weight` to weights actually installed in the chosen font family.

### D. Self-assertions inside the plotting script (catch overlaps before saving)
After `fig.canvas.draw()`, run two lightweight checks before `savefig`:
1. **Canvas-clipping check:** verify every visible `Text` artist's `get_window_extent(renderer)`
   lies inside `fig.bbox`.
2. **Label-overlap check:** compare `get_window_extent(renderer)` pairs for direct annotations and
   titles within the same axes; fail or log any intersection.

### E. Vector schematics, DAGs, and multi-panel composites (SVG / diagramming)
- For headline schematics, causal DAGs, architecture diagrams, and multi-panel composites, clean
  programmatic **SVG** (or `matplotlib.patches.FancyBboxPatch` + `FancyArrowPatch` exported to
  SVG/PDF) gives pixel-exact card grids, numbered headers with thin underline rules, white rounded
  cards with light borders, uniform `#3A3A3A` category icons, generous DAG arrowheads, dashed
  planned components, and embedded data-driven sub-panels.
- For **small-multiples diff highlighting**, draw shared baseline DAG edges in `#B0B0B0` and only
  the condition-specific added/changed edges in the series accent color.
- Keep `viewBox` width matching print inches (`1 in = 72 pt` or `96 px`) so `check_figures.py`
  computes exact effective print font sizes directly from SVG attributes.

---

## 2. Secondary stack: R (`ggplot2`)

- **Exact print sizing & font embedding:**
  - Export vector PDF via `ggsave("fig1.pdf", plot = p, width = 7.0, height = 4.5, units = "in", device = cairo_pdf)`,
    SVG via `svglite::svglite(...)`, and review PNG via `ggsave("fig1.png", ..., dpi = 300)`.
  - Never rely on default `pdf()` when using Unicode math symbols (`≥`, `≤`, `−`, `×`); use
    `cairo_pdf` or `ragg::agg_png`.
- **Shared palette & typography theme:**
  - Store `entity_colors` and `entity_shapes` in one shared R script (`R/palette.R`) loaded by
    every figure script, applied with `scale_color_manual(values = entity_colors, drop = FALSE)`
    and `scale_shape_manual(values = entity_shapes, drop = FALSE)` so colors never cycle when a
    panel omits one group.
  - Set `theme_minimal(base_size = 9.5, base_family = "Source Sans 3")` with
    `plot.title = element_text(size = 10.5, face = "bold")`,
    `axis.text = element_text(size = 8.5)`, `legend.text = element_text(size = 8.5)`, and
    `panel.grid.minor = element_blank()`.
- **Multi-panel alignment & direct labeling:**
  - Compose multi-panel figures with `patchwork` (`(p1 | p2) / p3 + plot_layout(guides = "collect")`)
    so panel axes align cleanly and one shared legend sits outside the data region.
  - Use `ggrepel::geom_text_repel()` (or fixed endpoint labels verified in vertical order) for
    non-overlapping direct curve/point labels, with `clip = "off"` only when gutters are explicitly
    reserved and verified against the canvas edge.
- **Formatting shares & missing data:**
  - Format share axes with `scales::label_percent(accuracy = 0.1)` (never bare decimals).
  - Keep missing/unrun cells `NA` with `scale_fill_viridis_c(na.value = "#E6E6E6")` (or hatched
    overlay via `ggpattern`) and label `"No data"` explicitly in the legend.
