# Figure specifications: Palmer Archipelago Penguin Body Mass (Worked Example)

## Project Defaults

- Target venue: General ecology & biostatistics journal (two-column print)
- Target print width: 7.0 in
- Single column width: 3.5 in
- Font family: Helvetica
- Minimum font floors: in-plot 8.0 pt; legend 8.5 pt; axis 9.0 pt; title 10.0 pt
- Output formats: SVG (automated inspection), PDF (vector submission), PNG 300 dpi (visual audit)

## Shared Palette Map

| Entity | Hex | Secondary cue | Figures |
| --- | --- | --- | --- |
| Adelie | #0072B2 | solid bar, filled circle | F01 |
| Chinstrap | #D55E00 | hatched bar, filled square | F01 |
| Gentoo | #009E73 | dotted outline, filled triangle | F01 |

## Shared Axis Ranges

| Quantity | Units | Range | Scale | Figures |
| --- | --- | --- | --- | --- |
| Mean body mass | g | 0 to 6000 g | linear | F01 |
| Sample share | % | 0% to 100% | linear | F01 |

## Figures

### F01 · Body Mass and Sample Share Across Three Penguin Species

- File: fig1-species-mass.svg
- Placement: Main
- Role: Headline figure (species mass comparison + sample composition side by side)
- Provenance: [measured data]
- Sources: D01
- Numbers: N01, N02, N03, N04, N05, N06, N07, N08
- Saved width: 7.0 in
- Inclusion width: 7.0 in
- Font sizes: title 10.5 pt; axis 9.5 pt; legend 8.6 pt; in-plot 8.5 pt
- Entities: Adelie, Chinstrap, Gentoo
- Axes: Mean body mass: 0 to 6000 g; Sample share: 0% to 100%
- Encodings: Panel A: y = species, x = mean body mass (g) with ±1 SD error bars and dual markers (circle/square/triangle); Panel B: y = species, x = sample share (%) with direct counts
- Real-world anchors: None
- Panel conclusions:
  - Panel A: **→ Gentoo adults average 5076 g, exceeding Adelie (3701 g) by 1375 g (95% CI 1260 to 1490 g).**
  - Panel B: **→ Adelie accounts for 44.2% of the 342 measured birds, Gentoo 36.0%, and Chinstrap 19.9%.**
- Caption: **Figure 1. Gentoo penguins outweigh Adelie and Chinstrap penguins by more than 1.3 kg across 342 adult birds measured in the Palmer Archipelago.** Panel A shows mean body mass (±1 SD) by species using color plus distinct marker shapes (circle = Adelie, 3701 g; square = Chinstrap, 3733 g; triangle = Gentoo, 5076 g); Gentoo exceeds Adelie by 1375 g (95% CI 1260 to 1490 g). Panel B shows each species' share of the 342 complete-mass records (Adelie 44.2%, n = 151; Gentoo 36.0%, n = 123; Chinstrap 19.9%, n = 68). [measured data]
