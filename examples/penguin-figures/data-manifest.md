# Data manifest: Palmer Archipelago Penguin Body Mass (Worked Example)

## Data Sources

| ID | Path or citation | Commit / version | Notes |
| --- | --- | --- | --- |
| D01 | Horst, Hill & Gorman (2020) palmerpenguins (CC0-1.0) summary table | 2020-v0.1.0 | Complete body-mass records (n = 342; 2 incomplete records omitted) |

## Verified Numbers

| ID | Quantity | Value | Units | Source | Location | Status |
| --- | --- | --- | --- | --- | --- | --- |
| N01 | Total measured penguins | 342 | count | D01 | summary row: total | verified |
| N02 | Adelie mean body mass | 3701 | g | D01 | species=Adelie, col=mean_mass_g | verified |
| N03 | Chinstrap mean body mass | 3733 | g | D01 | species=Chinstrap, col=mean_mass_g | verified |
| N04 | Gentoo mean body mass | 5076 | g | D01 | species=Gentoo, col=mean_mass_g | verified |
| N05 | Gentoo minus Adelie difference | 1375 | g | D01 | contrast: Gentoo-Adelie | verified |
| N06 | Adelie sample share | 44.2% | % | D01 | species=Adelie, col=share_pct (151/342) | verified |
| N07 | Gentoo sample share | 36.0% | % | D01 | species=Gentoo, col=share_pct (123/342) | verified |
| N08 | Chinstrap sample share | 19.9% | % | D01 | species=Chinstrap, col=share_pct (68/342) | verified |

## Revision Log (Lock-Step Sync)

- `2026-12-13` — Initial worked example manifest locked to CC0 summary table.
