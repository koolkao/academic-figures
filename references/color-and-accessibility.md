# Color, contrast, and accessibility

Color in scientific figures encodes meaning, never decoration. Every color choice must survive
color-vision deficiency (CVD), grayscale printing, and multi-figure reading without ambiguity.

## 1. One shared palette map across the whole project

- Define a single **`palette.json`** (and matching table in `figure-specs.md`) mapping each
  recurring **entity, method family, or condition** to one fixed hex color and one fixed secondary
  cue (marker shape, line dash, or hatch pattern).
- **Never cycle or reassign colors between figures.** If Method A is blue (`#0072B2`, solid line,
  circle) in Figure 1, it stays blue (`#0072B2`, solid line, circle) in Figures 2–6, the
  Supplement, interactive pages, and explainer videos.
- **Single series = neutral ink, not color.** When a panel plots only one series without group
  comparison, draw it in dark neutral ink (`#191919` / `#222222`), reserving chromatic accents for
  meaningful distinctions or highlights.
- **Cap categorical hues at ≤ 6–7.** Beyond 6 categories, group into families, use small multiples,
  or pair neutral context gray (`#666666` / `#7F8C8D`) with 1–3 highlighted focus series.

## 2. Validated CVD-safe palettes and contrast floors

Standard Okabe–Ito is a strong baseline, **but note:** light Okabe–Ito yellow (`#F0E442`) and sky
blue (`#56B4E9`) fall below 3:1 contrast against white for thin lines and text. Prefer darker,
high-contrast variants on white backgrounds:

| Role / Slot | Print-safe hex (on white) | Contrast vs. white | Suggested secondary cue |
| --- | --- | --- | --- |
| Series 1 (Blue) | `#0072B2` | 5.2:1 | Solid line, filled circle (`o`) |
| Series 2 (Vermilion) | `#D55E00` | 3.9:1 | Dashed line (`--`), filled square (`s`) |
| Series 3 (Teal / Bluish green) | `#009E73` *(Okabe–Ito; >3:1 on white, strong luminance & CVD separation from `#0072B2`)* | 3.4:1 | Dotted/dash-dot (`-.`), triangle (`^`) |
| Series 4 (Magenta / Purple) | `#A3195B` *(avoids blue confusion under CVD)* | 7.4:1 | Short dash, diamond (`D`) |
| Series 5 (Dark Amber / Ochre) | `#B56E00` *(darkened `#E69F00`; pair with `#0072B2`/`#009E73`/`#A3195B`, avoid next to `#D55E00` under protan/deutan)* | 4.0:1 | Long dash, inverted triangle (`v`) |
| Series 6 (Slate / Indigo) | `#3B4CC0` | 7.2:1 | Dense dot, plus/cross (`P`) |
| Neutral ink (primary text/single series) | `#191919` | 17.6:1 | Solid |
| Neutral secondary (muted comparator / chrome) | `#666666` | 5.7:1 | Light dashed or thin solid |
| Quiet icons (all category icons) | `#3A3A3A` | 11.4:1 | Distinct silhouette |

**Mandatory CVD & grayscale checks:**
- Test every categorical palette under **protanopia, deuteranopia, tritanopia, and grayscale
  luminance**. Watch especially for blue vs. purple confusions under red-green CVD (use a
  magenta-shifted `#A3195B` rather than a cool violet next to `#0072B2`).
- **Dual encoding is mandatory:** color is never the sole channel. Always pair color with marker
  shape, line dash pattern, hatching, or direct text labels so the figure remains fully readable in
  black-and-white print.

## 3. Continuous, diverging, and heatmap colormaps

- **One colormap per physical or statistical quantity across all figures** (e.g., `viridis` for
  field/intensity, reversed `magma` or `Blues_r` where `"darker = stronger/tighter"` for dose or
  upper bounds, and a balanced diverging map such as `vik` or `RdBu_r` centered on a clearly
  labeled neutral zero or physical reference for signed quantities).
- **Never use rainbow or `jet`** — non-monotonic luminance creates false perceptual boundaries.
- **Thresholds as contours, not red/green ramps:** mark critical cutoffs with explicit labeled
  contour lines or reference bands rather than jarring traffic-light gradients.
- **Uninformative and missing cells:**
  - Draw uninformative cells (e.g., trivial upper bounds `≥ 0.5`) in a uniform neutral gray off the
    colormap scale, explained in the legend.
  - Draw missing/unrun cells with a distinct neutral crosshatch labeled `"No data"` / `"Not run"`.
- **Printed cell values:** when printing numbers inside heatmap cells, switch text color
  automatically between dark ink and white based on cell luminance (≥ 4.5:1 text contrast).
- **Exaggerated color scales:** if a visual exaggerates a colormap range to show subtle structure,
  state that explicitly on the figure and in the caption.

## 4. Reference bands, annotations, and labels over imagery

- **No faint reference bands:** shaded benchmark or clinical reference bands must remain clearly
  visible on white paper. Use a distinct, unused hue at sufficient opacity rather than barely
  visible pale gray.
- **Labels over images or dark plots:** never place raw white or black text over variable-intensity
  imagery (ultrasound, fluoroscopy, microscopy, dense heatmaps) where part of the background matches
  the text. Place a clean high-contrast **backing box** (semi-opaque dark box behind white text, or
  white box behind dark text) behind every overlaid label.
