"""Animated drawing sheets 2-5, one per robot, traced from each robot's meshes.

Each sheet plots itself in, then the robot does its job. Only real joints move, about
the pivots exported with the geometry, and only joints whose axis points straight at
the viewer, so every link stays a rigid outline:

  2  Unitree Go2   trots in place; thigh and calf angles from two-link IK per leg
  3  F1TENTH       laps a track in plan view; front wheels steer by pure pursuit
  4  SO-ARM100     LeRobot leader-follower teleop; the follower copies the leader late
  5  Doosan A0509  the Isaac Lab reach task: the tool tip goes to a series of targets

Input: a directory of geometry JSON from scripts/export_geometry.mjs.
Usage: python scripts/sheets.py <geometry-dir>
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import MultiPolygon

from drawing import FAINT, INK, MID, PAPER, PEN_CSS, dim_h, dim_v, outline
from lib import esc, svg, write

W, H = 420, 300
STRIP = 74  # title strip height
TOP, BOTTOM = 26, H - 16.5 - STRIP  # drawing area, vertically
START = 3.0  # seconds of plotting before anything moves


# ---------------------------------------------------------------- geometry


class View:
    """Orthographic view: screen right = U, screen up = V, the viewer looks along -(U x V)."""

    def __init__(self, U, V, s: float, ox: float, oy: float):
        self.U, self.V = np.array(U, float), np.array(V, float)
        self.T = np.cross(self.U, self.V)  # towards the viewer
        self.s, self.ox, self.oy = s, ox, oy

    def uv(self, p) -> tuple[float, float]:
        p = np.asarray(p, float)
        return float(p @ self.U), float(p @ self.V)

    def px(self, p) -> tuple[float, float]:
        u, v = self.uv(p)
        return self.ox + u * self.s, self.oy - v * self.s

    def outlines(self, meshes):
        """Far-to-near (link, outline) pairs; outlines are in metres as (u, -v)."""
        groups: dict[str, list] = {}
        for m in meshes:
            groups.setdefault(m["link"], []).append(m["tris"])
        out = []
        for link, tl in groups.items():
            t = np.concatenate(tl)
            q = np.stack([t @ self.U, t @ self.V, t @ self.T], axis=-1)
            out.append((q[:, :, 2].mean(), link, outline(q, 0, 1, True)))
        return [(link, g) for _, link, g in sorted(out, key=lambda it: it[0])]

    def d(self, geom) -> str:
        geoms = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
        parts = []
        for g in geoms:
            if g.is_empty:
                continue
            for ring in [g.exterior, *g.interiors]:
                parts.append("M" + " L".join(f"{self.ox + x * self.s:.1f} {self.oy + y * self.s:.1f}" for x, y in ring.coords) + "Z")
        return "".join(parts)


def load(src: Path, name: str):
    data = json.load(open(src / f"{name}.json"))
    meshes = [{"link": m["link"], "tris": np.array(m["tris"], float).reshape(-1, 3, 3)} for m in data["meshes"]]
    return meshes, data["joints"]


def bounds(meshes, view: View):
    pts = np.concatenate([m["tris"].reshape(-1, 3) for m in meshes])
    u, v = pts @ view.U, pts @ view.V
    return u.min(), u.max(), v.min(), v.max()


def link_points(meshes, link: str, view: View):
    pts = np.concatenate([m["tris"].reshape(-1, 3) for m in meshes if m["link"] == link])
    return pts @ view.U, pts @ view.V


def wrap(a: float) -> float:
    return (a + math.pi) % (2 * math.pi) - math.pi


def heading(p, q) -> float:
    """Direction angle of p -> q in the view plane, from +v, counter-clockwise."""
    return math.atan2(-(q[0] - p[0]), q[1] - p[1])


def two_link(p0, l1, l2, target, bend: float):
    """Absolute direction angles (a1, a2) reaching `target`; the sign of `bend` picks the knee/elbow side."""
    dx, dy = target[0] - p0[0], target[1] - p0[1]
    d = min(math.hypot(dx, dy), l1 + l2 - 1e-6)
    e = math.copysign(math.acos(max(-1.0, min(1.0, (d * d - l1 * l1 - l2 * l2) / (2 * l1 * l2)))), bend)
    a1 = math.atan2(-dx, dy) - math.atan2(l2 * math.sin(e), l1 + l2 * math.cos(e))
    return a1, a1 + e


def three_link(p0, ls, tip, tool: float, bend: float):
    """Absolute direction angles for a planar 3R chain whose last link points along `tool`."""
    w = (tip[0] + ls[2] * math.sin(tool), tip[1] - ls[2] * math.cos(tool))
    a1, a2 = two_link(p0, ls[0], ls[1], w, bend)
    return a1, a2, tool


def rel(absolute, rest):
    """Absolute link directions -> joint angles relative to the exported zero pose."""
    out, prev_a, prev_r = [], 0.0, 0.0
    for a, r in zip(absolute, rest):
        out.append(wrap((a - prev_a) - (r - prev_r)))
        prev_a, prev_r = a, r
    return out


# ---------------------------------------------------------------- svg pieces


def pen(d: str, delay: float, width: float = 1.0) -> str:
    return (f'<path class="o" pathLength="1" style="animation-delay:{delay:.2f}s" d="{d}" fill="{PAPER}" '
            f'stroke="{INK}" stroke-width="{width}" stroke-linejoin="round" fill-rule="evenodd"/>')


def phantom(d: str) -> str:
    """Phantom line (long dash, short dash): an alternative position or a second instance."""
    return f'<path d="{d}" fill="{PAPER}" stroke="{MID}" stroke-width=".8" stroke-dasharray="6 2 1.5 2" stroke-linejoin="round" fill-rule="evenodd"/>'


def nest(classes: list[str], inner: str) -> str:
    for c in reversed(classes):
        inner = f'<g class="j {c}">{inner}</g>'
    return inner


def rotation(cls: str, pivot, track, T: float, delay: float, timing: str = "ease-in-out") -> str:
    """CSS for a group turning about `pivot` (px). `track` is [(t, CCW radians)]; SVG angles run clockwise."""
    frames = "".join(f"{t / T * 100:.2f}%{{transform:rotate({-math.degrees(a):.2f}deg)}}" for t, a in track)
    return (f"@keyframes {cls}{{{frames}}}"
            f".{cls}{{transform-box:view-box;transform-origin:{pivot[0]:.2f}px {pivot[1]:.2f}px;"
            f"transform:rotate({-math.degrees(track[0][1]):.2f}deg);animation:{cls} {T}s {timing} {delay}s infinite}}")


def switch(cls: str, spans, T: float, delay: float) -> str:
    """Show an element only during `spans` [(t0, t1)] of each cycle."""
    frames = "0%{opacity:0}" + "".join(f"{a / T * 100:.2f}%{{opacity:1}}{b / T * 100:.2f}%{{opacity:0}}" for a, b in spans)
    first = 1 if spans and spans[0][0] == 0 else 0
    return f"@keyframes {cls}{{{frames}}}.{cls}{{opacity:{first};animation:{cls} {T}s step-end {delay}s infinite}}"


def ground(x0: float, x1: float, y: float, delay: float = 0.2) -> str:
    hatch = "".join(f"M{x0 + k * 7:.1f} {y + 1:.1f}l-4 4" for k in range(1, int((x1 - x0) / 7) + 1))
    return (f'<g class="a" style="animation-delay:{delay}s"><path d="M{x0:.1f} {y + .5:.1f}H{x1:.1f}" stroke="{INK}" stroke-width=".8"/>'
            f'<path d="{hatch}" stroke="{FAINT}" stroke-width=".7"/></g>')


def frame(n: int, title: str, sub: str, role: tuple[str, str]) -> list[str]:
    b = [
        f'<rect width="{W}" height="{H}" rx="6" fill="{PAPER}"/>',
        f'<rect x="10.5" y="10.5" width="{W - 21}" height="{H - 21}" stroke="{INK}" stroke-width="1.2"/>',
        f'<rect x="16.5" y="16.5" width="{W - 33}" height="{H - 33}" stroke="{INK}" stroke-width=".5"/>',
    ]
    ty = BOTTOM
    b.append(f'<path d="M16.5 {ty:.1f}H{W - 16.5}M{W - 16.5 - 96:.1f} {ty:.1f}V{H - 16.5}M{W - 16.5 - 96:.1f} {ty + STRIP / 2:.1f}H{W - 16.5}" stroke="{INK}" stroke-width=".8"/>')
    b.append(f'<text x="26" y="{ty + 30:.1f}" class="mb" font-size="17" fill="{INK}" letter-spacing="1.5">{esc(title)}</text>')
    b.append(f'<text x="26" y="{ty + 50:.1f}" class="m" font-size="7.6" fill="{MID}" letter-spacing=".2">{esc(sub)}</text>')
    b.append(f'<text x="26" y="{ty + 63:.1f}" class="m" font-size="7" fill="{MID}" letter-spacing=".3">TRACED FROM MESHES · DIMENSIONS IN mm</text>')
    cx = W - 16.5 - 90
    b.append(f'<text x="{cx:.1f}" y="{ty + 11:.1f}" class="m" font-size="6.5" fill="{MID}" letter-spacing=".8">WORK</text>'
             f'<text x="{cx:.1f}" y="{ty + 27:.1f}" class="m" font-size="10" fill="{INK}">{esc(role[0])} {role[1]}</text>'
             f'<text x="{cx:.1f}" y="{ty + STRIP / 2 + 11:.1f}" class="m" font-size="6.5" fill="{MID}" letter-spacing=".8">SHEET</text>'
             f'<text x="{cx:.1f}" y="{ty + STRIP / 2 + 27:.1f}" class="mb" font-size="12" fill="{INK}">{n} / 5</text>')
    return b


def label(x: float, y: float, text: str) -> str:
    return f'<text x="{x:.1f}" y="{y:.1f}" class="mb" font-size="7.5" fill="{INK}" text-anchor="middle" letter-spacing=".8">{esc(text)}</text>'


def annotations(items: list[str]) -> str:
    return f'<g class="a" style="animation-delay:1.8s">{"".join(items)}</g>'


def finish(name: str, n: int, body: list[str], css: str, desc: str) -> None:
    write(f"sheet-{name}.svg", svg(W, H, "".join(body), PEN_CSS + css, f"Drawing sheet {n} of 5. {desc}"))


# ---------------------------------------------------------------- sheet 2: Go2


def go2(src: Path) -> None:
    meshes, J = load(src, "go2")
    probe = View((1, 0, 0), (0, 1, 0), 1, 0, 0)
    u0, u1, v0, v1 = bounds(meshes, probe)
    s = min((W - 120) / (u1 - u0), (BOTTOM - TOP - 56) / (v1 - v0))
    gy = BOTTOM - 38
    side = View((1, 0, 0), (0, 1, 0), s, (W - (u1 - u0) * s) / 2 - u0 * s, gy + v0 * s)

    b = frame(2, "UNITREE GO2", "QUADRUPED · ROS 2 SDK OVER WEBRTC + CYCLONEDDS", ("NXTWAVE", "2025"))
    b.append(ground(side.ox + u0 * s - 16, side.ox + u1 * s + 16, gy))

    # trot in place: diagonal pairs swing in turn; each foot lifts straight up and comes back down
    cycle, steps, lift, n = 0.7, 6, 0.06, 8
    stand = 1.5
    T = stand + steps * cycle + stand
    css, chains = [], {}
    for leg, phase in (("FL", 0.0), ("RR", 0.0), ("FR", 0.5), ("RL", 0.5)):
        hip, knee = side.uv(J[f"{leg}_thigh"]["p"]), side.uv(J[f"{leg}_calf"]["p"])
        cu, cv = link_points(meshes, f"{leg}_calf", side)
        foot = (float(cu[cv.argmin()]), float(cv.min()) + 0.022)  # centre of the foot sphere
        l1, l2 = math.dist(hip, knee), math.dist(knee, foot)
        rest = (heading(hip, knee), heading(knee, foot))
        bend = wrap(rest[1] - rest[0])
        track = [(0.0, [0.0, 0.0])]
        for k in range(steps * n + 1):
            ph = (k / n + phase) % 1.0
            h = lift * math.sin(math.pi * ph / 0.5) if ph < 0.5 else 0.0
            track.append((stand + k * cycle / n, rel(two_link(hip, l1, l2, (foot[0], foot[1] + h), bend), rest)))
        track.append((T, [0.0, 0.0]))
        for j, joint in enumerate(("thigh", "calf")):
            css.append(rotation(f"{leg}{joint[0]}", side.px(J[f"{leg}_{joint}"]["p"]), [(t, a[j]) for t, a in track], T, START, "linear"))
        chains[f"{leg}_thigh"] = [f"{leg}t"]
        chains[f"{leg}_calf"] = [f"{leg}t", f"{leg}c"]

    items = side.outlines(meshes)
    for k, (link, g) in enumerate(items):
        b.append(nest(chains.get(link, []), pen(side.d(g), 0.1 + 1.4 * k / len(items))))
    b.append(annotations([
        dim_h(side.ox + u0 * s, side.ox + u1 * s, gy + 20, gy + 2, f"{(u1 - u0) * 1000:.0f}"),
        dim_v(gy - (v1 - v0) * s, gy, side.ox + u0 * s - 18, side.ox + u0 * s - 2, f"{(v1 - v0) * 1000:.0f}"),
        label(W / 2, gy + 34, "SIDE ELEVATION · TROT IN PLACE"),
    ]))
    finish("go2", 2, b, "".join(css), "Unitree Go2 quadruped, side elevation traced from its meshes, trotting in place.")


# ---------------------------------------------------------------- sheet 3: F1TENTH


def f1tenth(src: Path) -> None:
    meshes, J = load(src, "f1tenth")
    b = frame(3, "F1TENTH", "1/10 RACE CAR · AUTOWARE · PURE PURSUIT TRACKING", ("NXTWAVE", "2025"))

    # left column: side elevation and end view, static (rolling is invisible on round wheels)
    probe = View((1, 0, 0), (0, 1, 0), 1, 0, 0)
    u0, u1, v0, v1 = bounds(meshes, probe)
    s1 = 117 / (u1 - u0)
    gy1 = TOP + 22 + (v1 - v0) * s1
    side = View((1, 0, 0), (0, 1, 0), s1, 44 - u0 * s1, gy1 + v0 * s1)
    b.append(ground(side.ox + u0 * s1 - 8, side.ox + u1 * s1 + 8, gy1))
    for k, (_, g) in enumerate(side.outlines(meshes)):
        b.append(pen(side.d(g), 0.1 + 0.8 * k / 20, 0.8))
    e0, e1, _, _ = bounds(meshes, View((0, 0, -1), (0, 1, 0), 1, 0, 0))
    gy2 = gy1 + 40 + (v1 - v0) * s1
    end = View((0, 0, -1), (0, 1, 0), s1, 44 + ((u1 - u0) - (e1 - e0)) * s1 / 2 - e0 * s1, gy2 + v0 * s1)
    b.append(ground(end.ox + e0 * s1 - 8, end.ox + e1 * s1 + 8, gy2))
    for k, (_, g) in enumerate(end.outlines(meshes)):
        b.append(pen(end.d(g), 0.3 + 0.8 * k / 20, 0.8))
    ann = [
        dim_h(side.ox + u0 * s1, side.ox + u1 * s1, gy1 + 14, gy1 + 2, f"{(u1 - u0) * 1000:.0f}"),
        dim_h(end.ox + e0 * s1, end.ox + e1 * s1, gy2 + 14, gy2 + 2, f"{(e1 - e0) * 1000:.0f}"),
        dim_v(gy1 - (v1 - v0) * s1, gy1, side.ox + u0 * s1 - 12, side.ox + u0 * s1 - 2, f"{(v1 - v0) * 1000:.0f}"),
    ]

    # right: plan view of a lap on a stadium track, rear axle on the centre line
    st = 62.0  # px per metre on the track
    R, half = 0.55, 0.62  # turn radius and half straight (m)
    cx, cy = 292.0, (TOP + BOTTOM) / 2 - 8
    perim = 4 * half + 2 * math.pi * R

    def at(d: float):
        """Point (m) and screen heading at arc length d; clockwise on screen from the top straight."""
        d %= perim
        if d < 2 * half:
            return (-half + d, -R), 0.0
        d -= 2 * half
        if d < math.pi * R:
            a = d / R
            return (half + R * math.sin(a), -R * math.cos(a)), a
        d -= math.pi * R
        if d < 2 * half:
            return (half - d, R), math.pi
        a = (d - 2 * half) / R
        return (-half - R * math.sin(a), R * math.cos(a)), math.pi + a

    wheelbase, Ld = 0.33, 0.6
    lap, N = 7.0, 72
    car_k, steer_k, look_k = [], [], []
    for k in range(N + 1):
        d = perim * k / N
        p, hdg = at(d)
        lo, hi = d, d + 2 * Ld  # the lookahead point: one Ld (chord) further along the path
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if math.dist(at(mid)[0], p) < Ld else (lo, mid)
        q = at(lo)[0]
        alpha = wrap(math.atan2(q[1] - p[1], q[0] - p[0]) - hdg)
        delta = math.atan(2 * wheelbase * math.sin(alpha) / Ld)  # pure pursuit steering law
        pct = k / N * 100
        car_k.append(f"{pct:.2f}%{{transform:translate({cx + p[0] * st:.1f}px,{cy + p[1] * st:.1f}px) rotate({math.degrees(hdg):.1f}deg)}}")
        steer_k.append(f"{pct:.2f}%{{transform:rotate({math.degrees(delta):.1f}deg)}}")
        look_k.append(f"{pct:.2f}%{{transform:rotate({math.degrees(alpha):.1f}deg)}}")
    (px0, py0), h0 = at(0)
    css = [
        f"@keyframes car{{{''.join(car_k)}}}.car{{transform:translate({cx + px0 * st:.1f}px,{cy + py0 * st:.1f}px) rotate({math.degrees(h0):.1f}deg);animation:car {lap}s linear {START}s infinite}}",
        f"@keyframes steer{{{''.join(steer_k)}}}.steer{{transform-box:view-box;animation:steer {lap}s linear {START}s infinite}}",
        f"@keyframes look{{{''.join(look_k)}}}.look{{transform-box:view-box;transform-origin:0 0;animation:look {lap}s linear {START}s infinite}}",
    ]

    def stadium(off: float) -> str:
        r = (R + off) * st
        return (f"M{cx - half * st:.1f} {cy - r:.1f}H{cx + half * st:.1f}A{r:.1f} {r:.1f} 0 0 1 {cx + half * st:.1f} {cy + r:.1f}"
                f"H{cx - half * st:.1f}A{r:.1f} {r:.1f} 0 0 1 {cx - half * st:.1f} {cy - r:.1f}Z")

    # track edges, and the centre line as a chain line
    b.append(f'<g class="a" style="animation-delay:.2s"><path d="{stadium(0.3)}{stadium(-0.3)}" stroke="{INK}" stroke-width=".8" fill="none"/>'
             f'<path d="{stadium(0)}" stroke="{MID}" stroke-width=".6" stroke-dasharray="9 2.5 1.5 2.5" fill="none"/></g>')

    # the car in plan, in its own frame: rear axle at the origin, +x forward
    plan = View((1, 0, 0), (0, 0, -1), st, 0.165 * st, 0)
    car = []
    for link, g in plan.outlines(meshes):
        d = pen(plan.d(g), 1.2, 0.7)
        if link in ("wheel_fl", "wheel_fr"):
            wx, wy = plan.px(J[link]["p"])
            d = f'<g class="j steer" style="transform-origin:{wx:.1f}px {wy:.1f}px">{d}</g>'
        car.append(d)
    look = (f'<g class="j look"><path d="M0 0H{Ld * st:.1f}" stroke="{INK}" stroke-width=".6" stroke-dasharray="2 2"/>'
            f'<circle cx="{Ld * st:.1f}" cy="0" r="2.4" fill="{PAPER}" stroke="{INK}" stroke-width=".8"/></g>')
    b.append(f'<g class="j car">{look}{"".join(car)}</g>')
    ann.append(label(cx, cy + (R + 0.3) * st + 16, f"PLAN · PURE PURSUIT · LOOKAHEAD {Ld * 1000:.0f}"))
    ann.append(f'<text x="{cx:.1f}" y="{cy + 3:.1f}" class="m" font-size="7" fill="{MID}" text-anchor="middle">R{R * 1000:.0f} · WHEELBASE {wheelbase * 1000:.0f}</text>')
    b.append(annotations(ann))
    finish("f1tenth", 3, b, "".join(css), "F1TENTH race car: side and end elevations, and a plan view of the car lapping a track with pure-pursuit steering.")


# ---------------------------------------------------------------- sheet 4: SO-ARM100


def so100(src: Path) -> None:
    meshes, J = load(src, "so100")
    names = ["Upper_Arm", "Lower_Arm", "Wrist_Pitch_Roll"]
    probe = View((0, 0, 1), (0, 1, 0), 1, 0, 0)
    u0, u1, v0, v1 = bounds(meshes, probe)
    piv = [probe.uv(J[n]["p"]) for n in names]
    wu, wv = link_points(meshes, "Wrist_Pitch_Roll", probe)
    tip = (float(wu[wv.argmin()]), float(wv.min()))  # jaw tips
    ls = (math.dist(piv[0], piv[1]), math.dist(piv[1], piv[2]), math.dist(piv[2], tip))
    rest = (heading(piv[0], piv[1]), heading(piv[1], piv[2]), heading(piv[2], tip))
    bend = wrap(rest[1] - rest[0])
    down = rest[2] + wrap(math.pi - rest[2])  # straight down, on the same branch as the rest pose
    table, cube = v0, 0.03
    grip = table + cube * 0.65  # jaw tips sit a third of the way down the cube

    pick, place = (piv[0][0] + 0.17, grip), (piv[0][0] + 0.10, grip)
    P = lambda p, h=0.0: rel(three_link(piv[0], ls, (p[0], p[1] + h), down, bend), rest)  # noqa: E731
    zero = [0.0, 0.0, 0.0]
    seq = [(0, zero), (1.0, zero), (2.4, P(pick, 0.06)), (3.1, P(pick)), (3.6, P(pick)), (4.4, P(pick, 0.08)),
           (5.6, P(place, 0.08)), (6.3, P(place)), (6.8, P(place)), (7.6, P(place, 0.06)), (9.0, zero), (10.0, zero)]
    T, lag = 10.0, 0.35  # the follower runs the leader's joint states this much later

    s = min((W - 70) / 2 / (u1 - u0 + 0.12), (BOTTOM - TOP - 50) / (v1 - v0 + 0.04))
    gy = BOTTOM - 34
    css = []
    b = frame(4, "SO-ARM100", "LEROBOT LEADER-FOLLOWER TELEOP · 50+ DEMOS", ("NXTWAVE", "2025"))
    ann = []
    for idx, role in enumerate(("leader", "follower")):
        view = View((0, 0, 1), (0, 1, 0), s, 42 + idx * (W - 68) / 2 - u0 * s, gy + v0 * s)
        delay = START + (lag if role == "follower" else 0)
        chains = {}
        for j, n in enumerate(names):
            css.append(rotation(f"{role[0]}{j}", view.px(J[n]["p"]), [(t, a[j]) for t, a in seq], T, delay))
            chains[n] = [f"{role[0]}{i}" for i in range(j + 1)]
        b.append(ground(view.ox + (u0 - 0.03) * s, view.ox + (u1 + 0.1) * s, gy))
        for k, (link, g) in enumerate(view.outlines(meshes)):
            d = phantom(view.d(g)) if role == "leader" else pen(view.d(g), 0.2 + 1.2 * k / 8)
            b.append(nest(chains.get(link, []), d))
        if role == "follower":
            c = cube * s

            def cube_at(u, v):
                x, y = view.ox + u * s, view.oy - v * s
                return f'<rect x="{x - c / 2:.1f}" y="{y:.1f}" width="{c:.1f}" height="{c:.1f}" fill="{PAPER}" stroke="{INK}" stroke-width=".9"/>'

            b.append(f'<g class="a" style="animation-delay:1.2s"><g class="j ca">{cube_at(pick[0], table + cube)}</g></g>')
            b.append(f'<g class="j cb">{cube_at(place[0], table + cube)}</g>')
            held = cube_at(tip[0], tip[1] + cube * 0.35)  # zero pose: the jaws point down already
            b.append(nest(chains["Wrist_Pitch_Roll"], f'<g class="j ct">{held}</g>'))
            css.append(switch("ca", [(0, 3.35)], T, delay))
            css.append(switch("ct", [(3.35, 6.55)], T, delay))
            css.append(switch("cb", [(6.55, T)], T, delay))
        ann.append(label(view.ox + (u0 + u1) / 2 * s, gy + 22, role.upper()))
    ann.append(f'<path d="M{W / 2 - 12:.1f} {gy - 70:.1f}h24m-5 -3l5 3l-5 3" stroke="{MID}" stroke-width=".8" fill="none"/>')
    ann.append(f'<text x="{W / 2:.1f}" y="{gy - 76:.1f}" class="m" font-size="6.5" fill="{MID}" text-anchor="middle">JOINT STATES</text>')
    b.append(annotations(ann))
    finish("so100", 4, b, "".join(css), "Two SO-ARM100 arms in side elevation: the follower copies the leader's joint states a moment later and moves a cube.")


# ---------------------------------------------------------------- sheet 5: A0509


def a0509(src: Path) -> None:
    meshes, J = load(src, "a0509")
    names = ["link_2", "link_3", "link_5"]
    probe = View((1, 0, 0), (0, 1, 0), 1, 0, 0)
    piv = [probe.uv(J[n]["p"]) for n in names]
    flange = (piv[2][0], piv[2][1] + 0.124)
    ls = (math.dist(piv[0], piv[1]), math.dist(piv[1], piv[2]), 0.124)
    rest = (heading(piv[0], piv[1]), heading(piv[1], piv[2]), heading(piv[2], flange))
    # target poses: flange position (m) and tool direction (from +v, CCW; negative points forward)
    home = ((0.18, 0.70), -math.pi)
    targets = [((0.46, 0.28), -3 * math.pi / 4), ((0.56, 0.58), -math.pi / 2), ((0.34, 0.80), -math.pi / 3), ((0.60, 0.36), -2 * math.pi / 3)]
    P = lambda tgt: rel(three_link(piv[0], ls, tgt[0], tgt[1], -1), rest)  # noqa: E731
    seq, shows, t = [(0.0, P(home)), (0.8, P(home))], [], 0.8
    for tgt in targets:
        shows.append((t + 0.4, t + 2.6))
        seq += [(t + 1.6, P(tgt)), (t + 2.6, P(tgt))]
        t += 2.6
    seq += [(t + 1.6, P(home)), (t + 2.4, P(home))]
    T = t + 2.4

    u0, _, v0, _ = bounds(meshes, probe)
    reach_u, v1 = max(p[0] for p, _ in targets) + 0.12, 0.92
    s = min((W - 110) / (reach_u - u0 + 0.2), (BOTTOM - TOP - 30) / (v1 - v0))
    gy = BOTTOM - 24
    view = View((1, 0, 0), (0, 1, 0), s, (W - (reach_u - u0) * s) / 2 - u0 * s, gy + v0 * s)
    b = frame(5, "DOOSAN A0509", "ISAAC LAB · PPO REACH 4.5 mm · 20/20 GRASPS", ("PERSONAL", "2026"))
    b.append(ground(view.ox + (u0 - 0.1) * s, view.ox + reach_u * s, gy))
    css = [rotation(f"r{j}", view.px(J[n]["p"]), [(tt, a[j]) for tt, a in seq], T, START) for j, n in enumerate(names)]
    for k, ((p, tool), span) in enumerate(zip(targets, shows)):
        x, y = view.ox + p[0] * s, view.oy - p[1] * s
        dx, dy = -math.sin(tool), -math.cos(tool)  # tool direction on screen
        b.append(f'<g class="j g{k}"><circle cx="{x:.1f}" cy="{y:.1f}" r="5" stroke="{INK}" stroke-width=".8"/>'
                 f'<path d="M{x - 8:.1f} {y:.1f}h16M{x:.1f} {y - 8:.1f}v16" stroke="{INK}" stroke-width=".5"/>'
                 f'<path d="M{x - dx * 8:.1f} {y - dy * 8:.1f}L{x - dx * 22:.1f} {y - dy * 22:.1f}" stroke="{MID}" stroke-width=".8" stroke-dasharray="2 1.5"/></g>')
        css.append(switch(f"g{k}", [span], T, START))
    chains = {"link_2": ["r0"], "link_3": ["r0", "r1"], "link_4": ["r0", "r1"], "link_5": ["r0", "r1", "r2"], "link_6": ["r0", "r1", "r2"]}
    for k, (link, g) in enumerate(view.outlines(meshes)):
        b.append(nest(chains.get(link, []), pen(view.d(g), 0.2 + 1.3 * k / 8)))
    b.append(annotations([
        dim_v(view.oy - piv[0][1] * s, gy, view.ox + u0 * s - 22, view.ox + u0 * s - 2, f"{piv[0][1] * 1000:.0f}"),
        label(W / 2 + 60, gy + 16, "SIDE ELEVATION · FLANGE TO SAMPLED TARGETS"),
    ]))
    finish("a0509", 5, b, "".join(css), "Doosan A0509 arm in side elevation, moving its flange to a series of target poses as in the Isaac Lab reach task.")


if __name__ == "__main__":
    src = Path(sys.argv[1])
    for fn in (go2, f1tenth, so100, a0509):
        fn(src)
