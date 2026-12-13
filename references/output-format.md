# Output format and checker contract

The three specification/audit documents use lightweight, human-readable Markdown conventions so
`scripts/check_figures.py` can verify them mechanically alongside optional JSON/text manifests and
rendered `.svg`, `.png`, and `.pdf` files. Copy from `templates/` and keep headings and field names
consistent.

## 1. File layout (project figure directory)

```text
<figures-dir>/
├── figure-specs.md       # Required for spec checks: target widths, shared maps, per-figure specs
├── data-manifest.md      # Required for provenance checks: source files (D01..) and numbers (N01..)
├── figure-audit.md       # Output of audit mode: automated summary + 18-point visual audit
├── palette.json          # Optional machine-checked entity -> hex + secondary cue map
├── numbers.json          # Optional machine-checked id -> exact formatted value(s) from analysis
├── glossary.txt          # Optional banned/stale terms (one per line, e.g. old method names)
└── fig1-*.{svg,pdf,png}  # Rendered figures checked directly by check_figures.py
```

`check_figures.py` accepts either a **directory** (discovering `figure-specs.md`,
`data-manifest.md`, `palette.json`, `numbers.json`, `glossary.txt`, and rendered `.svg`/`.png`/
`.pdf` files) or a **single file** (`.svg`, `.png`, `.pdf`, or `.md`).

## 2. `figure-specs.md`

- `## Project Defaults` holds `- Key: value` bullets:
  - `Target print width`: e.g., `7.0 in` (or `180 mm`) for full width; `3.5 in` for single column.
  - `Single column width`: e.g., `3.5 in`
  - `Font family`: e.g., `Source Sans 3` or `Helvetica`
  - `Minimum font floors`: e.g., `in-plot 8.0 pt; legend 8.5 pt; axis 9.0 pt; title 10.0 pt`
- `## Shared Palette Map` Markdown table:
  `| Entity | Hex | Secondary cue | Figures |`
  Every recurring entity keeps the exact same `Hex` and `Secondary cue` across all figures.
- `## Shared Axis Ranges` Markdown table:
  `| Quantity | Units | Range | Scale | Figures |`
  Ensures the same named quantity uses consistent axes across figures.
- `## Figures` contains one `### F01 · <Short Title>` block per figure with `- Key: value` lines:
  - `File`: relative filename(s), e.g., `fig1-species-mass.svg` (or `fig1.pdf, fig1.png`)
  - `Placement`: `Main` or `Supplement`
  - `Provenance`: `[measured data]`, `[simulation]`, `[model prediction]`, or
    `[conceptual schematic]` (comma-separated if multi-panel, e.g., `[measured data], [conceptual schematic]`)
  - `Sources`: `D01` (required unless purely `[conceptual schematic]`)
  - `Numbers`: `N01, N02, N03` (IDs from `data-manifest.md` / `numbers.json`)
  - `Saved width`: e.g., `7.0 in` (width at which the file was drawn)
  - `Inclusion width`: e.g., `7.0 in` (final print width in manuscript; defaults to `Saved width`)
  - `Font sizes`: e.g., `title 10.5 pt; axis 9.5 pt; legend 8.6 pt; in-plot 8.5 pt`
  - `Entities`: comma-separated entity names matching `## Shared Palette Map` (checked for
    consistency and palette membership)
  - `Axes`: semicolon-separated `Quantity: Range` pairs (checked against `## Shared Axis Ranges`)
  - `Panel conclusions`: one bold `→ ...` takeaway per panel
  - `Caption`: full finding-first caption ending with provenance tag(s)

## 3. `data-manifest.md`

- `## Data Sources` table: `| ID | Path or citation | Commit / version | Notes |` (`D01`, `D02`, …)
- `## Verified Numbers` table:
  `| ID | Quantity | Value | Units | Source | Location | Status |`
  (`N01`, `N02`, …; `Status` is `verified`, `unverified`, or `gap`; `Units` such as `%`, `g`, `mm`,
  `odds`, `p-value`, `count`).

## 4. Optional machine manifests

### `palette.json`
```json
{
  "entities": {
    "Adelie": {"hex": "#0072B2", "cue": "solid circle"},
    "Chinstrap": {"hex": "#D55E00", "cue": "dashed square"},
    "Gentoo": {"hex": "#009E73", "cue": "dotted triangle"}
  },
  "neutral_ink": "#191919",
  "icon_gray": "#3A3A3A",
  "background": "#FFFFFF"
}
```

### `numbers.json`
Either a flat `{ "N01": "5076", ... }` mapping or structured records:
```json
{
  "N01": {"quantity": "Gentoo mean body mass", "value": "5076", "units": "g", "source": "D01"},
  "N02": {"quantity": "Adelie share", "value": "44.2%", "units": "%", "source": "D01"}
}
```

### `glossary.txt`
Plain text, one banned or stale term per line (`#` starts a comment). Example:
```text
# Stale terms renamed in revision 2
naive
toy
comparator
```

## 5. `scripts/check_figures.py` rule tiers

- **`FAIL` (exit code 1):** broken provenance (main/data figure missing source, unknown `D`/`N` ID,
  `gap` number plotted, unmapped number when `--strict-numbers` is set), SVG text clipped outside
  `viewBox`, severe print font floor violation (`effective_pt < 5.5`), forbidden internal paths or
  `"Source: /..."` printed on rendered graphic, banned/stale glossary terms in rendered text or
  captions, palette hex conflict across figures, unreadable I/O.
- **`WARN` (exit code 0):** effective font below recommended role floor (`< 6.5 pt` in-plot or
  `< 8.0 pt` axis/title), approximate SVG text-box overlap, CVD/grayscale pairwise color similarity
  below threshold, low contrast against white (`< 3.0:1`), print width exceeding `7.0 in`
  (`180 mm`), PNG DPI `< 300`, PDF Type 3 bitmapped fonts, cryptic bare `"(4)"` codes, non-US
  spelling, bare decimals on percentage/share quantities, `unverified` manifest entries, axis range
  mismatch across figures.
- **`--accept RULE_ID`** suppresses a verified exception (e.g., `--accept FMT-01` for a full-page
  landscape supplement figure); I/O rules (`IO-*`) are never suppressible.
- **`--list-rules`** prints the complete authoritative rule catalog directly from code.
