#!/usr/bin/env python3
"""
Liquid Lattice Patterns — Zero-Dependency Pure-SVG Generator
Standard library only (Python 3.8+). Outputs exact C1-tangent cubic-Bezier SVGs.
"""

import argparse
import json
import math
import random
from collections import defaultdict

KAPPA = 4.0 * (math.sqrt(2.0) - 1.0) / 3.0  # 0.5522847498307936


def arc90_bezier(cx, cy, p0, p1):
    """Exact 90-degree circular arc cubic Bezier control points."""
    v0x, v0y = p0[0] - cx, p0[1] - cy
    v1x, v1y = p1[0] - cx, p1[1] - cy
    c1 = (p0[0] + KAPPA * v1x, p0[1] + KAPPA * v1y)
    c2 = (p1[0] + KAPPA * v0x, p1[1] + KAPPA * v0y)
    return c1, c2, p1


class LiquidLatticeGenerator:
    def __init__(self, n=4, canvas=480.0, margin=40.0, radius_ratio=0.476):
        self.n = n
        self.canvas = canvas
        self.margin = margin
        self.active = canvas - 2.0 * margin
        self.pitch = self.active / n
        self.r = self.pitch * radius_ratio
        self.r_cut = self.pitch - self.r
        self.gap = self.pitch - 2.0 * self.r

    def center(self, c, r):
        return (
            self.margin + (c + 0.5) * self.pitch,
            self.margin + (r + 0.5) * self.pitch,
        )

    def cardinal(self, c, r, d):
        cx, cy = self.center(c, r)
        if d == "N":
            return (cx, cy - self.r)
        if d == "E":
            return (cx + self.r, cy)
        if d == "S":
            return (cx, cy + self.r)
        if d == "W":
            return (cx - self.r, cy)
        raise ValueError(f"Unknown direction: {d}")

    def build_cluster_path(self, cells, edges):
        cell_set = {tuple(c) for c in cells}
        edge_set = {frozenset((tuple(a), tuple(b))) for a, b in edges}

        def has_edge(a, b):
            return frozenset((a, b)) in edge_set

        adj = defaultdict(list)

        def add_arc(u, v, center_cell):
            p0 = self.cardinal(*u)
            p1 = self.cardinal(*v)
            cx, cy = self.center(*center_cell)
            c1, c2, p_end = arc90_bezier(cx, cy, p0, p1)
            adj[u].append((v, ("C", c1, c2, p_end)))

        def add_line(u, v):
            adj[u].append((v, ("L", self.cardinal(*v))))

        for qc in range(-1, self.n):
            for qr in range(-1, self.n):
                tl = (qc, qr)
                tr = (qc + 1, qr)
                bl = (qc, qr + 1)
                br = (qc + 1, qr + 1)

                in_tl = tl in cell_set
                in_tr = tr in cell_set
                in_bl = bl in cell_set
                in_br = br in cell_set

                if not (in_tl or in_tr or in_bl or in_br):
                    continue

                e_top = has_edge(tl, tr)
                e_bot = has_edge(bl, br)
                e_left = has_edge(tl, bl)
                e_right = has_edge(tr, br)
                e_d1 = has_edge(tl, br)
                e_d2 = has_edge(tr, bl)

                if e_d1:
                    add_arc((tl[0], tl[1], "E"), (br[0], br[1], "N"), tr)
                    add_arc((br[0], br[1], "W"), (tl[0], tl[1], "S"), bl)
                    continue
                if e_d2:
                    add_arc((bl[0], bl[1], "N"), (tr[0], tr[1], "W"), tl)
                    add_arc((tr[0], tr[1], "S"), (bl[0], bl[1], "E"), br)
                    continue

                ortho_count = sum([e_top, e_bot, e_left, e_right])
                if ortho_count >= 3:
                    continue

                if in_tl and not e_top and not e_left:
                    add_arc((tl[0], tl[1], "E"), (tl[0], tl[1], "S"), tl)
                if in_tr and not e_top and not e_right:
                    add_arc((tr[0], tr[1], "S"), (tr[0], tr[1], "W"), tr)
                if in_br and not e_bot and not e_right:
                    add_arc((br[0], br[1], "W"), (br[0], br[1], "N"), br)
                if in_bl and not e_bot and not e_left:
                    add_arc((bl[0], bl[1], "N"), (bl[0], bl[1], "E"), bl)

                if e_top and e_left:
                    add_arc((tr[0], tr[1], "S"), (bl[0], bl[1], "E"), br)
                elif e_top and e_right:
                    add_arc((br[0], br[1], "W"), (tl[0], tl[1], "S"), bl)
                elif e_right and e_bot:
                    add_arc((bl[0], bl[1], "N"), (tr[0], tr[1], "W"), tl)
                elif e_bot and e_left:
                    add_arc((tl[0], tl[1], "E"), (br[0], br[1], "N"), tr)
                else:
                    if e_top:
                        add_line((tr[0], tr[1], "S"), (tl[0], tl[1], "S"))
                    if e_bot:
                        add_line((bl[0], bl[1], "N"), (br[0], br[1], "N"))
                    if e_left:
                        add_line((tl[0], tl[1], "E"), (bl[0], bl[1], "E"))
                    if e_right:
                        add_line((br[0], br[1], "W"), (tr[0], tr[1], "W"))

        used = set()
        paths = []
        for start in list(adj.keys()):
            for idx, _ in enumerate(adj[start]):
                if (start, idx) in used:
                    continue
                cmds = []
                ps = self.cardinal(*start)
                cmds.append(f"M {ps[0]:.2f} {ps[1]:.2f}")
                curr, curr_idx = start, idx
                steps = 0
                while True:
                    used.add((curr, curr_idx))
                    nxt, cdata = adj[curr][curr_idx]
                    if cdata[0] == "L":
                        p1 = cdata[1]
                        cmds.append(f"L {p1[0]:.2f} {p1[1]:.2f}")
                    else:
                        _, c1, c2, p1 = cdata
                        cmds.append(
                            f"C {c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p1[0]:.2f} {p1[1]:.2f}"
                        )
                    curr = nxt
                    steps += 1
                    if curr == start or steps > 500:
                        break
                    found = False
                    for j, _ in enumerate(adj[curr]):
                        if (curr, j) not in used:
                            curr_idx = j
                            found = True
                            break
                    if not found:
                        break
                cmds.append("Z")
                paths.append(" ".join(cmds))
        return " ".join(paths)

    def render_svg(self, clusters, ink="#0B4F3A", compound=False):
        d_list = []
        for cl in clusters:
            d = self.build_cluster_path(cl["cells"], cl.get("edges", []))
            if d.strip():
                d_list.append(d)

        if compound:
            joined = " ".join(d_list)
            body = f'  <path d="{joined}" fill="{ink}" fill-rule="evenodd"/>'
        else:
            body = "\n".join(
                f'  <path d="{d}" fill="{ink}" fill-rule="evenodd"/>' for d in d_list
            )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {int(self.canvas)} {int(self.canvas)}" '
            f'width="{int(self.canvas)}" height="{int(self.canvas)}">\n'
            f"{body}\n"
            f"</svg>\n"
        )


