"""Dapur Siapa?: the full Short, keyed to the supplied voiceover (words.json).

One cut-away terrace-house interior, open to the front (+z) so the camera can see in.
Kitchen + dining room: x in [-7, 7], z in [-6, 5]; the counter runs along the back wall (z = -6),
the store-room door is on the left wall (x = -7), the front door on the right wall (x = 7).
The bedroom is a second set further along x: x in [12, 22].
Text graphics (HARI 1/2/3, 6:00 PAGI, the fact cards, the options) are overlaid afterwards: see overlay.py.
"""

from math import cos, exp, pi, sin
from pathlib import Path

import numpy as np

from engine.animation import gesture, steps
from engine.camera import Shot
from engine.characters import CharacterSpec, pose
from engine.core import V, ease, eye3, lathe, lerp, normals, roll, rot, roundmesh, tilt, unit
from engine.environments import terrain
from engine.lighting import SUNS
from engine.scene import Scene

# ---------------------------------------------------------------- materials (painted by rumah.glsl)
KWALL, TILE, GRANITE, CABINET = 145, 146, 147, 148
SPICES = (150, 151, 152, 153, 154, 155)
LID, LABEL, SOUP, TUDUNG2, BLANKET, STEEL, CAL, CLOCK, NOTE, GOLD, BWALL, RUG = (
    156, 157, 159, 162, 163, 166, 167, 168, 169, 170, 171, 172)
TUDUNG, FLOOR, WOOD, RED, LEAF, POT = 143, 121, 137, 134, 125, 126
WHITE, DARK, IRON, GLASS, LAMP, BULB, SCREEN = 86, 90, 92, 95, 100, 99, 103
RICE = 158
INK = 3

# ---------------------------------------------------------------- lights (toward the sun, dawn tint, storm)
SUNS["dapur"] = ((0.45, 0.78, 0.55), 0.12, 0.0)
SUNS["malam"] = ((0.35, 0.80, 0.50), 0.0, 0.35)
SUNS["subuh"] = ((0.75, 0.35, 0.50), 0.75, 0.15)
SUNS["studio"] = ((0.40, 0.80, 0.50), 0.05, 0.0)

# ---------------------------------------------------------------- cast
mira = CharacterSpec("Mira", "plain", skin="#efc09a", body="#bfe6d2", clothes="#6fb596", hair="#c7a6e8",
                     hat="#c7a6e8", cheek="#ee8c94", ratio=1.03, band=(1.0, 1.07), expression="smile")
mak = CharacterSpec("Mak", "plain", skin="#d9a27a", body="#c9874c", clothes="#7d3f2a", hair="#7a2335",
                    hat="#7a2335", cheek="#d9776c", ratio=1.12, band=(1.06, 1.14), expression="smile")
amir = CharacterSpec("Amir", "plain", skin="#c99068", body="#9aa4b0", clothes="#3c5f86", hair="#15100c",
                     hat="#15100c", cheek="#cf745f", ratio=1.06, band=(1.03, 1.10), expression="neutral")
CAST = (mira, mak, amir)

WH = 10.0          # wall height of the set
SIT = -0.95       # lower a character this much to sit behind the table
TABLE = V(3.4, 0, 0.3)
TABLE_TOP = 1.3


def sstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def pop(dt, dur=0.35):
    if dt <= 0:
        return 0.0
    x = min(dt / dur, 1.0)
    return x + 0.18 * sin(pi * min(dt / (dur * 1.6), 1.0)) * (1 - min(dt / (dur * 2.2), 1.0))


# ---------------------------------------------------------------- mesh helpers
def solid(m, o, r, h, k, R=eye3, n=24, w=0.02, c=0):
    q = lathe(r, h, n)
    p = q @ R.T + o
    nrm = normals(p)
    m.add(p, k, c, n=nrm, uv=q)
    if w:
        m.add(p + w * nrm, INK, n=nrm)


def blob(m, o, size, k, R=eye3, w=0.02):
    q = roundmesh(16, 10)
    p = (q * np.asarray(size)) @ R.T + o
    nrm = unit(q / np.asarray(size)) @ R.T
    m.add(p, k, n=nrm, uv=q)
    if w:
        m.add(p + w * nrm, INK, n=nrm)


def obox(m, o, size, k, R=eye3, w=0.02, c=0):
    m.box(o, size, k, c, R)
    if w:
        m.box(o, np.asarray(size, float) + 2 * w, INK, 0, R)


