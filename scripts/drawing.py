"""General-arrangement drawing of a mobile manipulator, traced from URDF geometry.

Input: geom.json from scripts/export_geometry.mjs (world-space triangles per mesh,
metres, y up). Output: assets/drawing.svg, a static first-angle drawing sheet
whose title block carries the profile's name and role.

Usage: python scripts/drawing.py geom.json   (needs numpy, shapely, fonttools, brotli)
"""

from __future__ import annotations

import json
import math
import sys

import numpy as np
from shapely import affinity
from shapely.geometry import MultiPolygon, Polygon
from shapely.ops import unary_union

import motion
from lib import esc, svg, write

PAPER, INK, FAINT, MID = "#f6f1e4", "#1d2433", "#cfc7b2", "#6b6656"
W, H = 850, 540
S = 215.0  # px per metre on the sheet


def outline(tris: np.ndarray, u: int, v: int, flip_v: bool) -> Polygon | MultiPolygon:
    polys = []
    for t in tris:
        pts = [(p[u], -p[v] if flip_v else p[v]) for p in t]
        poly = Polygon(pts)
        if poly.area > 1e-8:
            polys.append(poly)
    return unary_union(polys).buffer(0.0015, join_style=2).buffer(-0.0015, join_style=2).simplify(0.0012)


