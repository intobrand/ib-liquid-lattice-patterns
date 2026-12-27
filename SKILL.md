---
name: ib-liquid-lattice-patterns
description: Pure-vector generative brand pattern system (Liquid Lattice Patterns). Produces 480x480 single-ink, transparent-background SVG modular patterns built on a 4x4 circular lattice with exact C1-tangent orthogonal capsules, concave L-fillets, and 45-degree liquid bridges. Works seamlessly both as sculptural graphic totems and as single-click photo clipping masks.
metadata:
  version: "1.0.0"
  category: pattern
  medium: pure-vector-svg
  canvas: "480x480"
  safe_margin: 40
  grid: "4x4"
---

# Liquid Lattice Patterns (`ib-liquid-lattice-patterns`)

A precision-engineered, pure-vector modular pattern system built on a disciplined `4×4` circular lattice. Every pattern combines solid circular nodes, orthogonal capsules, concave L-corner fillets, and 45-degree liquid bridges separated by a mathematically constant uniform gap.

All patterns are delivered as single-ink, transparent-background pure SVG `<path>` geometry—ready for instant foreground/background theme switching in code or design tools, and cleanly structured to double as photo clipping masks.

## 1. Visual Grammar & Geometry Contract

Every asset in this system adheres to these exact invariants:

| Parameter | Value | Rule |
| :--- | :--- | :--- |
| **Canvas (`viewBox`)** | `0 0 480 480` | Fixed square frame for orderly grid presentation |
| **Safe Margin** | `40px` all sides | Active lattice occupies `[40, 440] × [40, 440]` (`400×400`) |
| **Default Lattice** | `4 × 4` | Cell pitch `P = 100px` |
| **Node Radius (`R`)** | `47.6px` (`0.476 × P`) | Tight, sculptural proportion |
| **Uniform Gap (`g`)** | `4.8px` (`P - 2R`) | Strictly constant across all straight edges and curved bridges |
| **Concave Fillet Radius** | `52.4px` (`P - R`) | Guarantees exact `C1` tangency on every L-corner and 45° liquid bridge |
| **Background** | Transparent | Never embed a background `<rect>` inside the SVG |
| **Color Model** | Single Foreground Ink | Default `#0B4F3A` (or `currentColor`); zero gradients, zero `<filter>`, zero `<image>` |
| **Path Purity** | Cubic Beziers (`C`) + Lines (`L`) | Zero `<clipPath>`, zero overlapping shapes, zero interior seams |

## 2. Topology & Composition Laws

1. **Balanced Full-Frame Mass**: Populate all 16 cells of the `4×4` grid (either as fused cavities or companion circular nodes) so every pattern holds a crisp, disciplined square silhouette.
2. **Primary Sculptural Cavity (Focal Anchor)**: Each pattern features 1–2 hero fused cavities spanning 3–6 connected cells (combining orthogonal pills and 45° diagonal liquid bridges) that create unmistakable directional flow.
3. **Non-Crossing Diagonals**: Within any `2×2` cell quad, never cross two diagonals and never mix a diagonal bridge with an orthogonal edge inside the same cluster quad. This preserves symmetrical concave waists and the uniform `4.8px` gap.
4. **Companion Circular Rhythm**: Remaining cells act as crisp standalone circles or 2-cell pills that counterbalance the hero cavity without overcrowding.
5. **Dual-Mode Readiness (Totem + Photo Mask)**: Because every cluster is a closed, zero-overlap outer contour, the combined `<path>` elements can be used directly as a solid brand totem OR converted into a compound clipping mask for photography in Figma, Illustrator, or CSS/SVG `clip-path`.

## 3. Generating New Patterns (`scripts/generate_pattern.py`)

This skill includes a zero-dependency Python 3 generator (`scripts/generate_pattern.py`, standard library only).

### Generate from a deterministic seed
```bash
python3 scripts/generate_pattern.py --seed 42 --ink "#0B4F3A" --out pattern-42.svg
```

### Generate with `currentColor` for web / CSS theming
```bash
python3 scripts/generate_pattern.py --seed 108 --ink "currentColor" --out pattern-108.svg
```

### Generate as a single compound `<path>` for 1-click Photo Masking
```bash
python3 scripts/generate_pattern.py --seed 42 --compound --ink "#0B4F3A" --out mask-42.svg
```

### Generate from an explicit topology JSON
```bash
python3 scripts/generate_pattern.py --spec topology.json --ink "#111312" --out custom.svg
```

## 4. Recommended Color Pairings (Examples)

Because every SVG uses a single foreground ink on a transparent canvas, swap `fill` freely to match any brand palette:
- **Pine on Warm Paper**: Ink `#0B4F3A` / Surface `#F4F3EE`
- **Pine on Acid Lime**: Ink `#0B4F3A` / Surface `#D7FA7F`
- **Cream on Obsidian**: Ink `#F3F1E8` / Surface `#111312`
- **Cobalt on Sand**: Ink `#1B42D8` / Surface `#F2ECE1`
- **Espresso on Clay**: Ink `#2A1B14` / Surface `#E8C9A9`

## 5. Quality Self-Check Before Delivery
- `viewBox` is strictly `0 0 480 480` with zero background rectangle.
- All path coordinates stay within `[42.4, 437.6]` (strictly inside the `40px` safe margin).
- Every `<path>` is closed (`Z`), uses only `M`, `L`, `C`, `Z` commands, and contains zero `<filter>`, `<image>`, or `<clipPath>` elements.
- Silhouette is visually distinct from existing patterns in the set (unique hero cavity trajectory and balance).
