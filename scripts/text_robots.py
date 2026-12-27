"""Robots drawn in text characters, shaded from their real meshes.

    python scripts/text_robots.py <geometry-dir>

<geometry-dir> is the output of export_geometry.mjs. Writes the trotting Go2
and the turning mobile manipulator to assets/. Every character is the mean Lambert shade of a depth-buffered render
over that character's cell; parts at different depths are separated by a blank.
"""

from __future__ import annotations

import json
import math
import os
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")  # the pool already uses every core
import numpy as np  # noqa: E402

from drawing import INK, PAPER
from lib import esc, svg, write

RAMP = ".-:;~!=+/lt1ZXdO8Q$W@"  # by measured ink coverage in JetBrains Mono
LIGHT = np.array([-0.417, 0.695, 0.586])
SX = 3  # depth-buffer samples across one character

TROT_FRAMES, TROT_CYCLE = 16, 0.96  # one trot cycle, seconds
TURN_FRAMES, TURN_CYCLE = 48, 7.2  # one full turn, seconds
STRIDE, LIFT, FOOT_Y = 0.05, 0.055, 0.0034  # metres; FOOT_Y is the foot centre at the zero pose
GAIT = {"FL": 0.0, "RR": 0.0, "FR": 0.5, "RL": 0.5}

SURVEY = {"link_2": 0.35, "link_3": 1.35, "link_5": 1.2}  # joint angles, radians about -z
ARM = ["link_1", "link_2", "link_3", "link_4", "link_5", "link_6"]


def load(src: Path, name: str):
    data = json.loads((src / f"{name}.json").read_text())
    meshes = [(m["link"], np.array(m["tris"], float).reshape(-1, 3, 3)) for m in data["meshes"]]
    return meshes, {k: np.array(v["p"], float) for k, v in data["joints"].items()}


def turn(points, pivot, angle: float):
    """Rotate about +z through `pivot`."""
    c, s = math.cos(angle), math.sin(angle)
    return (points - pivot) @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + pivot


def trot(meshes, joints, t: float):
    """Go2 trotting on the spot at `t` cycles: two-link IK in each leg's plane."""
    moves = {}
    for leg, offset in GAIT.items():
        hip, knee = joints[f"{leg}_thigh"], joints[f"{leg}_calf"]
        foot = np.array([hip[0], FOOT_Y, knee[2]])
        ph = (t + offset) % 1
        if ph < 0.5:  # stance: the ground carries the foot back
            step = (STRIDE * (1 - 4 * ph), 0)
        else:
            u = math.pi * (ph - 0.5) * 2
            step = (-STRIDE * math.cos(u), LIFT * math.sin(u))
        l1, l2 = math.dist(hip[:2], knee[:2]), math.dist(knee[:2], foot[:2])
        dx, dy = foot[0] + step[0] - hip[0], foot[1] + step[1] - hip[1]
        d = min(math.hypot(dx, dy), l1 + l2 - 1e-4)
        a = math.atan2(dy, dx) - math.acos((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))
        moved = np.array([hip[0] + l1 * math.cos(a), hip[1] + l1 * math.sin(a), knee[2]])
        calf = math.atan2(hip[1] + dy - moved[1], hip[0] + dx - moved[0]) - math.atan2(*(foot - knee)[1::-1])
        moves[f"{leg}_thigh"] = (hip, a - math.atan2(*(knee - hip)[1::-1]), 0)
        moves[f"{leg}_calf"] = (knee, calf, moved - knee)
    parts = []
    for link, tris in meshes:
        if link in moves:
            pivot, angle, shift = moves[link]
            tris = turn(tris, pivot, angle) + shift
        parts.append(tris)
    return np.concatenate(parts)


def survey(meshes, joints):
    """Mobile manipulator with its arm reaching out over the deck."""
    parts = []
    for link, tris in meshes:
        if link in ARM:
            for j in reversed(ARM[: ARM.index(link) + 1]):
                if j in SURVEY:
                    tris = turn(tris, joints[j], -SURVEY[j])
        parts.append(tris)
    return np.concatenate(parts)


def rotate_view(tris, yaw: float, pitch: float):
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    return tris @ np.array([[cy, 0, -sy], [-sp * sy, cp, -sp * cy], [cp * sy, sp, cp * cy]]).T