def path(geom, ox: float, oy: float) -> str:
    geoms = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
    d = []
    for g in geoms:
        if g.is_empty:
            continue
        for ring in [g.exterior, *g.interiors]:
            xy = [(ox + x * S, oy + y * S) for x, y in ring.coords]
            d.append("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in xy) + "Z")
    return "".join(d)


def view(meshes, u: int, v: int, depth: int, near_positive: bool, ox: float, oy: float, flip_v: bool = True):
    """Draw meshes back to front with paper fill so nearer parts hide farther ones."""
    items = []
    for m in meshes:
        tris = m["tris"]
        items.append((tris[:, :, depth].mean() * (1 if near_positive else -1), outline(tris, u, v, flip_v), m))
    items.sort(key=lambda it: it[0])
    out = []
    for _, g, _m in items:
        out.append(f'<path d="{path(g, ox, oy)}" fill="{PAPER}" stroke="{INK}" stroke-width="1.05" stroke-linejoin="round" fill-rule="evenodd"/>')
    allg = unary_union([g for _, g, _ in items])
    return "".join(out), allg.bounds  # bounds in metres (view coords)


def dim_h(x0: float, x1: float, y: float, ext_from: float, label: str) -> str:
    """Horizontal dimension at height y with extension lines up/down from ext_from."""
    a = 6
    return (
        f'<path d="M{x0:.1f} {ext_from:.1f}V{y + (4 if y > ext_from else -4):.1f}M{x1:.1f} {ext_from:.1f}V{y + (4 if y > ext_from else -4):.1f}" stroke="{MID}" stroke-width=".7"/>'
        f'<path d="M{x0:.1f} {y:.1f}H{x1:.1f}" stroke="{INK}" stroke-width=".7"/>'
        f'<path d="M{x0:.1f} {y:.1f}l{a} -2.2v4.4zM{x1:.1f} {y:.1f}l{-a} -2.2v4.4z" fill="{INK}"/>'
        f'<rect x="{(x0 + x1) / 2 - len(label) * 3.6 - 4:.1f}" y="{y - 7:.1f}" width="{len(label) * 7.2 + 8:.1f}" height="14" fill="{PAPER}"/>'
        f'<text x="{(x0 + x1) / 2:.1f}" y="{y + 4:.1f}" class="m" font-size="11" fill="{INK}" text-anchor="middle">{label}</text>'
    )


def dim_v(y0: float, y1: float, x: float, ext_from: float, label: str) -> str:
    a = 6
    return (
        f'<path d="M{ext_from:.1f} {y0:.1f}H{x + (4 if x > ext_from else -4):.1f}M{ext_from:.1f} {y1:.1f}H{x + (4 if x > ext_from else -4):.1f}" stroke="{MID}" stroke-width=".7"/>'
        f'<path d="M{x:.1f} {y0:.1f}V{y1:.1f}" stroke="{INK}" stroke-width=".7"/>'
        f'<path d="M{x:.1f} {y0:.1f}l-2.2 {a}h4.4zM{x:.1f} {y1:.1f}l-2.2 {-a}h4.4z" fill="{INK}"/>'
        f'<g transform="translate({x:.1f} {(y0 + y1) / 2:.1f}) rotate(-90)"><rect x="{-len(label) * 3.6 - 4:.1f}" y="-7" width="{len(label) * 7.2 + 8:.1f}" height="14" fill="{PAPER}"/>'
        f'<text y="4" class="m" font-size="11" fill="{INK}" text-anchor="middle">{label}</text></g>'
    )


def balloon(x: float, y: float, tx: float, ty: float, n: int) -> str:
    return (
        f'<path d="M{tx:.1f} {ty:.1f}L{x:.1f} {y:.1f}" stroke="{INK}" stroke-width=".7"/><circle cx="{tx:.1f}" cy="{ty:.1f}" r="2" fill="{INK}"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10" fill="{PAPER}" stroke="{INK}" stroke-width=".9"/>'
        f'<text x="{x:.1f}" y="{y + 4:.1f}" class="mb" font-size="11" fill="{INK}" text-anchor="middle">{n}</text>'
    )


def link_paths(meshes, u, v, depth, near_positive, flip_v=True):
    """One outline per link (or per base mesh), with its mean depth for back-to-front ordering."""
    groups: dict[str, list] = {}
    for m in meshes:
        key = m["link"] if m["src"] == "arm" else f'mir:{len(groups)}'
        groups.setdefault(key, []).append(m["tris"])
    out = []
    for key, tl in groups.items():
        tris = np.concatenate(tl)
        out.append((tris[:, :, depth].mean() * (1 if near_positive else -1), key, outline(tris, u, v, flip_v)))
    return sorted(out, key=lambda it: it[0])


def pen(d: str, delay: float, extra: str = "") -> str:
    """An outline the plotter draws in: stroke first, then the paper fill that hides what is behind it."""
    return (f'<path class="o" pathLength="1" style="animation-delay:{delay:.2f}s" d="{d}" fill="{PAPER}" stroke="{INK}" '
            f'stroke-width="1.05" stroke-linejoin="round" fill-rule="evenodd"{extra}/>')


CHAIN = {"link_2": ["j2"], "link_3": ["j2", "j3"], "link_4": ["j2", "j3"], "link_5": ["j2", "j3", "j5"], "link_6": ["j2", "j3", "j5"]}
START = 3.0  # seconds of plotting before the arm starts moving


def wrap(chain: list[str], inner: str) -> str:
    for j in reversed(chain):
        inner = f'<g class="j {j}">{inner}</g>'
    return inner


def joint_css(seq, T, pivots, carry) -> str:
    """Keyframes for each joint (rotation about its real pivot) and for the box hand-offs."""
    css = []
    for i, j in enumerate(["j2", "j3", "j5"]):
        px, py = pivots[j]
        frames = []
        for t, phis in seq:
            a = -math.degrees(phis[i])  # world CCW (y up) -> SVG clockwise-positive (y down)
            frames.append(f"{t / T * 100:.2f}%{{transform:translate({px:.2f}px,{py:.2f}px) rotate({a:.2f}deg) translate({-px:.2f}px,{-py:.2f}px)}}")
        css.append(f"@keyframes {j}{{{''.join(frames)}}}")
        home = -math.degrees(seq[0][1][i])
        css.append(f".{j}{{transform:translate({px:.2f}px,{py:.2f}px) rotate({home:.2f}deg) translate({-px:.2f}px,{-py:.2f}px);"
                   f"animation:{j} {T}s ease-in-out {START}s infinite}}")
    # the box is drawn three times (front slot, tool, rear slot); exactly one is visible at a time
    for where in ("front", "tool", "rear"):
        frames = []
        for k, (t, state) in enumerate(carry):
            frames.append(f"{t / T * 100:.2f}%{{opacity:{1 if state == where else 0}}}")
        css.append(f"@keyframes b{where}{{{''.join(frames)}}}")
        css.append(f".b{where}{{opacity:{1 if carry[0][1] == where else 0};animation:b{where} {T}s step-end {START}s infinite}}")
    return "".join(css)


PEN_CSS = (
    ".o{stroke-dasharray:1;animation:pen 1.5s cubic-bezier(.45,0,.25,1) both}"
    "@keyframes pen{0%{stroke-dashoffset:1;fill-opacity:0}75%{fill-opacity:0}100%{stroke-dashoffset:0;fill-opacity:1}}"
    ".a{animation:ann .8s ease-out both}@keyframes ann{from{opacity:0}}"
    "@media (prefers-reduced-motion:reduce){.o,.a,.j,.bfront,.btool,.brear{animation:none!important}}"
)


def main(src: str) -> None:
    data = json.load(open(src))
    meshes = [{**m, "src": "mir" if m["link"] == "mir" else "arm", "tris": np.array(m["tris"], dtype=float).reshape(-1, 3, 3)} for m in data["meshes"]]
    J = data["joints"]
    mir = np.concatenate([m["tris"].reshape(-1, 3) for m in meshes if m["src"] == "mir"])
    lo, hi = mir.min(0), mir.max(0)
    deck = hi[1]
    static = [m for m in meshes if m["src"] == "mir" or m["link"] in ("base_link", "link_1")]

    b = [
        f'<rect width="{W}" height="{H}" rx="8" fill="{PAPER}"/>',
        f'<rect x="12.5" y="12.5" width="{W - 25}" height="{H - 25}" stroke="{INK}" stroke-width="1.4"/>',
        f'<rect x="20.5" y="20.5" width="{W - 41}" height="{H - 41}" stroke="{INK}" stroke-width=".6"/>',
    ]
    for i in range(6):
        x = 20.5 + (W - 41) * (i + 0.5) / 6
        b.append(f'<text x="{x:.1f}" y="18" class="m" font-size="7" fill="{MID}" text-anchor="middle">{i + 1}</text>')
        b.append(f'<text x="{x:.1f}" y="{H - 13.5}" class="m" font-size="7" fill="{MID}" text-anchor="middle">{i + 1}</text>')
        if i:
            xx = 20.5 + (W - 41) * i / 6
            b.append(f'<path d="M{xx:.1f} 12.5v8M{xx:.1f} {H - 20.5}v8" stroke="{INK}" stroke-width=".6"/>')
    for i, ch in enumerate("ABCD"):
        y = 20.5 + (H - 41) * (i + 0.5) / 4
        b.append(f'<text x="16.5" y="{y + 2.5:.1f}" class="m" font-size="7" fill="{MID}" text-anchor="middle">{ch}</text>')
        b.append(f'<text x="{W - 16.5}" y="{y + 2.5:.1f}" class="m" font-size="7" fill="{MID}" text-anchor="middle">{ch}</text>')

    # SIDE ELEVATION: u = x, v = y (up), seen from +z. The arm moves here.
    ex0, ground = 92 - lo[0] * S, 282.0
    sx = lambda x: ex0 + x * S  # noqa: E731
    sy = lambda y: ground - y * S  # noqa: E731
    ann = []  # annotations that fade in after the plot
    b.append(f'<path class="a" style="animation-delay:.2s" d="M{sx(lo[0]) - 20:.1f} {ground + .5:.1f}H{sx(hi[0]) + 20:.1f}" stroke="{INK}" stroke-width=".8"/>')
    hatch = "".join(f"M{sx(lo[0]) - 20 + k * 8:.1f} {ground + 1:.1f}l-5 5" for k in range(int((hi[0] - lo[0]) * S / 8) + 6))
    b.append(f'<path class="a" style="animation-delay:.3s" d="{hatch}" stroke="{MID}" stroke-width=".6"/>')

    l1 = math.dist(J["link_2"]["p"][:2], J["link_3"]["p"][:2])
    l2 = math.dist(J["link_3"]["p"][:2], J["link_5"]["p"][:2])
    flange = math.dist(J["link_5"]["p"][:2], J["link_6"]["p"][:2]) + (1.408 - J["link_6"]["p"][1])
    j2 = tuple(J["link_2"]["p"][:2])
    seq, carry, T = motion.plan(j2, l1, l2, flange + motion.TOOL)
    pivots = {k: (sx(J[n]["p"][0]), sy(J[n]["p"][1])) for k, n in (("j2", "link_2"), ("j3", "link_3"), ("j5", "link_5"))}

    items = link_paths(meshes, 0, 1, 2, True)
    n = len(items)
    for k, (_, key, g) in enumerate(items):
        p = pen(path(g, ex0, ground), 0.1 + 1.3 * k / n)
        b.append(wrap(CHAIN.get(key, []), p))

    # schematic vacuum tool on the flange and the box, drawn at the zero pose (arm pointing up)
    fx, fy = J["link_5"]["p"][0], J["link_5"]["p"][1] + flange
    tool = (f"M{sx(fx - .022):.1f} {sy(fy):.1f}V{sy(fy + .035):.1f}H{sx(fx + .022):.1f}V{sy(fy):.1f}Z"
            f"M{sx(fx - .016):.1f} {sy(fy + .035):.1f}L{sx(fx - .036):.1f} {sy(fy + motion.TOOL):.1f}H{sx(fx + .036):.1f}L{sx(fx + .016):.1f} {sy(fy + .035):.1f}Z")
    tip = fy + motion.TOOL

    def box(x0, y0):
        w, h = motion.BOX_W * S, motion.BOX_H * S
        return (f'<rect x="{sx(x0) - w / 2:.1f}" y="{sy(y0) - h:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{PAPER}" stroke="{INK}" stroke-width="1.05"/>'
                f'<path d="M{sx(x0) - w / 2:.1f} {sy(y0) - h + 5:.1f}h{w:.1f}" stroke="{INK}" stroke-width=".6"/>')

    # in the zero pose the tool points up, so the held box sits above the cup, flipped so its lid line ends up on top when the tool points down
    held = (f'<g transform="rotate(180 {sx(fx):.1f} {sy(tip + motion.BOX_H / 2):.1f})">'
            f'{box(fx, tip)}</g>')
    b.append(f'<g class="a" style="animation-delay:1.2s"><g class="bfront">{box(motion.FRONT_X, deck)}</g></g>')
    b.append(f'<g class="brear">{box(motion.REAR_X, deck)}</g>')
    b.append(wrap(["j2", "j3", "j5"], pen(tool, 1.4) + f'<g class="btool">{held}</g>'))

    L = hi[0] - lo[0]
    ann.append(dim_h(sx(lo[0]), sx(hi[0]), ground + 26, ground + 2, f"{L * 1000:.0f}"))
    ann.append(dim_v(sy(deck), ground, sx(hi[0]) + 24, sx(hi[0]) + 2, f"{deck * 1000:.0f}"))
    ann.append(dim_v(sy(j2[1]), ground, sx(lo[0]) - 30, sx(lo[0]) - 2, f"{j2[1] * 1000:.0f}"))
    ann.append(f'<text x="{sx((lo[0] + hi[0]) / 2):.1f}" y="{ground + 48}" class="mb" font-size="10" fill="{INK}" text-anchor="middle" letter-spacing="1">SIDE ELEVATION</text>')
    ann.append(f'<path d="M{sx(lo[0]) - 34:.1f} {sy(j2[1]):.1f}H{pivots["j2"][0] - 6:.1f}" stroke="{MID}" stroke-width=".6" stroke-dasharray="4 2 1 2"/>')

    # PLAN and END VIEW show the base and the arm's pedestal; the arm itself is drawn in the elevation only
    py0 = ground + 64 - lo[2] * S
    for k, (_, key, g) in enumerate(link_paths(static, 0, 2, 1, True, flip_v=False)):
        b.append(pen(path(g, ex0, py0), 0.3 + 1.0 * k / n))
    Wd = hi[2] - lo[2]
    ann.append(dim_v(py0 + lo[2] * S, py0 + hi[2] * S, sx(lo[0]) - 30, sx(lo[0]) - 2, f"{Wd * 1000:.0f}"))
    ann.append(f'<text x="{sx((lo[0] + hi[0]) / 2):.1f}" y="{py0 + hi[2] * S + 20:.1f}" class="mb" font-size="10" fill="{INK}" text-anchor="middle" letter-spacing="1">PLAN</text>')

    tx_col = W - 20.5 - 330
    vx0 = (sx(hi[0]) + 44 + tx_col - 16) / 2
    endm = [{**m, "tris": m["tris"] * np.array([1, 1, -1])} for m in static]
    b.append(f'<path class="a" style="animation-delay:.2s" d="M{vx0 + lo[2] * S - 14:.1f} {ground + .5:.1f}H{vx0 + hi[2] * S + 14:.1f}" stroke="{INK}" stroke-width=".8"/>')
    for k, (_, key, g) in enumerate(link_paths(endm, 2, 1, 0, False)):
        b.append(pen(path(g, vx0, ground), 0.5 + 1.0 * k / n))
    ann.append(dim_h(vx0 + lo[2] * S, vx0 + hi[2] * S, ground + 26, ground + 2, f"{Wd * 1000:.0f}"))
    ann.append(f'<text x="{vx0:.1f}" y="{ground + 48}" class="mb" font-size="10" fill="{INK}" text-anchor="middle" letter-spacing="1">END VIEW</text>')

    # balloons point at parts that do not move
    ann.append(balloon(sx(0.05), sy(deck) + 30, sx(0.05), sy(deck * 0.5), 1))
    ann.append(balloon(sx(-0.36), sy(0.66), sx(-0.2), sy(0.56), 2))
    b.append(f'<g class="a" style="animation-delay:1.9s">{"".join(ann)}</g>')

    # title block + parts list + notes (bottom right)
    tx, ty, tw = W - 20.5 - 330, H - 20.5 - 150, 330
    rows = [
        (ty, 50, [(tw, "PRANAV KOLEKAR", "ROBOTICS SOFTWARE ENGINEER  ·  PHYSICAL AI & SIM-TO-REAL", True)]),
        (ty + 50, 34, [(tw, "TITLE", "MOBILE MANIPULATOR  —  GENERAL ARRANGEMENT", False)]),
        (ty + 84, 33, [(165, "BASE URDF", "DFKI-NI/mir_robot", False), (165, "ARM URDF", "doosan-robot2", False)]),
        (ty + 117, 33, [(120, "DATE", "2026-12", False), (55, "UNITS", "mm", False), (55, "REV", "E", False), (50, "SHEET", "1/5", False), (50, "PROJ", "", False)]),
    ]
    b.append(f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{tw}" height="150" fill="{PAPER}" stroke="{INK}" stroke-width="1.2"/>')
    for ry, rh, cells in rows:
        cx = tx
        b.append(f'<path d="M{tx:.1f} {ry:.1f}H{tx + tw:.1f}" stroke="{INK}" stroke-width=".8"/>')
        for cw, k, v, big in cells:
            if cx > tx:
                b.append(f'<path d="M{cx:.1f} {ry:.1f}V{ry + rh:.1f}" stroke="{INK}" stroke-width=".8"/>')
            if big:
                b.append(f'<text x="{cx + 10:.1f}" y="{ry + 26:.1f}" class="mb" font-size="19" fill="{INK}" letter-spacing="2">{esc(k)}</text>'
                         f'<text x="{cx + 10:.1f}" y="{ry + 42:.1f}" class="m" font-size="8.6" fill="{MID}" letter-spacing=".6">{esc(v)}</text>')
            else:
                b.append(f'<text x="{cx + 6:.1f}" y="{ry + 11:.1f}" class="m" font-size="6.8" fill="{MID}" letter-spacing=".8">{esc(k)}</text>'
                         f'<text x="{cx + 6:.1f}" y="{ry + 25:.1f}" class="m" font-size="10" fill="{INK}">{esc(v)}</text>')
            cx += cw
        sx, sy = tx + tw - 26, ty + 140
    # first-angle symbol (ISO 5456-2): frustum on the left, its end view (two circles) on the right
    b.append(f'<g stroke="{INK}" stroke-width=".8"><path d="M{sx - 20} {sy - 6}L{sx - 4} {sy - 9}V{sy + 3}L{sx - 20} {sy}Z"/>'
             f'<circle cx="{sx + 10}" cy="{sy - 3}" r="6"/><circle cx="{sx + 10}" cy="{sy - 3}" r="2.6"/></g>')

    # parts list above the title block
    px, py = tx, ty - 114
    parts = [("1", "MOBILE BASE", "MiR100 · differential drive"), ("2", "COBOT", "Doosan A0509 · 6-DOF"), ("3", "TOTE", "120 x 90 · vacuum pick")]
    b.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{tw}" height="70" fill="{PAPER}" stroke="{INK}" stroke-width="1"/>'
             f'<path d="M{px:.1f} {py + 18:.1f}H{px + tw:.1f}M{px + 30:.1f} {py:.1f}V{py + 70:.1f}M{px + 130:.1f} {py:.1f}V{py + 70:.1f}" stroke="{INK}" stroke-width=".7"/>'
             f'<text x="{px + 15:.1f}" y="{py + 12:.1f}" class="m" font-size="7" fill="{MID}" text-anchor="middle">ITEM</text>'
             f'<text x="{px + 38:.1f}" y="{py + 12:.1f}" class="m" font-size="7" fill="{MID}">PART</text>'
             f'<text x="{px + 138:.1f}" y="{py + 12:.1f}" class="m" font-size="7" fill="{MID}">SPEC / STACK</text>')
    for i, (n, part, spec) in enumerate(parts):
        yy = py + 31 + i * 16
        b.append(f'<text x="{px + 15:.1f}" y="{yy:.1f}" class="m" font-size="9.5" fill="{INK}" text-anchor="middle">{n}</text>'
                 f'<text x="{px + 38:.1f}" y="{yy:.1f}" class="m" font-size="9.5" fill="{INK}">{esc(part)}</text>'
                 f'<text x="{px + 138:.1f}" y="{yy:.1f}" class="m" font-size="9.5" fill="{INK}">{esc(spec)}</text>')
    notes = ["NOTES", "1. ALL DIMENSIONS IN mm. GEOMETRY FROM URDF MESHES.", "2. ARM SHOWN IN SIDE ELEVATION ONLY; JOINTS 2, 3, 5 ANIMATED.", "3. VACUUM TOOL SCHEMATIC. VALIDATE IN SIM FIRST."]
    for i, n in enumerate(notes):
        b.append(f'<text x="{px:.1f}" y="{py - 44 + i * 11:.1f}" class="{"mb" if i == 0 else "m"}" font-size="8" fill="{INK}">{esc(n)}</text>')

    # revision table (top right) doubles as career history
    revs = [("A", "EMBEDDED SYSTEMS DEVELOPER · INDKARTA", "2023-10"), ("B", "ROBOTICS LEAD · ABU ROBOCON", "2024-02"),
            ("C", "ROBOTICS DEVELOPER · ONDROID", "2025-02"), ("D", "ROBOTICS SW ENGINEER · NXTWAVE", "2025-06"),
            ("E", "ROBOTICS SW ENGINEER · NEURAL FOUNDRY", "2026-02")]
    rx, ry, rh = tx, 20.5, 15
    b.append(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{tw}" height="{rh * (len(revs) + 1)}" fill="{PAPER}" stroke="{INK}" stroke-width="1"/>'
             f'<path d="M{rx + 30:.1f} {ry:.1f}V{ry + rh * (len(revs) + 1):.1f}M{rx + tw - 64:.1f} {ry:.1f}V{ry + rh * (len(revs) + 1):.1f}" stroke="{INK}" stroke-width=".7"/>'
             f'<text x="{rx + 15:.1f}" y="{ry + 10.5:.1f}" class="m" font-size="7" fill="{MID}" text-anchor="middle">REV</text>'
             f'<text x="{rx + 38:.1f}" y="{ry + 10.5:.1f}" class="m" font-size="7" fill="{MID}">DESCRIPTION</text>'
             f'<text x="{rx + tw - 56:.1f}" y="{ry + 10.5:.1f}" class="m" font-size="7" fill="{MID}">DATE</text>')
    for i, (r, desc, date) in enumerate(revs):
        yy = ry + rh * (i + 1)
        b.append(f'<path d="M{rx:.1f} {yy:.1f}H{rx + tw:.1f}" stroke="{INK}" stroke-width=".5"/>'
                 f'<text x="{rx + 15:.1f}" y="{yy + 10.5:.1f}" class="{"mb" if r == "E" else "m"}" font-size="8.5" fill="{INK}" text-anchor="middle">{r}</text>'
                 f'<text x="{rx + 38:.1f}" y="{yy + 10.5:.1f}" class="{"mb" if r == "E" else "m"}" font-size="8.5" fill="{INK}">{esc(desc)}</text>'
                 f'<text x="{rx + tw - 56:.1f}" y="{yy + 10.5:.1f}" class="m" font-size="8.5" fill="{INK}">{date}</text>')

    write("drawing.svg", svg(W, H, "".join(b), PEN_CSS + joint_css(seq, T, pivots, carry), "Pranav Kolekar, Robotics Software Engineer. General-arrangement drawing of a mobile manipulator, a MiR100 base with a Doosan A0509 arm, traced from URDF geometry. The arm moves a tote between two slots on the deck."))


if __name__ == "__main__":
    main(sys.argv[1])
