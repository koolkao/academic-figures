# academic-figures

A tool-neutral agent skill for designing, specifying, provenance-locking, checking, and visually
auditing publication-grade academic and scientific figures.

Part of the companion academic skill suite alongside
[`academic-manuscript-writer`](https://github.com/koolkao/academic-manuscript-writer),
[`academic-humanizer`](https://github.com/koolkao/academic-humanizer), and
[`academic-video-scriptwriter`](https://github.com/koolkao/academic-video-scriptwriter).

## What it does

- **Tool-neutral figure specifications (`figure-specs.md`) & data manifests (`data-manifest.md`):**
  locks headline-figure design (defect + fix side by side, method generality proved with real
  data, causal DAG spines), shared entity-to-color maps (`palette.json`), shared axis ranges,
  print-size font floors, bold panel conclusions, empirical provenance tags (`[measured data]`,
  `[simulation]`, `[model prediction]`, `[conceptual schematic]`), and finding-first captions.
- **Zero-dependency automated checker (`scripts/check_figures.py`):** audits specs, manifests, and
  rendered `.svg`, `.png`, and `.pdf` figures for print-size font floors, SVG clipping and text
  overlap, CVD (protanopia/deuteranopia/tritanopia) and grayscale contrast, palette and axis
  consistency, PNG DPI (`≥ 300 dpi`), PDF Type 3 fonts, number parity against `numbers.json`,
  internal file paths on figures, banned/stale terms (`glossary.txt`), cryptic `(4)` codes, and
  US spelling.
- **Multimodal visual audit protocol (`references/visual-audit-protocol.md`):** pairs automated
  checks with a 5-second focal hierarchy test, **image ↔ caption ↔ referring-prose triangulation**,
  and an 18-point print-size visual proofread for semantic and perceptual defects code cannot see
  (curve-to-label order, icon recognizability, arrowhead clarity, math operator spacing, panel-letter
  or prose contradictions).
- **Rendering-stack handoff (`references/rendering-stacks.md`):** concrete implementation patterns
  for **Python (`matplotlib`) + vector SVG/diagramming** (primary) and **R (`ggplot2`, secondary)**.

## The checker (`scripts/check_figures.py`)

Requires **Python 3.9+** (standard library only; zero external dependencies).

```bash
python3 scripts/check_figures.py examples/penguin-figures
```

Common flags:

```bash
python3 scripts/check_figures.py <dir-or-file> \
  [--numbers numbers.json] [--palette palette.json] [--glossary glossary.txt] \
  [--print-width-in 7.0] [--strict-numbers] [--accept RULE_ID] [--list-rules]
```

### Rule summary (run `--list-rules` for the full catalog)

| Group | Rule IDs | Severity | What it checks |
| --- | --- | --- | --- |
| I/O | `IO-01`, `IO-02` | `FAIL` | Missing/unparseable target or manifest, invalid/non-suppressible `--accept` |
| Provenance | `PRV-01`–`PRV-03` / `PRV-04`, `PRV-05` | `FAIL` / `WARN` | Missing provenance tag, missing/unknown source or number ID, `gap` number plotted; `unverified` entry, missing file |
| Data & units | `DAT-01`, `DAT-02` | `WARN` (`FAIL` strict) / `WARN` | Rendered number parity vs. `numbers.json`; bare decimal on share/percentage quantity |
| Typography | `FONT-01` | `FAIL` / `WARN` | Effective print font size (`drawn_pt × inclusion / saved`) below floor (`< 5.5 pt` FAIL, `< 6.5 pt` / `< 8.0 pt` WARN) |
| Layout (SVG) | `LAY-01` / `LAY-02`, `LAY-03` | `FAIL` / `WARN` | Text clipped outside `viewBox`; overlapping text boxes; line/leader outside `viewBox` |
| Color & CVD | `COL-03` / `COL-01`, `COL-02` | `FAIL` / `WARN` | Entity-color conflict or undeclared entity; CVD (protan/deutan/tritan) & grayscale closeness; WCAG contrast |
| Axes & format | `AXS-01`, `FMT-01`–`FMT-03` | `WARN` | Conflicting axis ranges across figures; width `> 7.0 in`; PNG `< 300 dpi`; PDF Type 3 fonts |
| Text hygiene | `TXT-01`, `TXT-02` / `TXT-03`, `TXT-04` | `FAIL` / `WARN` | Internal file paths or `"Source: ..."` printed on figure; banned/stale glossary terms; cryptic `(N)` codes; non-US spelling |

## Layout

```text
SKILL.md                  entry point for the agent
references/               design/layout, visual honesty/data, color/CVD, visual audit, output format, rendering stacks
templates/                figure-specs.md, data-manifest.md, figure-audit.md
scripts/                  check_figures.py (stdlib only; Python 3.9+; specs, SVG, PNG, PDF)
examples/penguin-figures/ complete CC0-1.0 worked example (specs, manifest, palette, numbers, SVG, audit)
tests/                    unit, regression, rule-sync, and golden example tests
docs/                     design notes
```

## Running tests

```bash
python3 -m unittest discover -s tests -v
python3 scripts/check_figures.py examples/penguin-figures
```

## License

MIT License; see [`LICENSE`](LICENSE).
