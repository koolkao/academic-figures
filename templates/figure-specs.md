# Figure specifications: <Manuscript or Project Title>

## Project Defaults

- Target venue: <Journal or Conference name>
- Target print width: 7.0 in
- Single column width: 3.5 in
- Font family: Source Sans 3
- Minimum font floors: in-plot 8.0 pt; legend 8.5 pt; axis 9.0 pt; title 10.0 pt
- Output formats: PDF (vector submission), SVG (automated inspection), PNG 300 dpi (visual audit)

## Shared Palette Map

Every recurring entity keeps the same hex color and secondary cue across all figures.

| Entity | Hex | Secondary cue | Figures |
| --- | --- | --- | --- |
| <Entity A> | #0072B2 | solid line, filled circle | F01, F02 |
| <Entity B> | #D55E00 | dashed line, filled square | F01, F02 |
| <Entity C> | #009E73 | dotted line, filled triangle | F01, F02 |

## Shared Axis Ranges

Named quantities reuse identical units, ranges, and scales across comparable figures.

| Quantity | Units | Range | Scale | Figures |
| --- | --- | --- | --- | --- |
| <Quantity name> | % | 0% to 100% | linear | F01, F02 |

## Figures

### F01 · <Short Descriptive Title>

- File: <fig1-slug.svg, fig1-slug.pdf, fig1-slug.png>
- Placement: Main
- Role: Headline figure (problem + fix side by side / method generality proved with real data)
- Provenance: [measured data]
- Sources: D01
- Numbers: N01, N02, N03
- Saved width: 7.0 in
- Inclusion width: 7.0 in
- Font sizes: title 10.5 pt; axis 9.5 pt; legend 8.6 pt; in-plot 8.5 pt
- Entities: <Entity A>, <Entity B>, <Entity C>
- Axes: <Quantity name>: 0% to 100%
- Encodings: x = <variable (units)>; y = <variable (units)>; color + shape = <entity>; error bars = 95% CI
- Real-world anchors: <published reference range labeled "reported ..." or None>
- Panel conclusions:
  - Panel A: **→ <One bold empirical conclusion naming exact condition and quantity.>**
  - Panel B: **→ <One bold empirical conclusion naming exact condition and quantity.>**
- Caption: **Figure 1. <Finding-first sentence stating the main result and condition.>** <Define every panel, symbol, line style, marker, CI asymmetry, baseline count, and reference condition.> [measured data]