def generate_random_topology(seed, n=4):
    """
    Deterministic procedural topology generator enforcing non-crossing diagonals,
    clean 2x2 quad rules, and balanced sculptural cavities + companion circles.
    """
    rng = random.Random(seed)
    all_cells = [(c, r) for r in range(n) for c in range(n)]
    unassigned = set(all_cells)
    used_quads_diag = set()
    used_quads_ortho = set()
    clusters = []

    def quad_of_diag(a, b):
        return (min(a[0], b[0]), min(a[1], b[1]))

    def quads_of_ortho(a, b):
        if a[1] == b[1]:  # horizontal
            c = min(a[0], b[0])
            r = a[1]
            return [(c, r - 1), (c, r)]
        else:  # vertical
            c = a[0]
            r = min(a[1], b[1])
            return [(c - 1, r), (c, r)]

    def can_add_edge(a, b, cluster_edges):
        dc, dr = abs(a[0] - b[0]), abs(a[1] - b[1])
        if dc == 1 and dr == 1:
            q = quad_of_diag(a, b)
            if q in used_quads_diag or q in used_quads_ortho:
                return False
            return True
        if dc + dr == 1:
            for q in quads_of_ortho(a, b):
                if q in used_quads_diag:
                    return False
            # Prevent 3-edge U in a 2x2 quad
            test_edges = set(cluster_edges) | {frozenset((a, b))}
            for q in quads_of_ortho(a, b):
                qc, qr = q
                quad_ortho = [
                    frozenset(((qc, qr), (qc + 1, qr))),
                    frozenset(((qc, qr + 1), (qc + 1, qr + 1))),
                    frozenset(((qc, qr), (qc, qr + 1))),
                    frozenset(((qc + 1, qr), (qc + 1, qr + 1))),
                ]
                if sum(1 for e in quad_ortho if e in test_edges) >= 3:
                    return False
            return True
        return False

    # Build 1 hero cavity (4-5 cells) + 2 secondary cavities (2-3 cells)
    target_sizes = [rng.choice([4, 5]), rng.choice([2, 3]), 2]
    for target in target_sizes:
        if not unassigned:
            break
        start = rng.choice(sorted(unassigned))
        cl_cells = [start]
        cl_edges = []
        unassigned.remove(start)
        for _ in range(target - 1):
            candidates = []
            for cur in cl_cells:
                for dc in (-1, 0, 1):
                    for dr in (-1, 0, 1):
                        if dc == 0 and dr == 0:
                            continue
                        nxt = (cur[0] + dc, cur[1] + dr)
                        if nxt in unassigned and can_add_edge(cur, nxt, cl_edges):
                            weight = 2 if (abs(dc) == 1 and abs(dr) == 1) else 1
                            candidates.extend([(cur, nxt)] * weight)
            if not candidates:
                break
            a, b = rng.choice(candidates)
            cl_cells.append(b)
            cl_edges.append((a, b))
            unassigned.remove(b)
            if abs(a[0] - b[0]) == 1 and abs(a[1] - b[1]) == 1:
                used_quads_diag.add(quad_of_diag(a, b))
            else:
                for q in quads_of_ortho(a, b):
                    used_quads_ortho.add(q)
        clusters.append({"cells": cl_cells, "edges": cl_edges})

    for cell in sorted(unassigned):
        clusters.append({"cells": [cell], "edges": []})
    return clusters


def main():
    parser = argparse.ArgumentParser(description="Liquid Lattice Patterns SVG Generator")
    parser.add_argument("--seed", type=int, default=None, help="Deterministic seed for procedural pattern")
    parser.add_argument("--spec", type=str, default=None, help="Path to JSON topology spec")
    parser.add_argument("--ink", type=str, default="#0B4F3A", help="Foreground fill color or 'currentColor'")
    parser.add_argument("--grid", type=int, default=4, help="Square lattice dimension (default: 4)")
    parser.add_argument("--compound", action="store_true", help="Merge all clusters into a single <path> for 1-click photo masking")
    parser.add_argument("--out", type=str, required=True, help="Output SVG file path")
    args = parser.parse_args()

    gen = LiquidLatticeGenerator(n=args.grid)
    if args.spec:
        with open(args.spec, "r", encoding="utf-8") as f:
            data = json.load(f)
        clusters = data["clusters"]
    elif args.seed is not None:
        clusters = generate_random_topology(args.seed, n=args.grid)
    else:
        raise SystemExit("Provide either --seed <int> or --spec <file.json>")

    svg = gen.render_svg(clusters, ink=args.ink, compound=args.compound)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Wrote {args.out} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
