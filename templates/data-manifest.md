# Data manifest: <Manuscript or Project Title>

## Data Sources

Record every saved analysis file, table, or script output feeding the figures. Never hand-type
numbers into figure scripts or captions.

| ID | Path or citation | Commit / version | Notes |
| --- | --- | --- | --- |
| D01 | <results/summary-table.csv> | <git commit sha or date> | <verified run record; about-field checked> |

## Verified Numbers

Every number printed on a figure or in its caption must trace here. Status: `verified`,
`unverified`, or `gap` (`gap` values are never plotted as data).

| ID | Quantity | Value | Units | Source | Location | Status |
| --- | --- | --- | --- | --- | --- | --- |
| N01 | <Plain quantity name> | <exact value> | <units, e.g. %, g, odds> | D01 | <row / col> | verified |

## Revision Log (Lock-Step Sync)

- `<YYYY-MM-DD>` — Initial manifest locked to `<commit>`. Changed on-screen numbers: None.