def tone(tris, box, cols: int, aspect: float, gap: float):
    """Mean shade per character cell, NaN where blank. `tris` are in view space, `box` is (x0, x1, y0, y1)."""
    x0, x1, y0, y1 = box
    w, step = cols * SX, round(SX / aspect)
    s = (w - 1) / (x1 - x0)
    rows = math.ceil(((y1 - y0) * s + 1) / step)
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    size = np.linalg.norm(n, axis=1)
    tris, n = tris[size > 1e-14], n[size > 1e-14] / size[size > 1e-14][:, None]
    shade = np.clip((n * np.where(n[:, 2:] < 0, -1, 1)) @ LIGHT, 0, 1)
    depth, lit = np.full((rows * step, w), -np.inf), np.zeros((rows * step, w))
    X, Y, Z = (tris[:, :, 0] - x0) * s, (y1 - tris[:, :, 1]) * s, tris[:, :, 2]
    # Most mesh triangles are smaller than one sample and cover none; drop them before the loop.
    hits = (np.ceil(X.min(1)) <= X.max(1)) & (np.ceil(Y.min(1)) <= Y.max(1))
    for x, y, z, c in zip(X[hits], Y[hits], Z[hits], shade[hits]):
        area = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(area) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(max(0, int(x.min())), min(int(x.max()) + 2, w)), np.arange(max(0, int(y.min())), min(int(y.max()) + 2, rows * step)))
        a = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / area
        b = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / area
        zz = a * z[0] + b * z[1] + (1 - a - b) * z[2]
        hit = (a >= -0.01) & (b >= -0.01) & (a + b <= 1.01) & (zz > depth[gy, gx])
        depth[gy[hit], gx[hit]], lit[gy[hit], gx[hit]] = zz[hit], c

    cells = lambda m: m.reshape(rows, step, cols, SX).swapaxes(1, 2).reshape(rows, cols, -1)  # noqa: E731
    d, v = cells(depth), cells(lit)
    solid = np.isfinite(d).mean(2) >= 0.3
    near = np.where(solid, d.max(2), -np.inf)
    own = d > near[..., None] - gap
    out = np.where(solid, (v * own).sum(2) / np.maximum(own.sum(2), 1), np.nan)
    wide = np.pad(near, ((0, 0), (1, 1)), constant_values=-np.inf)
    behind = np.maximum(wide[:, :-2], wide[:, 2:]) > near + gap
    out[behind] = np.nan
    return out


def lines(v, lo: float, hi: float, invert: bool = False) -> list[str]:
    v = np.clip((v - lo) / (hi - lo), 0, 1)
    if invert:
        v = 1 - v
    return ["".join(" " if np.isnan(q) else RAMP[min(len(RAMP) - 1, int(q * len(RAMP)))] for q in row).rstrip() for row in v]


def animate(name: str, frames, cycle: float, title: str) -> None:
    """All frames stacked; CSS shows one at a time. Ink on paper, so shadow is the dense end of the ramp."""
    size, adv, lead, pad = 12, 7.2, 14.4, 40
    lo, hi = np.nanpercentile(np.stack(frames), [3, 97])
    body = []
    for k, frame in enumerate(frames):
        rows = [
            f'<text x="{pad + (len(r) - len(r.lstrip())) * adv:.1f}" y="{pad + size + i * lead:.1f}">{esc(r.lstrip())}</text>'
            for i, r in enumerate(lines(frame, lo, hi, invert=True))
            if r
        ]
        body.append(f'<g class="m f" style="animation-delay:{k * cycle / len(frames):.3f}s">{"".join(rows)}</g>')
    css = (
        f".f{{font-size:{size}px;fill:{INK};visibility:hidden;animation:f {cycle}s step-end infinite}}"
        ".f text{white-space:pre}"
        f"@keyframes f{{0%{{visibility:visible}}{100 / len(frames):.3f}%{{visibility:hidden}}}}"
        "@media (prefers-reduced-motion:reduce){.f{animation:none}.f:first-of-type{visibility:visible}}"
    )
    r, c = frames[0].shape
    w, h = round(c * adv + 2 * pad), round(r * lead + 2 * pad)
    body.insert(0, f'<rect width="{w}" height="{h}" rx="12" fill="{PAPER}"/>')
    write(name, svg(w, h, "".join(body), css, title))


def bounds(views):
    p = np.concatenate([v.reshape(-1, 3) for v in views])
    return p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()


def main(src: Path) -> None:
    go2, arm = load(src, "go2"), survey(*load(src, "links"))
    trots = [rotate_view(trot(*go2, (k + 0.5) / TROT_FRAMES), -0.45, 0.2) for k in range(TROT_FRAMES)]
    turns = [rotate_view(arm, -0.6 + math.tau * k / TURN_FRAMES, 0.22) for k in range(TURN_FRAMES)]
    jobs = [(v, bounds(trots), 128, 0.5, 0.06) for v in trots] + [(v, bounds(turns), 112, 0.5, 0.1) for v in turns]
    with Pool(12) as pool:
        frames = pool.starmap(tone, jobs, chunksize=1)
    animate("go2-text.svg", frames[:TROT_FRAMES], TROT_CYCLE, "Unitree Go2 trotting, drawn in text characters")
    animate("manipulator-text.svg", frames[TROT_FRAMES:], TURN_CYCLE, "Mobile manipulator turning, drawn in text characters")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
