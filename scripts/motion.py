"""Planar pick-and-place for the A0509 on sheet 1, solved on the real link geometry.

The shoulder, elbow and wrist-pitch joints (link_2, link_3, link_5) all turn about
the side elevation's depth axis, so in that view the arm is a planar 3R chain:
j2 -> j3 = 409 mm, j3 -> j5 = 367 mm, j5 -> tool tip = 124 mm flange + TOOL.
Angles here are world rotations about +z (counter-clockwise, y up), measured from
the zero pose where the arm points straight up.
"""

from __future__ import annotations

import math

TOOL = 0.06  # schematic vacuum tool: adapter + cup
BOX_W, BOX_H = 0.12, 0.09
DECK = 0.354
FRONT_X, REAR_X = 0.36, 0.11  # two deck slots, both ahead of the pedestal
TOOL_DOWN = -math.pi  # keep one branch so interpolation never flips the wrist


def ik(j2, l1, l2, l3, tip, elbow=-1):
    """Joint angles (phi2, phi3, phi5) that put the tool tip at `tip`, pointing down.

    `elbow` fixes the sign of phi3, so every pose sits on one branch and moves
    between poses never swing the arm through vertical.
    """
    wx, wy = tip[0], tip[1] + l3
    dx, dy = wx - j2[0], wy - j2[1]
    d = math.hypot(dx, dy)
    c = (d * d - l1 * l1 - l2 * l2) / (2 * l1 * l2)
    if abs(c) > 1:
        raise ValueError(f"unreachable {tip}")
    e = elbow * math.acos(c)
    base = math.atan2(-dx, dy)  # direction angle from +y, CCW: dir = (-sin a, cos a)
    a1 = base - math.atan2(l2 * math.sin(e), l1 + l2 * math.cos(e))
    a2 = a1 + e
    return a1, e, TOOL_DOWN - a2


def fk(j2, l1, l2, l3, phis):
    a1 = phis[0]
    a2 = a1 + phis[1]
    a3 = a2 + phis[2]
    p3 = (j2[0] - l1 * math.sin(a1), j2[1] + l1 * math.cos(a1))
    p5 = (p3[0] - l2 * math.sin(a2), p3[1] + l2 * math.cos(a2))
    tip = (p5[0] - l3 * math.sin(a3), p5[1] + l3 * math.cos(a3))
    return p3, p5, tip


def plan(j2, l1, l2, l3):
    """Keyframes: (time s, name, (phi2, phi3, phi5), carrying box: None|'front'|'rear')."""
    top = DECK + BOX_H
    up = 0.16
    P = lambda x, h: ik(j2, l1, l2, l3, (x, top + h))  # noqa: E731
    home = ik(j2, l1, l2, l3, (0.02, 0.86))
    seq = [
        (0.0, home), (1.2, home),
        (2.6, P(FRONT_X, up)), (3.4, P(FRONT_X, 0)), (3.9, P(FRONT_X, 0)),  # pick front
        (4.8, P(FRONT_X, up)), (6.6, P(REAR_X, up)), (7.4, P(REAR_X, 0)), (7.9, P(REAR_X, 0)),  # place rear
        (8.8, P(REAR_X, up)), (10.0, home), (11.2, home),
        (12.6, P(REAR_X, up)), (13.4, P(REAR_X, 0)), (13.9, P(REAR_X, 0)),  # pick rear
        (14.8, P(REAR_X, up)), (16.6, P(FRONT_X, up)), (17.4, P(FRONT_X, 0)), (17.9, P(FRONT_X, 0)),  # place front
        (18.8, P(FRONT_X, up)), (20.0, home),
    ]
    T = seq[-1][0]
    # box state between keyframes: on the front deck, in the tool, or on the rear deck
    carry = [(0.0, "front"), (3.9, "tool"), (7.9, "rear"), (13.9, "tool"), (17.9, "front")]
    return seq, carry, T