def box(m, x0, x1, y0, y1, z0, z1, k, c=0):
    m.box(V((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(x1 - x0, y1 - y0, z1 - z0), k, c)


def disc(m, o, r, k, R=eye3, th=0.03, w=0.015):
    solid(m, o, [0.005, r, r, 0.005], [0, 0, th, th], k, R, w=w)


FACE_Z = tilt(pi / 2)   # turns a lathe's y axis to face +z (checked on stills)


# ---------------------------------------------------------------- the set
def kitchen(m):
    box(m, -7.25, 7.25, -0.02, 0.04, -6.0, 5.5, FLOOR)
    # walls: back, left, right (with a front door gap z 0.8..2.4)
    box(m, -7.25, 7.25, 0, WH, -6.3, -6.0, KWALL)
    box(m, -7.3, -7.0, 0, WH, -6.3, 5.5, KWALL)
    box(m, 7.0, 7.3, 0, WH, -6.3, 0.8, KWALL)
    box(m, 7.0, 7.3, 0, WH, 2.4, 5.5, KWALL)
    box(m, 7.0, 7.3, 3.3, WH, 0.8, 2.4, KWALL)
    box(m, -7.0, 7.0, 0, 0.18, -5.99, -5.95, WHITE)                       # skirting
    # back window (x 3..6, y 1.9..3.7) with a frame
    box(m, 3.0, 6.0, 1.9, 3.7, -6.02, -5.98, GLASS)
    for x0, x1, y0, y1 in ((2.9, 6.1, 1.8, 1.9), (2.9, 6.1, 3.7, 3.8), (2.9, 3.0, 1.8, 3.8), (6.0, 6.1, 1.8, 3.8),
                           (4.47, 4.53, 1.9, 3.7)):
        box(m, x0, x1, y0, y1, -5.98, -5.92, WHITE)
    # counter along the back wall, x -6.8..1.8
    box(m, -6.9, 1.9, 0, 1.45, -6.0, -4.8, CABINET)
    for x in np.arange(-6.9, 1.9, 1.1):
        box(m, x - 0.02, x + 0.02, 0.1, 1.35, -4.8, -4.76, DARK)
    box(m, -7.0, 2.0, 1.45, 1.57, -6.0, -4.7, GRANITE)
    box(m, -7.0, 2.0, 1.57, 2.45, -6.0, -5.97, TILE)                      # backsplash
    # stove x -2.6..-0.8 and sink x 0.4..1.6
    box(m, -2.6, -0.8, 1.57, 1.65, -5.8, -4.9, DARK)
    for x in (-2.15, -1.25):
        disc(m, V(x, 1.65, -5.35), 0.28, IRON, th=0.03, w=0.01)
    box(m, 0.4, 1.6, 1.565, 1.575, -5.7, -4.95, IRON)
    m.rod(V(1.0, 1.57, -5.85), V(1.0, 2.05, -5.85), 0.04, STEEL, 0, 8)
    m.rod(V(1.0, 2.05, -5.85), V(1.0, 2.0, -5.45), 0.04, STEEL, 0, 8)
    # upper shelf (Mira's spice row) on the back wall, x -6.8..-2.9
    box(m, -6.9, -2.8, 2.82, 2.9, -6.0, -5.35, WOOD)
    # Mak's shelf on the left wall
    box(m, -7.0, -6.4, 2.52, 2.6, -1.9, 1.6, WOOD)
    # hook rail
    m.rod(V(-2.0, 3.25, -5.9), V(0.2, 3.25, -5.9), 0.035, STEEL, 0, 8)
    # store-room door frame on the left wall (z -4.4..-2.9)
    box(m, -7.0, -6.95, 3.3, 3.42, -4.5, -2.8, WHITE)
    box(m, -7.03, -6.99, 0, 3.3, -4.4, -2.9, DARK)
    # dining table + lamp
    x, z = TABLE[0], TABLE[2]
    box(m, x - 1.7, x + 1.7, TABLE_TOP - 0.1, TABLE_TOP, z - 0.9, z + 0.9, WOOD)
    for dx in (-1.5, 1.5):
        for dz in (-0.7, 0.7):
            box(m, x + dx - 0.07, x + dx + 0.07, 0, TABLE_TOP - 0.1, z + dz - 0.07, z + dz + 0.07, WOOD)
    m.rod(V(x, 6.5, z), V(x, 3.9, z), 0.02, DARK, 0, 6)
    solid(m, V(x, 3.45, z), [0.12, 0.5, 0.005], [0.45, 0.0, 0.0], WHITE, w=0.015)
    # fridge in the corner, a plant, a rug
    obox(m, V(-6.3, 2.0, 3.0), (1.2, 4.0, 1.3), WHITE, eye3, 0.02)
    m.box(V(-5.68, 2.6, 2.8), V(0.05, 0.8, 0.08), STEEL)
    solid(m, V(6.3, 0, -4.8), [0.3, 0.4, 0.45, 0.005], [0, 0.6, 0.65, 0.65], POT, w=0.02)
    blob(m, V(6.3, 1.4, -4.8), V(0.6, 0.8, 0.6), LEAF)
    box(m, 1.0, 5.8, 0.04, 0.06, -1.6, 2.2, RUG)


def bedroom(m):
    x0, x1 = 12.0, 22.0
    box(m, x0, x1, -0.02, 0.04, -6.0, 5.0, FLOOR)
    box(m, x0 - 0.3, x1 + 0.3, 0, WH, -6.3, -6.0, BWALL)
    box(m, x0 - 0.3, x0, 0, WH, -6.3, 5.0, BWALL)
    box(m, x1, x1 + 0.3, 0, WH, -6.3, 5.0, BWALL)
    box(m, 13.0, 15.0, 2.2, 3.9, -6.02, -5.98, GLASS)
    # bed against the back wall
    box(m, 14.6, 19.6, 0, 0.7, -6.0, -2.4, WOOD)
    box(m, 14.6, 19.6, 0.7, 1.15, -5.95, -2.45, WHITE)
    box(m, 14.6, 19.6, 0, 2.6, -6.0, -5.85, WOOD)
    box(m, 14.55, 19.65, 1.15, 1.25, -4.6, -2.4, BLANKET)
    for x in (15.8, 18.4):
        blob(m, V(x, 1.35, -5.4), V(0.9, 0.22, 0.4), WHITE)
    # side table + lamp, calendar
    box(m, 20.0, 21.2, 0, 1.2, -5.9, -4.8, WOOD)
    solid(m, V(20.6, 1.2, -5.3), [0.12, 0.12, 0.005], [0, 0.5, 0.5], DARK, w=0.012)
    solid(m, V(20.6, 1.7, -5.3), [0.35, 0.22, 0.005], [0, 0.45, 0.45], LAMP, w=0.012)
    box(m, 20.2, 21.6, 2.4, 3.9, -5.99, -5.95, CAL)


def outside(m):
    terrain(m, np.linspace(-40, 60, 51), np.linspace(-50, 50, 51), lambda x, z: 0 * x)


def world(m):
    outside(m)
    kitchen(m)
    bedroom(m)


# ---------------------------------------------------------------- props
JAR_HOME = [V(-6.45 + 0.48 * i, 2.9, -5.65) for i in range(8)]
JAR_MAK = [V(-6.7, 2.6, -1.6 + 0.44 * j) for j in (3, 6, 0, 5, 2, 7, 1, 4)]


def jar_mix(t):
    """0 = Mira's row on the back shelf, 1 = Mak's spots on the left wall, per jar (staggered hops)."""
    if t < 1.0:
        return [0.0] * 8
    if t < 4.54:
        return [sstep(1.0 + 0.22 * i, 1.55 + 0.22 * i, t) for i in range(8)]
    if t < 16.45:
        return [0.0] * 8
    return [sstep(16.45 + 0.17 * i, 16.95 + 0.17 * i, t) for i in range(8)]


def jar(m, p, i):
    solid(m, p, [0.005, 0.16, 0.17, 0.17, 0.15, 0.005], [0, 0, 0.04, 0.36, 0.4, 0.4], SPICES[i % 6], w=0.015)
    solid(m, p + V(0, 0.38, 0), [0.17, 0.18, 0.18, 0.005], [0, 0, 0.1, 0.1], LID, w=0.015)
    solid(m, p + V(0, 0.12, 0), [0.175, 0.175], [0, 0.14], LABEL, w=0)


def jars(m, t):
    for i, u in enumerate(jar_mix(t)):
        p = lerp(JAR_HOME[i], JAR_MAK[i], u) + V(0, 1.2 * sin(pi * u), 0)
        jar(m, p, i)


def kuali(m, p, R=eye3):
    solid(m, p, [0.005, 0.3, 0.48, 0.55, 0.56], [0, 0.03, 0.14, 0.26, 0.27], RED, R, w=0.02)
    m.rod(p + R @ V(0, 0.26, 0.5), p + R @ V(0, 0.32, 0.95), 0.04, DARK, 0, 8)


def periuk(m, p, s=1.0, lid=True, soup=False):
    solid(m, p, s * np.array([0.005, 0.45, 0.47, 0.47, 0.005]), s * np.array([0, 0, 0.05, 0.6, 0.6]), STEEL, w=0.02)
    for d in (-1, 1):
        m.rod(p + V(d * 0.45 * s, 0.5 * s, 0), p + V(d * 0.6 * s, 0.5 * s, 0), 0.05 * s, DARK, 0, 6)
    if lid:
        solid(m, p + V(0, 0.6 * s, 0), s * np.array([0.48, 0.3, 0.08, 0.005]), s * np.array([0, 0.1, 0.16, 0.2]),
              STEEL, w=0.02)
    if soup:
        disc(m, p + V(0, 0.52 * s, 0), 0.44 * s, SOUP, th=0.02, w=0)


def plate(m, p, rice=True):
    solid(m, p, [0.005, 0.22, 0.34, 0.005], [0, 0, 0.05, 0.05], WHITE, w=0.012)
    if rice:
        blob(m, p + V(0, 0.08, 0), V(0.2, 0.09, 0.18), RICE, eye3, 0.01)


def tingkat(m, p, n):
    for j in range(n):
        solid(m, p + V(0, 0.22 * j, 0), [0.005, 0.22, 0.22, 0.005], [0, 0, 0.2, 0.2], STEEL, w=0.015)
    if n >= 3:
        m.rod(p + V(-0.25, 0, 0), p + V(-0.25, 0.85, 0), 0.025, DARK, 0, 6)
        m.rod(p + V(0.25, 0, 0), p + V(0.25, 0.85, 0), 0.025, DARK, 0, 6)
        m.rod(p + V(-0.25, 0.85, 0), p + V(0.25, 0.85, 0), 0.025, DARK, 0, 6)


def bag(m, hand, R, k):
    obox(m, hand + R @ V(0, -0.38, 0), (0.6, 0.55, 0.28), k, R, 0.018)


def phone(m, hand, R, lit=True):
    obox(m, hand + R @ V(0, 0.18, 0.02), (0.2, 0.36, 0.03), DARK, R, 0.012)
    m.box(hand + R @ V(0, 0.18, -0.01), V(0.17, 0.31, 0.02), SCREEN if lit else DARK, 0, R)


def clock(m):
    c = V(4.5, 4.35, -5.96)
    disc(m, c, 0.42, CLOCK, FACE_Z, th=0.06, w=0.02)
    m.rod(c + V(0, 0, 0.08), c + V(0, -0.27, 0.08), 0.025, DARK, 0, 6)     # hour hand on 6
    m.rod(c + V(0, 0, 0.09), c + V(0, 0.34, 0.09), 0.018, DARK, 0, 6)     # minute hand on 12


def neraca(m, t, c):
    """A balance over Amir's head: tips to Mira's side, then Mak's, then wobbles."""
    a = 0.3 * ease(49.2, 49.8, t) * (1 - ease(52.5, 53.0, t)) - 0.3 * ease(52.6, 53.2, t) * (1 - ease(55.5, 55.8, t))
    if t > 55.6:
        a += 0.22 * sin((t - 55.6) * 7) * exp(-(t - 55.6) * 0.6)
    m.rod(c + V(0, -0.5, 0), c, 0.04, GOLD, 0, 8)
    m.ball(c, 0.08, GOLD)
    R = roll(a)
    for d in (-1, 1):
        end = c + R @ V(d * 1.25, 0, 0)
        m.rod(c, end, 0.035, GOLD, 0, 8)
        pan = end + V(0, -0.7, 0)
        for k in range(3):
            ang = k * 2 * pi / 3
            m.rod(end, pan + V(0.3 * cos(ang), 0.02, 0.3 * sin(ang)), 0.008, GOLD, 0, 4)
        solid(m, pan, [0.005, 0.2, 0.34, 0.36], [-0.06, -0.06, 0.0, 0.02], GOLD, w=0.015)


def tudung(m, head, H, k):
    a = np.linspace(0.8, 2 * pi - 0.8, 28)
    e = np.linspace(-0.7, 1.25, 16)
    A, E = np.meshgrid(a, e)
    r = 0.6 + 0.05 * np.clip(-E, 0, None)
    q = np.stack((r * np.cos(E) * np.sin(A), 0.6 * np.sin(E) + 0.02, r * np.cos(E) * np.cos(A)), 2)
    p = q @ H.T + head
    nrm = normals(p)
    if np.mean(np.sum(nrm * (p - head), 2)) < 0:
        p = p[:, ::-1].copy()
        nrm = normals(p)
    m.add(p, k, n=nrm, closed=False)
    m.add(p + 0.02 * nrm, INK, n=nrm, closed=False)
    solid(m, head, [0.6, 0.6, 0.52, 0.32, 0.005], [0.22, 0.36, 0.5, 0.6, 0.63], k, H)
    solid(m, head, [0.36, 0.44, 0.54, 0.63, 0.67, 0.005], [-0.38, -0.58, -0.8, -1.0, -1.12, -1.13], k, H)


def glasses(m, head, H):
    for d in (-1, 1):
        c = head + H @ V(d * 0.2, 0.06, 0.6)
        pts = [c + H @ V(0.12 * cos(a), 0.09 * sin(a), 0) for a in np.linspace(0, 2 * pi, 13)]
        for a, b in zip(pts[:-1], pts[1:]):
            m.rod(a, b, 0.018, DARK, 0, 5)
    m.rod(head + H @ V(-0.08, 0.08, 0.61), head + H @ V(0.08, 0.08, 0.61), 0.018, DARK, 0, 5)


def songkok(m, head, H):
    solid(m, head, [0.005, 0.54, 0.55, 0.54, 0.005], [0.24, 0.24, 0.4, 0.62, 0.62], DARK, H, w=0.015)


def mover(m, t, spec, p0, p1, t0, t1, hands_at, stride=0.8, **kw):
    """Walk from p0 to p1 between t0 and t1 with our own hands (hands_at(o, R) -> [left, right])."""
    d = p1 - p0
    dist = float(np.linalg.norm(d))
    yaw = float(np.arctan2(d[0], d[2]))
    A = rot(yaw)
    u = sstep(t0, t1, t) if t1 > t0 else 1.0
    phase = u * dist / stride
    moving = t0 < t < t1

    def at(j, dd):
        return p0 + A @ V(0.17 * dd, 0, (j + 0.5) * stride)

    o = p0 + d * u
    feet = steps(phase, at) if moving else None
    head, H = pose(m, t, spec, o, yaw, feet=feet, hands=hands_at(o, A), bob=0.07 * sin(phase * pi) ** 2 if moving else 0,
                   **kw)
    return head, H, o, A


# ---------------------------------------------------------------- characters over time
def mira_anim(m, t):
    k = TUDUNG
    if t < 4.54:  # hook: she walks in and freezes
        o, yaw = V(2.6, 0, 1.0), -0.6
        face = "surprised" if t > 2.6 else "smile"
        R = rot(yaw)
        up = ease(2.7, 3.0, t)
        head, H = pose(m, t, mira, o, yaw, id="m0", expression=face, lean=-0.08 * up,
                       hands=[o + R @ lerp(V(-0.5, 1.3, 0.2), V(-0.2, 2.45, 0.55), up),
                              o + R @ lerp(V(0.5, 1.3, 0.2), V(0.2, 2.45, 0.55), up)])
    elif t < 12.02:  # arranging her spice row
        o, yaw = V(-4.4, 0, -3.9), pi - 0.9
        R = rot(yaw)
        reach = max(gesture(t, 5.0, 6.2), gesture(t, 6.6, 7.8), gesture(t, 8.3, 9.3))
        side = 1 if (t < 6.4 or t > 8.1) else -1
        hi = o + R @ V(0.35 * side, 2.85, 0.95)
        lo = o + R @ V(0.5 * side, 1.3, 0.2)
        other = o + R @ V(-0.5 * side, 1.3, 0.2)
        hands = [other, lerp(lo, hi, reach)] if side > 0 else [lerp(lo, hi, reach), other]
        face = "blink" if (t % 3.1) < 0.12 else "smile"
        head, H = pose(m, t, mira, o, yaw, id="m1", expression=face, nod=-0.15, turn=0.2 * sin(t * 0.7), hands=hands)
    elif t < 15.74:  # greets Mak at the door
        o, yaw = V(1.6, 0, 1.4), pi / 2 + 0.15
        R = rot(yaw)
        hands = [o + R @ V(-0.1, 2.0, 0.55), o + R @ V(0.1, 2.0, 0.55)]
        head, H = pose(m, t, mira, o, yaw, id="m2", expression="smile", hands=hands, nod=0.1)
    elif t < 18.34:  # watches her jars hop away
        o, yaw = V(0.8, 0, -0.2), -pi / 2 + 0.6
        R = rot(yaw)
        face = "surprised" if t > 16.5 else "neutral"
        head, H = pose(m, t, mira, o, yaw, id="m3", expression=face, turn=0.3 * ease(16.4, 17.0, t),
                       hands=[o + R @ V(-0.5, 1.3, 0.2), lerp(o + R @ V(0.5, 1.3, 0.2), o + R @ V(0.2, 2.4, 0.55),
                                                              ease(16.6, 17.0, t))])
    elif t < 21.62:  # peeks at the store room
        o, yaw = V(2.4, 0, -0.4), -pi / 2 - 0.3
        R = rot(yaw)
        face = "surprised" if t > 20.3 else "neutral"
        head, H = pose(m, t, mira, o, yaw, id="m4", expression=face, lean=0.15 * ease(20.3, 20.7, t),
                       hands=[o + R @ V(-0.5, 1.3, 0.2), o + R @ V(0.5, 1.3, 0.2)])
    elif t < 29.78:  # serves the asam pedas, then stands by
        o, yaw = V(1.0, 0, 0.3), pi / 2
        R = rot(yaw)
        put = ease(22.4, 22.95, t)
        hold = [lerp(o + R @ V(-0.38, 1.85, 0.7), o + R @ V(-0.38, 1.55, 1.25), put),
                lerp(o + R @ V(0.38, 1.85, 0.7), o + R @ V(0.38, 1.55, 1.25), put)]
        rest = [o + R @ V(-0.1, 1.6, 0.5), o + R @ V(0.1, 1.6, 0.5)]
        hands = hold if t < 23.1 else rest
        face = "smile" if t < 24.6 else "sad"
        head, H = pose(m, t, mira, o, yaw, id="m5", expression=face, nod=0.1 + 0.2 * ease(25.0, 25.5, t), hands=hands)
        if t < 23.0:
            periuk(m, (hold[0] + hold[1]) / 2 + R @ V(0, -0.25, 0.05) if t < 22.95 else V(2.6, TABLE_TOP, 0.3), 0.6,
                   lid=False, soup=True)
    elif 33.26 <= t < 34.62:  # at the sink
        o, yaw = V(0.1, 0, -4.1), pi - 1.1
        R = rot(yaw)
        scrub = 0.12 * sin(t * 12)
        head, H = pose(m, t, mira, o, yaw, id="m6", expression="sad", nod=0.3,
                       hands=[o + R @ V(-0.35 + scrub, 1.65, 0.75), o + R @ V(0.35 - scrub, 1.65, 0.75)])
        plate(m, o + R @ V(0, 1.7, 0.78), rice=False)
    elif 34.62 <= t < 41.66:  # whispers to Amir in the bedroom
        o, yaw = V(18.9, 0, -0.9), -pi / 2 + 0.35
        R = rot(yaw)
        ask = ease(35.2, 35.6, t)
        face = "sad" if t < 38.0 else "sad" if t > 40.3 else "neutral"
        head, H = pose(m, t, mira, o, yaw, id="m7", expression=face, lean=0.12 * ask, nod=0.1,
                       hands=[lerp(o + R @ V(-0.5, 1.3, 0.2), o + R @ V(-0.08, 2.0, 0.55), ask),
                              lerp(o + R @ V(0.5, 1.3, 0.2), o + R @ V(0.08, 2.0, 0.55), ask)])
    elif 48.3 <= t < 62.5:  # the line-up for the facts and the question
        o, yaw = V(-1.55, 0, -1.2), 0.3
        R = rot(yaw)
        face = "sad" if 58.3 < t < 59.7 else "neutral" if t < 57.4 else "smile"
        head, H = pose(m, t, mira, o, yaw, id="m8", expression=face, turn=0.25 * gesture(t, 49.2, 52.0),
                       hands=[o + R @ V(-0.5, 1.3, 0.2), o + R @ V(0.5, 1.3, 0.2)])
    elif t >= 62.5:  # what would you do?
        o, yaw = V(-0.6, 0, 0.4), 0.0
        R = rot(yaw)
        shrug = gesture(t, 63.7, 65.2)
        head, H = pose(m, t, mira, o, yaw, id="m9", expression="determined" if t < 63.7 else "neutral",
                       hands=[lerp(o + R @ V(-0.5, 1.3, 0.2), o + R @ V(-0.95, 2.1, 0.45), shrug),
                              lerp(o + R @ V(0.5, 1.3, 0.2), o + R @ V(0.95, 2.1, 0.45), shrug)])
    else:
        return
    tudung(m, head, H, k)


def mak_anim(m, t):
    k = TUDUNG2
    if t < 4.54:  # hook: Mak at the stove, her big pot steaming
        o, yaw = V(-1.7, 0, -4.0), pi - 0.5
        R = rot(yaw)
        stir = 0.15 * sin(t * 5)
        head, H = pose(m, t, mak, o, yaw, id="k0", expression="smile", nod=0.25,
                       hands=[o + R @ V(-0.5, 1.4, 0.3), o + R @ V(0.2 + stir, 2.3, 0.9 + stir)])
    elif 12.02 <= t < 15.74:  # arrives with a big pot
        def hands(o, A):
            return [o + A @ V(-0.42, 1.75, 0.6), o + A @ V(0.42, 1.75, 0.6)]
        head, H, o, A = mover(m, t, mak, V(9.6, 0, 1.6), V(4.6, 0, 1.6), 12.3, 15.0, hands, id="k1", expression="smile")
        periuk(m, o + A @ V(0, 1.45, 0.75), 0.8)
    elif 15.74 <= t < 18.34:  # tells the jars where to go
        o, yaw = V(-3.0, 0, -1.4), -pi / 2 + 0.35
        R = rot(yaw)
        point = gesture(t, 16.3, 18.2)
        head, H = pose(m, t, mak, o, yaw, id="k2", expression="determined", turn=-0.2 * point,
                       hands=[o + R @ V(-0.5, 1.4, 0.2), lerp(o + R @ V(0.5, 1.4, 0.2), o + R @ V(0.5, 2.9, 1.0), point)])
    elif 18.34 <= t < 21.62:  # takes the red kuali to the store room
        def hands(o, A):
            return [o + A @ V(-0.5, 1.4, 0.2), o + A @ V(0.45, 2.0, 0.65)]
        if t < 19.3:
            o, yaw = V(-0.9, 0, -4.0), pi
            R = rot(yaw)
            lift = ease(19.0, 19.3, t)
            hand = lerp(o + R @ V(0.4, 1.4, 0.2), V(-0.9, 3.2, -5.6), ease(18.5, 18.9, t) * (1 - lift)) if t < 19.0 \
                else lerp(V(-0.9, 3.2, -5.6), o + R @ V(0.45, 2.0, 0.65), lift)
            head, H = pose(m, t, mak, o, yaw, id="k3", expression="smile", nod=-0.2 * (1 - lift),
                           hands=[o + R @ V(-0.5, 1.4, 0.2), hand])
            if t >= 18.9:
                kuali(m, hand + V(0, -0.2, 0.1), rot(pi / 2) @ FACE_Z)
        else:
            head, H, o, A = mover(m, t, mak, V(-0.9, 0, -3.6), V(-5.6, 0, -3.6), 19.3, 20.4, hands, id="k3",
                                  expression="smile")
            if t < 20.76:
                kuali(m, o + A @ V(0.45, 1.8, 0.75), rot(pi / 2) @ FACE_Z)
    elif 21.62 <= t < 29.78:  # dinner: tastes one spoon
        o, yaw = V(5.75, SIT, 0.3), -pi / 2
        R = rot(yaw)
        taste = gesture(t, 23.6, 24.4)
        spoon = lerp(o + R @ V(0.35, 2.3, 0.9), o + R @ V(0.12, 2.75, 0.55), taste)
        face = "squint" if 24.6 < t < 27.4 else "neutral"
        head, H = pose(m, t, mak, o, yaw, id="k4", expression=face, nod=-0.1 * taste,
                       turn=-0.25 * ease(25.9, 26.3, t) * (1 - ease(27.3, 27.7, t)),
                       hands=[o + R @ V(-0.4, 2.25, 0.8), spoon])
        m.rod(spoon, spoon + R @ V(-0.05, -0.05, 0.3), 0.025, STEEL, 0, 6)
        plate(m, o + R @ V(0, TABLE_TOP - SIT, 1.0))
    elif 29.78 <= t < 31.62:  # cooks for everyone
        o, yaw = V(-2.6, 0, -4.2), pi - 1.1
        R = rot(yaw)
        stir = 0.15 * sin(t * 5)
        head, H = pose(m, t, mak, o, yaw, id="k5", expression="smile", nod=0.2,
                       hands=[o + R @ V(-0.5, 1.4, 0.3), o + R @ V(0.15 + stir, 2.3, 0.9 + stir)])
    elif 41.66 <= t < 48.3:  # six in the morning: packs a bekal for Mira
        o, yaw = V(3.4, SIT, -1.25), 0.0
        R = rot(yaw)
        put = max(gesture(t, 44.9, 45.3), gesture(t, 45.25, 45.6), gesture(t, 45.55, 45.9))
        note = ease(45.9, 46.3, t)
        face = "smile" if t > 46.6 else "blink" if (t % 2.7) < 0.12 else "neutral"
        hand = lerp(o + R @ V(0.4, 2.2, 0.8), o + R @ V(-0.9, 2.3, 1.1), put)
        hand = lerp(hand, o + R @ V(-0.3, 2.25, 1.5), note)
        heart = ease(46.7, 47.1, t)
        head, H = pose(m, t, mak, o, yaw, id="k6", expression=face, nod=0.25 * (1 - heart),
                       hands=[lerp(o + R @ V(-0.45, 2.25, 0.8), o + R @ V(-0.1, 2.05, 0.6), heart), hand])
    elif 48.3 <= t < 62.5:
        o, yaw = V(1.55, 0, -1.2), -0.3
        R = rot(yaw)
        face = "squint" if 59.6 < t < 61.0 else "neutral" if t < 57.4 else "smile"
        head, H = pose(m, t, mak, o, yaw, id="k7", expression=face, turn=-0.25 * gesture(t, 52.6, 55.2),
                       hands=[o + R @ V(-0.5, 1.4, 0.2), o + R @ V(0.5, 1.4, 0.2)])
    else:
        return
    tudung(m, head, H, k)
    glasses(m, head, H)


def amir_anim(m, t):
    hat = False
    if 12.02 <= t < 15.74:  # carries Mak's bags in
        def hands(o, A):
            return [o + A @ V(-0.55, 1.55, 0.1), o + A @ V(0.55, 1.55, 0.1)]
        head, H, o, A = mover(m, t, amir, V(11.4, 0, 1.6), V(6.2, 0, 1.6), 12.7, 15.5, hands, id="a0",
                              expression="neutral")
        bag(m, o + A @ V(-0.55, 1.55, 0.1), A, RED)
        bag(m, o + A @ V(0.55, 1.55, 0.1), A, DARK)
    elif 21.62 <= t < 29.78:  # dinner, head down
        o, yaw = V(3.4, SIT, -1.25), 0.0
        R = rot(yaw)
        down = ease(27.3, 27.8, t)
        bite = gesture(t % 1.3, 0.2, 0.9) * down
        hand = lerp(o + R @ V(0.4, 2.25, 0.85), o + R @ V(0.12, 2.6, 0.55), bite)
        head, H = pose(m, t, amir, o, yaw, id="a1", expression="blink" if (t % 3.3) < 0.12 else "neutral",
                       nod=0.1 + 0.45 * down, turn=0.3 * ease(24.6, 25.0, t) * (1 - down),
                       hands=[o + R @ V(-0.4, 2.25, 0.85), hand])
        plate(m, o + R @ V(0, TABLE_TOP - SIT, 1.05))
        hat = True
    elif 31.62 <= t < 33.26:  # second helping
        o, yaw = V(3.4, SIT, -1.25), 0.0
        R = rot(yaw)
        scoop = max(gesture(t, 31.8, 32.3), gesture(t, 32.35, 32.85))
        hand = lerp(o + R @ V(0.4, 2.25, 0.85), o + R @ V(-0.3, 2.45, 1.6), scoop)
        head, H = pose(m, t, amir, o, yaw, id="a2", expression="smile", nod=0.15,
                       hands=[o + R @ V(-0.4, 2.25, 0.85), hand])
        m.rod(hand, hand + R @ V(-0.1, -0.1, 0.35), 0.04, WHITE, 0, 6)
        plate(m, o + R @ V(0, TABLE_TOP - SIT, 1.05))
        blob(m, o + R @ V(0, TABLE_TOP - SIT + 0.1, 1.05), V(0.22, 0.08 + 0.08 * ease(32.0, 32.9, t), 0.2), RICE, eye3, 0.01)
        hat = True
    elif 34.62 <= t < 41.66:  # on the bed with his phone
        o, yaw = V(17.0, -0.15, -2.0), 0.0
        R = rot(yaw)
        shrug = gesture(t, 38.4, 39.6) + gesture(t, 40.3, 41.4)
        ph = lerp(o + R @ V(0.3, 2.2, 0.6), o + R @ V(0.6, 2.35, 0.55), shrug)
        head, H = pose(m, t, amir, o, yaw, id="a3", expression="neutral", nod=0.3 * (1 - shrug),
                       turn=0.5 * ease(36.0, 36.5, t) * (1 - ease(41.0, 41.4, t)),
                       hands=[lerp(o + R @ V(-0.3, 2.2, 0.6), o + R @ V(-0.75, 2.3, 0.5), shrug), ph])
        phone(m, ph, R @ rot(pi) @ tilt(0.4))
    elif 48.3 <= t < 62.5:  # between his wife and his mother
        o, yaw = V(0.0, 0, -2.0), 0.0
        R = rot(yaw)
        look = 0.5 * ease(49.2, 49.7, t) * (1 - ease(52.4, 52.8, t)) - 0.5 * ease(52.6, 53.1, t) * (1 - ease(55.4, 55.8, t))
        face = "surprised" if 60.9 < t < 62.5 else "neutral" if t < 55.6 else "sad"
        head, H = pose(m, t, amir, o, yaw, id="a4", expression=face, turn=look,
                       hands=[o + R @ V(-0.5, 1.3, 0.2), o + R @ V(0.5, 1.3, 0.2)])
        neraca(m, t, V(0.0, 4.55, -2.0))
    else:
        return
    if hat:
        songkok(m, head, H)


# ---------------------------------------------------------------- per-frame scene
def animate(m, t):
    jars(m, t)
    # Mira's red kuali on its hook (gone in the hook and after it goes to the store room)
    if 4.54 <= t < 18.9:
        kuali(m, V(-0.9, 2.55, -5.72), FACE_Z)
    # store-room door: opens for Mak, slams shut on "stor."
    ang = 1.3 * ease(20.0, 20.4, t) * (1 - ease(20.95, 21.2, t))
    hinge = V(-6.97, 0, -2.9)
    R = rot(-ang)
    obox(m, hinge + R @ V(0, 1.65, -0.75), (0.08, 3.3, 1.5), WOOD, R, 0.02)
    # front door: open while Mak arrives
    ang = -1.4 if 12.02 <= t < 15.74 else 0.0
    hinge = V(7.0, 0, 2.4)
    R = rot(ang)
    obox(m, hinge + R @ V(0.04, 1.65, -0.8), (0.08, 3.3, 1.6), WOOD, R, 0.02)
    # the big pot: on the stove in the hook and from day two
    if t < 4.54 or 15.74 <= t < 48.3:
        periuk(m, V(-1.7, 1.65, -5.35), 0.8)
    if t < 4.54 or 29.78 <= t < 31.62:
        m.air.powder(V(-1.7, 2.3, -5.3), (t * 0.8) % 1, 0.9)
        m.air.powder(V(-1.6, 2.3, -5.4), (t * 0.8 + 0.5) % 1, 0.8)
    # dinner table
    if 21.62 <= t < 29.78 and t >= 22.95:
        periuk(m, V(2.6, TABLE_TOP, 0.3), 0.6, lid=False, soup=True)
        m.air.powder(V(2.6, TABLE_TOP + 0.5, 0.3), (t * 0.6) % 1, 0.4)
    if 31.62 <= t < 33.26:
        periuk(m, V(3.0, TABLE_TOP, 0.6), 0.55)
    # Mira's plate pile at the sink
    if 33.26 <= t < 34.62:
        for j in range(7):
            plate(m, V(-0.4 + 0.03 * sin(j), 1.57 + 0.06 * j, -5.35), rice=False)
    # lamp over the table at dinner and at dawn
    if 21.62 <= t < 34.0:
        solid(m, V(TABLE[0], 3.43, TABLE[2]), [0.005, 0.3, 0.005], [0.0, 0.0, 0.01], BULB, w=0)
    # dawn: clock, tingkat, note
    clock(m)
    if 41.66 <= t < 48.3:
        n = sum(t > a for a in (45.07, 45.4, 45.7))
        if n:
            tingkat(m, V(2.4, TABLE_TOP, -0.2), n)
        if t > 46.2:
            box(m, 2.9, 3.4, TABLE_TOP, TABLE_TOP + 0.02, 0.2, 0.55, NOTE)
    # bedroom lamp glow
    if 34.62 <= t < 41.66:
        m.air.emit(V(20.6, 1.95, -5.3), 1.2, 0.25, 2, 0.3)
    mira_anim(m, t)
    mak_anim(m, t)
    amir_anim(m, t)


# ---------------------------------------------------------------- cameras (time = voiceover time)
def S(name, start, keys, light="dapur", **kw):
    kw.setdefault("shadow", ((0, 0, -1), 18))
    kw.setdefault("sd", 0.3)
    return Shot(name, start, keys, light=light, **kw)


BED = ((17, 0, -2), 16)
shots = [
    S("hook", 0, [(-0.2, (2.6, 3.7, 3.6), (-2.8, 2.6, -3.6), 58), (2.9, (2.0, 3.6, 3.0), (-2.8, 2.6, -3.6), 56)]),
    S("hookmira", 2.77, [(2.6, (-0.2, 3.0, 4.6), (2.4, 2.7, 0.9), 48), (4.7, (0.0, 3.0, 4.3), (2.5, 2.7, 0.9), 46)]),
    S("susun", 4.54, [(4.4, (-0.6, 3.0, -2.2), (-4.6, 2.6, -4.8), 50), (9.4, (-0.9, 3.0, -2.6), (-4.6, 2.7, -4.8), 46)]),
    S("label", 9.34, [(9.2, (-1.4, 3.4, -4.2), (-5.2, 3.0, -5.7), 40), (12.15, (-1.6, 3.4, -4.5), (-5.0, 3.0, -5.7), 38)]),
    S("hari1", 12.02, [(11.9, (0.4, 3.1, 5.6), (5.6, 2.4, 1.4), 50), (15.9, (1.0, 3.1, 5.2), (5.2, 2.4, 1.4), 48)]),
    S("hari2", 15.74, [(15.6, (4.6, 3.4, 4.4), (-4.0, 2.6, -2.2), 52), (18.5, (4.2, 3.3, 4.0), (-4.2, 2.6, -2.2), 50)]),
    S("hari3", 18.34, [(18.2, (2.0, 3.3, 3.6), (-3.2, 2.4, -3.4), 54), (21.8, (1.4, 3.2, 3.4), (-3.8, 2.4, -3.2), 52)]),
    S("makan", 21.62, [(21.5, (1.6, 3.8, 7.0), (2.6, 2.0, 0.0), 56), (23.6, (1.7, 3.7, 6.6), (2.6, 2.0, 0.0), 54)]),
    S("masam", 23.46, [(23.3, (2.3, 2.8, 2.5), (5.75, 1.95, 0.3), 46), (27.6, (2.6, 2.8, 2.2), (5.75, 1.95, 0.3), 42)]),
    S("amir", 27.42, [(27.3, (3.4, 2.5, 2.8), (3.4, 1.75, -1.25), 42), (29.9, (3.4, 2.4, 2.0), (3.4, 1.7, -1.25), 38)]),
    S("masak", 29.78, [(29.65, (1.4, 2.9, -1.6), (-2.2, 2.3, -4.6), 48), (31.75, (1.1, 2.9, -1.8), (-2.2, 2.3, -4.6), 46)]),
    S("nasi", 31.62, [(31.5, (3.4, 2.6, 2.4), (3.4, 1.8, -0.8), 44), (33.4, (3.4, 2.5, 2.1), (3.4, 1.8, -0.8), 42)]),
    S("pinggan", 33.26, [(33.1, (4.4, 2.9, -1.6), (0.8, 2.1, -4.8), 46), (34.75, (4.2, 2.9, -1.8), (0.8, 2.1, -4.8), 44)]),
    S("bilik", 34.62, [(34.5, (18.0, 3.1, 4.4), (18.0, 2.2, -1.6), 50), (41.8, (18.0, 3.0, 3.6), (18.0, 2.2, -1.6), 46)],
      light="malam", shadow=BED),
    S("jam", 41.66, [(41.5, (4.5, 3.6, -2.6), (4.5, 4.0, -6.0), 46), (44.3, (4.5, 3.9, -3.6), (4.5, 4.2, -6.0), 40)],
      light="subuh"),
    S("bekal", 44.2, [(44.05, (3.4, 2.7, 3.4), (3.4, 1.9, -0.5), 44), (48.45, (3.4, 2.55, 2.6), (3.4, 1.9, -0.6), 40)],
      light="subuh"),
    S("fakta", 48.3, [(48.15, (0.0, 3.3, 7.4), (0.0, 2.8, -1.8), 48), (57.6, (0.0, 3.2, 6.0), (0.0, 2.9, -1.8), 46)],
      light="studio"),
    S("s_mira", 58.38, [(58.25, (-0.6, 2.9, 2.2), (-1.55, 2.6, -1.2), 40), (59.85, (-0.7, 2.9, 1.9), (-1.55, 2.6, -1.2), 38)],
      light="studio"),
    S("s_mak", 59.7, [(59.55, (0.6, 2.9, 2.2), (1.55, 2.6, -1.2), 40), (61.1, (0.7, 2.9, 1.9), (1.55, 2.6, -1.2), 38)],
      light="studio"),
    S("s_amir", 60.98, [(60.85, (0.0, 3.0, 2.2), (0.0, 2.8, -2.0), 42), (62.65, (0.0, 3.0, 1.7), (0.0, 2.8, -2.0), 40)],
      light="studio"),
    S("akhir", 62.5, [(62.35, (-0.6, 3.0, 5.0), (-0.6, 2.6, 0.4), 44), (66.2, (-0.6, 2.95, 4.2), (-0.6, 2.65, 0.4), 40)]),
]

cues = (
    [(0.1, "pass")] + [(1.3 + 0.22 * i, "click") for i in range(0, 8, 2)] + [(2.75, "thump")]
    + [(5.6, "click"), (7.2, "click"), (8.8, "click"), (9.34, "chime"), (10.48, "chime")]
    + [(12.02, "pass")] + [(12.3 + j / 2.3 * 1.25, "step") for j in range(6)]
    + [(15.74, "pass")] + [(16.6 + 0.17 * i, "click") for i in range(0, 8, 2)]
    + [(18.34, "pass"), (19.1, "click"), (21.15, "thump")]
    + [(21.62, "wind"), (22.95, "click"), (24.78, "crack"), (27.42, "rumble")]
    + [(29.78, "wind"), (32.0, "click"), (32.6, "click"), (33.3, "click")]
    + [(34.62, "wind"), (38.4, "pass")]
    + [(41.66, "chime"), (45.1, "click"), (45.4, "click"), (45.7, "click"), (46.78, "chime")]
    + [(48.3, "pass"), (49.2, "chime"), (52.58, "chime"), (55.64, "thump")]
    + [(58.38, "click"), (59.7, "click"), (60.98, "click"), (62.5, "thump"), (64.3, "chime")]
)

scene = Scene(
    length=66.0,
    shots=shots,
    world=world,
    animate=animate,
    cast=CAST,
    cues=sorted(cues),
    shader=Path(__file__).with_name("rumah.glsl").read_text(encoding="utf-8"),
)
