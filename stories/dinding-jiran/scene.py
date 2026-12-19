"""Dinding Jiran: the full Short, keyed to the supplied voiceover (words.json).

The row of terrace houses runs along x. Kak Ros owns x in [-9, 0], the new neighbour x in [0, 9].
Front gardens face +z (street at z > 16.5), back yards face -z (back lane at z < -18.5).
The new wall stands on the boundary, x in [0, 0.45], z in [-17.5, -8], up to two storeys (8.8).
Text graphics (HARI 1/2/3, the message, the fact cards, the options) are overlaid afterwards: see overlay.py.
"""

from math import cos, exp, pi, sin
from pathlib import Path

import numpy as np

import engine.renderer as _renderer
from engine.animation import gesture, walk
from engine.camera import Shot
from engine.characters import CharacterSpec, pose
from engine.core import Mesh, V, ease, eye3, lathe, lerp, normals, roll, rot, roundmesh, tilt, unit, up
from engine.environments import terrain
from engine.lighting import SUNS
from engine.scene import Scene

# ---------------------------------------------------------------- materials (painted by taman.glsl)
BRICK, GREYPAINT, PLASTER, CREAM, MINT, BLUEH, PEACH = 110, 111, 112, 113, 114, 116, 117
ROOF, GRILLE, INWALL, FLOOR, FLOWER, LEAF, POT, MOSS = 118, 119, 120, 121, 124, 125, 126, 127
DAMP, FLAKE, CAB, BED, PLASTIC, KUACI, CURTAIN, DOOR = 128, 129, 132, 133, 134, 135, 136, 137
TYRE, HELMET, CAN, REBAR, MURAL, PILE = 138, 139, 140, 141, 142, 115
WHITE, DARK, IRON, GLASS, LAMP, BULB, SCREEN = 86, 90, 92, 95, 100, 99, 103
TUDUNG, INK = 143, 3

# ---------------------------------------------------------------- lights
SUNS["pagi"] = ((0.72, 0.50, -0.48), 0.22, 0.0)     # morning sun from the neighbour's side, behind the row
SUNS["depan"] = ((0.62, 0.55, 0.56), 0.15, 0.0)     # same morning, cheated round for the front gardens
SUNS["hujan"] = ((0.60, 0.80, -0.20), 0.0, 0.92)
SUNS["mendung"] = ((0.60, 0.80, -0.20), 0.0, 0.55)
SUNS["redup"] = ((0.72, 0.55, -0.42), 0.1, 0.28)

STRIKES = [36.22, 37.6]


def flash(t):
    return sum(exp(-(((t - s) / 0.045) ** 2)) + 0.7 * exp(-(((t - s - 0.14) / 0.035) ** 2)) for s in STRIKES)


def storm_at(t, base):
    return max(0.0, base - 0.8 * flash(t) * (base > 0.3))


_exposure = _renderer.Renderer._exposure


def _storm_exposure(self, t, weight):
    _, dawn, storm = SUNS[self.current.light]
    self.dawn, self.storm = dawn, storm_at(t, storm)
    return _exposure(self, t, weight)


_renderer.Renderer._exposure = _storm_exposure

# ---------------------------------------------------------------- cast
ros = CharacterSpec("Ros", "plain", skin="#e8b08a", body="#f4c3d3", clothes="#e47fa6", hair="#e98fb0",
                    hat="#e98fb0", cheek="#e8778a", ratio=1.04, band=(1.0, 1.08), expression="smile")
jiran = CharacterSpec("Jiran", "plain", skin="#c98d63", body="#f3f1ea", clothes="#2a2b33", hair="#16110e",
                      hat="#16110e", cheek="#cf6f5d", ratio=1.08, band=(1.04, 1.12), expression="smile")
tukang1 = CharacterSpec("Tukang1", "plain", skin="#b07650", body="#f08a24", clothes="#3f4d6b", hair="#1a1410",
                        hat="#1a1410", cheek="#c86a55", ratio=1.06, band=(1.02, 1.10), expression="determined")
tukang2 = CharacterSpec("Tukang2", "plain", skin="#9c6a48", body="#f08a24", clothes="#5a4632", hair="#1a1410",
                        hat="#1a1410", cheek="#c06450", ratio=1.05, band=(1.01, 1.09), expression="determined")
CAST = (ros, jiran, tukang1, tukang2)

# ---------------------------------------------------------------- layout
WALL_X0, WALL_X1, WALL_Z0, WALL_Z1, WALL_TOP = 0.0, 0.45, -17.5, -8.0, 8.8
STOREY = 4.4
KITCHEN = (-9.0, 0.0, -13.0, -8.0)   # x0, x1, z0, z1 of Kak Ros's single-storey kitchen extension


def sstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- mesh helpers
def solid(m, o, r, h, k, R=eye3, n=24, w=0.022, c=0):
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


def tri(m, a, b, c, k):
    m.add(np.array([[a, b], [c, c]]), k, closed=False)


def box(m, x0, x1, y0, y1, z0, z1, k, c=0):
    m.box(V((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(x1 - x0, y1 - y0, z1 - z0), k, c)


def pop(dt, dur=0.35):
    if dt <= 0:
        return 0.0
    x = min(dt / dur, 1.0)
    return x + 0.18 * sin(pi * min(dt / (dur * 1.6), 1.0)) * (1 - min(dt / (dur * 2.2), 1.0))


# ---------------------------------------------------------------- the row of houses
COLOURS = {-2: PEACH, -1: MINT, 0: CREAM, 1: BLUEH, 2: PEACH, 3: MINT}


def terrace(m, i):
    cx = -4.5 + 9 * i
    x0, x1 = cx - 4.5, cx + 4.5
    k = COLOURS[i]
    box(m, x0, x1, 0, 2 * STOREY, -8, 8, k)
    box(m, x0, x1, STOREY - 0.12, STOREY + 0.12, -8.15, 8.15, WHITE)     # floor band
    box(m, x0 - 0.02, x0 + 0.18, 0, 2 * STOREY + 0.1, -8.1, 8.1, WHITE)  # party wall line
    # front: door, windows with grilles, car-porch roof on two columns
    box(m, cx + 1.4, cx + 2.8, 0, 2.9, 8.0, 8.06, DOOR)
    for (wx0, wx1, y0, y1) in ((cx - 3.6, cx + 0.6, 1.2, 3.2), (cx - 3.4, cx + 3.4, STOREY + 1.0, STOREY + 3.1)):
        box(m, wx0, wx1, y0, y1, 8.0, 8.05, GLASS)
        for x in np.arange(wx0 + 0.35, wx1, 0.45):
            box(m, x - 0.03, x + 0.03, y0, y1, 8.05, 8.1, GRILLE)
        box(m, wx0, wx1, y0 - 0.06, y0 + 0.06, 8.05, 8.12, GRILLE)
    box(m, x0 + 0.1, x1 - 0.1, STOREY - 0.3, STOREY - 0.05, 8, 13.2, WHITE)
    for x in (x0 + 0.6, x1 - 0.6):
        m.rod(V(x, 0, 12.8), V(x, STOREY - 0.3, 12.8), 0.18, WHITE, 0, 10)
    # front fence: low wall + grille, gate gap
    for a, b in ((x0, cx - 1.6), (cx + 1.6, x1)):
        box(m, a, b, 0, 0.7, 15.4, 15.7, WHITE)
        for x in np.arange(a + 0.2, b, 0.3):
            box(m, x - 0.025, x + 0.025, 0.7, 1.35, 15.52, 15.58, GRILLE)
        box(m, a, b, 1.3, 1.38, 15.48, 15.62, GRILLE)
    box(m, cx - 1.6, cx + 1.6, 0, 1.35, 15.5, 15.58, GRILLE)
    # divider between front gardens
    box(m, x1 - 0.1, x1 + 0.1, 0, 1.05, 8, 15.5, WHITE)
    # back: kitchen door and window; rear wall with grille top
    if i != 0:
        box(m, cx - 2.4, cx + 0.8, 1.5, 3.3, -8.06, -8.0, GLASS)
        box(m, cx + 1.6, cx + 2.8, 0, 2.9, -8.06, -8.0, DOOR)
    box(m, cx - 3.0, cx + 3.0, STOREY + 1.1, STOREY + 3.0, -8.06, -8.0, GLASS)
    box(m, x0, x1, 0, 1.4, -18.2, -17.9, WHITE)
    if i != 0 and i != 1:
        box(m, x1 - 0.1, x1 + 0.1, 0, 1.6, -18, -8, WHITE)


def roof(m, x0, x1):
    phi = np.arctan2(3.0, 8.6)
    L = np.hypot(3.0, 8.6) + 0.6
    for s in (-1, 1):
        m.box(V((x0 + x1) / 2, 2 * STOREY + 1.5, s * 4.3), V(x1 - x0 + 0.6, 0.22, L), ROOF, 0, tilt(s * phi))
    for x in (x0 - 0.05, x1 + 0.05):
        tri(m, V(x, 2 * STOREY, -8.6), V(x, 2 * STOREY, 8.6), V(x, 2 * STOREY + 3.0, 0), WHITE)


def kitchen(m):
    """Kak Ros's single-storey kitchen at the back, built as separate panels so the camera can go inside."""
    x0, x1, z0, z1 = KITCHEN
    box(m, x0, x1, 0, 0.04, z0, z1, FLOOR)
    box(m, x0 - 0.1, x1, STOREY, STOREY + 0.35, z0 - 0.2, z1, INWALL)       # roof slab
    box(m, x1 - 0.25, x1, 0, STOREY, z0, z1, INWALL)                        # wall against the neighbour
    box(m, x0, x0 + 0.25, 0, STOREY, z0, z1, INWALL)
    # back wall with a window (x -6..-3, y 1.5..3.4) and a door (x -2.2..-1.0)
    zb0, zb1 = z0 - 0.25, z0
    box(m, x0, -6.0, 0, STOREY, zb0, zb1, CREAM)
    box(m, -6.0, -3.0, 0, 1.5, zb0, zb1, CREAM)
    box(m, -6.0, -3.0, 3.4, STOREY, zb0, zb1, CREAM)
    box(m, -3.0, -2.2, 0, STOREY, zb0, zb1, CREAM)
    box(m, -2.2, -1.0, 2.9, STOREY, zb0, zb1, CREAM)
    box(m, -1.0, x1 - 0.25, 0, STOREY, zb0, zb1, CREAM)
    box(m, -2.2, -1.0, 0, 2.9, zb0 + 0.05, zb1 - 0.05, DOOR)
    for x in np.arange(-5.75, -3.0, 0.4):
        box(m, x - 0.03, x + 0.03, 1.5, 3.4, zb0 - 0.04, zb0, GRILLE)
    box(m, -6.1, -2.9, 1.42, 1.52, zb0 - 0.2, zb1 + 0.1, WHITE)                # sill
    # inside: counter with sink along the far wall, table with two stools, a rack
    box(m, x0 + 0.25, x0 + 1.15, 0, 1.45, z0 + 0.2, z1 - 0.3, WHITE)
    box(m, x0 + 0.25, x0 + 1.2, 1.45, 1.55, z0 + 0.2, z1 - 0.3, DARK)
    box(m, -5.8, -3.6, 1.5, 1.6, -11.4, -10.2, DOOR)
    for x in (-5.6, -3.8):
        for z in (-11.2, -10.4):
            box(m, x - 0.05, x + 0.05, 0, 1.5, z - 0.05, z + 0.05, DOOR)
    for x, z in ((-4.7, -11.9), (-4.7, -9.6)):
        solid(m, V(x, 0, z), [0.32, 0.3, 0.32, 0.005], [0, 0.95, 0.95, 0.96], PLASTIC, w=0.015)
    solid(m, V(-4.4, 1.6, -10.8), [0.005, 0.32, 0.36, 0.005], [0, 0.02, 0.08, 0.08], WHITE, w=0.012)
    # ceiling lamp housing
    box(m, -5.2, -3.8, STOREY - 0.1, STOREY, -10.9, -10.7, WHITE)


def bougainvillea(m, o, s=1.0, seed=0):
    solid(m, o, s * np.array([0.42, 0.55, 0.62, 0.005]), s * np.array([0, 0.7, 0.75, 0.75]), POT, w=0.02)
    rng = np.random.default_rng(seed)
    top = o + V(0, 0.75 * s, 0)
    blob(m, top + V(0, 0.75 * s, 0), V(0.85, 0.75, 0.85) * s, LEAF, eye3, 0.02)
    for j in range(16):
        d = unit(rng.normal(size=3) * V(1, 0.6, 1) + V(0, 0.5, 0))
        m.ball(top + V(0, 0.75 * s, 0) + d * V(0.85, 0.75, 0.85) * s * 0.95, 0.22 * s, FLOWER)


def world(m):
    terrain(m, np.linspace(-70, 70, 71), np.linspace(-60, 60, 61), lambda x, z: 0 * x)
    for i in range(-2, 4):
        terrace(m, i)
    roof(m, -22.5, 31.5)
    kitchen(m)
    # the old low divider between the two back yards (hidden inside the new wall later)
    box(m, -0.1, 0.1, 0, 1.6, -18, -13, WHITE)
    # the opposite row across the back lane, and across the street (backdrops)
    for cz, face in ((-46.0, -1), (46.0, 1)):
        for j in range(-3, 4):
            cx = -4.5 + 9 * j
            box(m, cx - 4.5, cx + 4.5, 0, 2 * STOREY, cz - 8, cz + 8, (PEACH, MINT, CREAM, BLUEH)[j % 4])
            box(m, cx - 3.0, cx + 3.0, STOREY + 1.1, STOREY + 3.0, cz - 8.06 * face, cz - 8.0 * face + 0.0, GLASS)
        phi = np.arctan2(3.0, 8.6)
        for s in (-1, 1):
            m.box(V(4.5, 2 * STOREY + 1.5, cz + s * 4.3), V(64, 0.22, np.hypot(3.0, 8.6) + 0.6), ROOF, 0, tilt(s * phi))
    # Kak Ros's back yard: flowers
    for j, (x, z, s) in enumerate(((-8.0, -17.0, 1.0), (-1.3, -17.0, 0.9), (-7.9, -13.9, 0.8), (-5.6, -17.2, 0.7))):
        bougainvillea(m, V(x, 0, z), s, j)
    # front gardens: a few pots
    for x in (-8.0, -1.2, 7.8, -17.0, 16.0):
        bougainvillea(m, V(x, 0, 14.6), 0.75, int(abs(x)))
    # trees down the street
    for x in (-30, -12, -48, 26, 40):
        m.rod(V(x, 0, 20.0), V(x, 3.0, 20.0), 0.25, DOOR, 0, 8)
        blob(m, V(x, 4.6, 20.0), V(2.2, 2.0, 2.2), LEAF)


# ---------------------------------------------------------------- the wall over time
def wall_h(t):
    if t < 4.59:
        return WALL_TOP
    if t < 14.8:
        return 0.0
    if t < 16.7:
        return 1.4 * sstep(14.8, 16.2, t)
    if t < 18.9:
        return 1.4 + round((WALL_TOP - 1.4) * sstep(16.75, 18.85, t) / 0.4) * 0.4
    return WALL_TOP


def plaster_state(t):
    """(plaster sweep 0..1, grey paint sweep 0..1, lamps on 0..3) on the neighbour's side."""
    if t < 4.59:
        return 1.0, 1.0, 3
    if t < 20.12:
        return 0.0, 0.0, 0
    return sstep(20.12, 20.95, t), sstep(21.11, 21.95, t), sum(t > a for a in (22.21, 22.45, 22.7))


def mural_on(t):
    return 64.3 <= t < 65.98


def new_wall(m, t):
    h = wall_h(t)
    if h <= 0.01:
        return
    box(m, WALL_X0, WALL_X1, 0, h, WALL_Z0, WALL_Z1, BRICK)
    # edge courses sticking out unevenly at the back end
    for j in range(int(h / 0.4)):
        if j % 2:
            box(m, WALL_X0, WALL_X1, j * 0.4, j * 0.4 + 0.2, WALL_Z0 - 0.23, WALL_Z0, BRICK)
    if h >= WALL_TOP - 0.01:
        for j, z in enumerate(np.arange(WALL_Z0 + 0.6, WALL_Z1, 1.3)):
            bend = 0.12 * sin(j * 2.3)
            m.rod(V(0.22, WALL_TOP - 0.1, z), V(0.22 + bend, WALL_TOP + 0.75, z + 0.08 * cos(j)), 0.045, REBAR, 0, 6)
    pl, gr, lamps = plaster_state(t)
    if pl > 0.001:
        z = lerp(WALL_Z1, WALL_Z0, pl)
        box(m, WALL_X1, WALL_X1 + 0.03, 0, h, z, WALL_Z1, PLASTER)
    if gr > 0.001:
        z = lerp(WALL_Z1, WALL_Z0, gr)
        box(m, WALL_X1 + 0.03, WALL_X1 + 0.05, 0, h, z, WALL_Z1, GREYPAINT)
        box(m, WALL_X1, WALL_X1 + 0.08, h - 0.15, h, z, WALL_Z1, WHITE)
    for j, z in enumerate((-10.0, -13.0, -16.0)):
        if j < lamps or (t < 4.59):
            s = pop(t - (22.21, 22.45, 22.7)[j], 0.25) if t >= 4.59 else 1.0
            c = V(WALL_X1 + 0.2, 3.6, z)
            obox(m, c, V(0.3, 0.5 * s, 0.3 * s), DARK, eye3, 0.012)
            m.box(c + V(0.17, 0, 0), V(0.05, 0.36 * s, 0.22 * s), LAMP)
            m.air.emit(c + V(0.35, 0, 0), 0.5 * s, 0.25 * s, 2, 0.3)
    if mural_on(t):
        s = pop(t - 64.3, 0.3)
        y1 = min(WALL_TOP, WALL_TOP * s)
        box(m, -0.03, WALL_X0, 0, y1, WALL_Z0, -13.05, MURAL)
        if y1 > STOREY + 0.36:
            box(m, -0.03, WALL_X0, STOREY + 0.36, y1, -13.05, WALL_Z1, MURAL)


def drip(m, t):
    """A blob of cement sliding down Kak Ros's side, on "Simen meleleh"."""
    if 23.5 < t < 28.2:
        u = sstep(25.6, 27.0, t)
        top = V(-0.02, 3.55, -14.55)
        y = 3.55 - 1.0 * u
        m.box(V(-0.03, (3.55 + y) / 2 + 0.05, -14.55), V(0.05, 3.55 - y + 0.12, 0.06), PLASTER)
        blob(m, V(-0.05, y, -14.55), V(0.045, 0.09, 0.06), PLASTER, eye3, 0.01)
        m.ball(top + V(-0.03, 0.05, 0.0), (0.04, 0.05, 0.1), PLASTER)


# ---------------------------------------------------------------- damage inside the kitchen (on the wall at x = -0.25)
FACE = -0.255


def damage(m, t):
    d = sstep(37.6, 39.0, t)
    if d > 0:
        for j, (y, z, a, b) in enumerate(((3.1, -10.6, 0.55, 0.9), (2.2, -11.6, 0.4, 0.55), (3.7, -9.4, 0.3, 0.55))):
            blob(m, V(FACE, y, z), V(0.03, a * d, b * d), DAMP, eye3, 0)
    rng = np.random.default_rng(4)
    for j in range(10):
        ts = 39.78 + 0.07 * j
        s = pop(t - ts, 0.25)
        if s <= 0:
            continue
        y, z = 3.1 + rng.uniform(-0.7, 0.8), -10.6 + rng.uniform(-1.3, 1.3)
        R = rot(pi / 2) @ roll(rng.uniform(0, pi))
        m.box(V(FACE - 0.01, y, z), V(0.36 * s, 0.24 * s, 0.015), PLASTER, 0, R)
        curl = R @ tilt(-0.7)
        m.box(V(FACE - 0.07, y + 0.08, z), V(0.34 * s, 0.2 * s, 0.015), FLAKE, 0, curl)
        if t > ts + 0.4:
            fall = min(t - ts - 0.4, 1.2)
            if j % 3 == 0:
                m.box(V(FACE - 0.3 - 0.2 * fall, max(0.05, y - 2.5 * fall * fall), z), V(0.2, 0.012, 0.15), FLAKE, 0,
                      rot(j))
    g = sstep(40.83, 41.7, t)
    if g > 0:
        for j, (y, z, r) in enumerate(((0.4, -12.4, 0.7), (0.9, -11.9, 0.45), (0.3, -10.9, 0.5), (4.1, -12.5, 0.6),
                                       (3.7, -12.0, 0.4), (1.6, -12.6, 0.35), (2.6, -11.0, 0.3))):
            rr = r * min(1.0, g * (1.4 - 0.1 * j))
            if rr > 0.01:
                blob(m, V(FACE, y, z), V(0.05, rr * 0.8, rr), MOSS, eye3, 0.01)


# ---------------------------------------------------------------- props
def tudung(m, head, H):
    """A soft pink tudung: a hood open at the face, a cap over the forehead, a short cape over the shoulders."""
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
    m.add(p, TUDUNG, n=nrm, closed=False)
    m.add(p + 0.02 * nrm, INK, n=nrm, closed=False)
    solid(m, head, [0.6, 0.6, 0.52, 0.32, 0.005], [0.22, 0.36, 0.5, 0.6, 0.63], TUDUNG, H)
    solid(m, head, [0.36, 0.44, 0.54, 0.63, 0.67, 0.005], [-0.38, -0.58, -0.8, -1.0, -1.12, -1.13], TUDUNG, H)


def helmet(m, head, H):
    solid(m, head, [0.005, 0.62, 0.62, 0.55, 0.38, 0.005], [0.2, 0.2, 0.26, 0.5, 0.64, 0.67], HELMET, H)


def hammer(m, hand, shoulder):
    d = unit(hand - shoulder + V(0, 0.15, 0))
    head = hand + d * 0.42
    m.rod(hand - d * 0.08, head, 0.035, DOOR, 0, 8)
    side = unit(np.cross(d, V(1, 0, 0)))
    m.rod(head - side * 0.14, head + side * 0.12, 0.07, IRON, 0, 10)


def phone(m, hand, R, lit=True):
    obox(m, hand + R @ V(0, 0.18, 0.02), (0.2, 0.36, 0.03), DARK, R, 0.012)
    m.box(hand + R @ V(0, 0.18, -0.01), V(0.17, 0.31, 0.02), SCREEN if lit else DARK, 0, R)


def can(m, hand, R, pour):
    Rc = R @ roll(-0.7 * pour)
    obox(m, hand + Rc @ V(0.25, -0.15, 0.15), (0.45, 0.4, 0.28), CAN, Rc, 0.015)
    m.rod(hand + Rc @ V(0.45, -0.25, 0.15), hand + Rc @ V(0.95, 0.05, 0.15), 0.035, CAN, 0, 6)


def bowl(m, hand):
    solid(m, hand + V(0, 0.02, 0), [0.005, 0.16, 0.26, 0.29, 0.005], [0, 0, 0.12, 0.16, 0.16], PLASTIC, w=0.012)
    for j in range(7):
        m.ball(hand + V(0.13 * cos(j * 2.4) * (j % 2 + 0.4), 0.17, 0.13 * sin(j * 2.4) * (j % 2 + 0.4)),
               (0.06, 0.025, 0.04), KUACI)


def suitcase(m, hand, R):
    obox(m, hand + R @ V(0, -0.42, 0), (0.7, 0.55, 0.25), DOOR, R, 0.018)


def chair(m, o, yaw):
    R = rot(yaw)
    obox(m, o + R @ V(0, 0.9, 0), (0.95, 0.08, 0.9), PLASTIC, R, 0.015)
    obox(m, o + R @ V(0, 1.45, -0.42), (0.95, 1.0, 0.08), PLASTIC, R, 0.015)
    for dx in (-0.4, 0.4):
        for dz in (-0.38, 0.38):
            m.box(o + R @ V(dx, 0.45, dz), V(0.07, 0.9, 0.07), PLASTIC, 0, R)


def lorry(m, t):
    x = lerp(18.0, 4.5, sstep(12.35, 13.15, t))
    o = V(x, 0, -22.0)
    obox(m, o + V(-3.0, 1.55, 0), (1.8, 2.1, 2.3), CAB, eye3, 0.02)
    m.box(o + V(-3.85, 1.9, 0), V(0.06, 0.9, 1.9), GLASS)
    obox(m, o + V(0.4, 0.75, 0), (5.2, 0.5, 2.4), BED, eye3, 0.02)
    tip = 0.55 * sstep(13.3, 13.75, t)
    hinge = o + V(3.0, 1.0, 0)
    R = roll(tip)
    obox(m, hinge + R @ V(-2.6, 0.5, 0), (5.2, 1.0, 2.4), BED, R, 0.02)
    if t < 13.55:
        for j in range(12):
            m.box(hinge + R @ V(-4.5 + 0.38 * j, 1.1 + 0.1 * (j % 3), -0.6 + 0.4 * (j % 4)), V(0.36, 0.2, 0.42), PILE, 0, R)
    for dx in (-3.0, -0.6, 1.8):
        for dz in (-1.2, 1.2):
            m.rod(o + V(dx, 0.5, dz - 0.15), o + V(dx, 0.5, dz + 0.15), 0.5, TYRE, 0, 12)


def brick_pile(m, t, o):
    s = pop(t - 13.55, 0.35)
    if s <= 0:
        return
    rng = np.random.default_rng(9)
    for j in range(40):
        lvl = j // 10
        p = o + V(rng.uniform(-1.3, 1.3) * (1 - 0.2 * lvl), 0.12 + 0.22 * lvl, rng.uniform(-0.9, 0.9) * (1 - 0.2 * lvl))
        m.box(p * V(1, s, 1) + o * V(0, 1 - s, 0), V(0.46, 0.2, 0.22), PILE, 0, rot(rng.uniform(0, pi)))


def rain(m, t, heavy=1.0):
    n = int(1400 * heavy)
    a, b, c, d = np.random.default_rng(77).random((4, n))
    span = 18.0
    pos = np.stack((a * span + t * 2.2, b * span - t * 19.0, c * span), 1)
    base = m.eye + (pos - m.eye) % span - span * 0.5
    keep = (np.linalg.norm(base - m.eye, axis=1) > 3.0) & (base[:, 1] > 0)
    # no rain inside the kitchen
    x0, x1, z0, z1 = KITCHEN
    inside = (base[:, 0] > x0) & (base[:, 0] < x1) & (base[:, 2] > z0) & (base[:, 2] < z1 + 1) & (base[:, 1] < STOREY)
    keep &= ~inside
    base, d = base[keep], d[keep]
    for j in range(3):
        m.air.emit(base + V(0.035 * j, 0.2 * j, 0), 0.016 + 0.008 * d, 0.55 - 0.1 * j, 0, d)


# ---------------------------------------------------------------- characters over time
def ros_anim(m, t):
    face = None
    if t < 4.59:
        if t < 2.9:
            return
        o, yaw = V(-3.6, 0, -15.6), pi / 2 + 0.35
        face = "sad"
        head, H = pose(m, t, ros, o, yaw, nod=-0.4, id="ros0", expression=face)
    elif t < 10.25:  # watering her flowers
        o, yaw = V(-4.2, 0, -15.4), pi + 0.25
        R = rot(yaw)
        pour = 0.5 + 0.5 * sin(t * 2.0)
        hand = o + R @ V(0.55, 1.75, 0.45)
        face = "blink" if (t % 3.3) < 0.12 else "smile"
        head, H = pose(m, t, ros, o, yaw, turn=0.2 * sin(t * 0.8), nod=0.2, id="ros1", expression=face,
                       hands=[o + R @ V(-0.5, 1.3, 0.25), hand])
        can(m, hand, R, pour)
        spout = hand + R @ roll(-0.7 * pour) @ V(0.95, 0.05, 0.15)
        u = (np.arange(18) / 18 + t * 1.4) % 1
        m.air.emit(spout + np.stack((0.12 * u, -1.6 * u * u, 0.6 * u), 1) @ R.T, 0.035, 0.5 * (1 - u), 0, u)
    elif t < 12.4:  # waves from her porch at the new neighbour
        o, yaw = V(-4.8, 0, 17.4), pi / 2 + 0.25
        R = rot(yaw)
        wave = gesture(t, 10.7, 12.3)
        face = "smile"
        head, H = pose(m, t, ros, o, yaw, id="ros2", expression=face,
                       hands=[o + R @ V(-0.5, 1.3, 0.2), lerp(o + R @ V(0.5, 1.3, 0.2),
                                                             o + R @ V(0.7, 2.9 + 0.15 * sin(t * 14), 0.35), wave)])
    elif 16.3 <= t < 19.42:  # the wall goes up in front of her
        o, yaw = V(-3.0, 0, -16.8), pi / 2 + 0.3
        look = ease(16.6, 17.4, t)
        face = "surprised" if t > 17.3 else "neutral"
        R = rot(yaw)
        head, H = pose(m, t, ros, o, yaw, nod=-0.55 * look, id="ros3", expression=face,
                       hands=[o + R @ V(-0.4, 2.15 * look + 1.3 * (1 - look), 0.5), o + R @ V(0.4, 1.3, 0.2)])
    elif 23.4 <= t < 28.14:  # facing the raw side
        o, yaw = V(-6.3, 0, -15.2), pi / 2 - 0.1
        face = "sad"
        head, H = pose(m, t, ros, o, yaw, nod=-0.5 * ease(26.6, 27.2, t), id="ros4", expression=face)
    elif 28.14 <= t < 36.1:  # asks politely over the front fence
        o, yaw = V(-1.0, 0, 14.0), pi / 2
        R = rot(yaw)
        together = ease(28.3, 28.7, t) * (1 - ease(30.2, 30.5, t))
        point = gesture(t, 30.3, 31.8)
        face = "smile" if t < 31.9 else "surprised" if t > 34.5 else "neutral"
        left = lerp(o + R @ V(-0.5, 1.3, 0.2), o + R @ V(-0.08, 2.05, 0.55), together)
        right = lerp(o + R @ V(0.5, 1.3, 0.2), o + R @ V(0.08, 2.05, 0.55), together)
        right = lerp(right, o + R @ V(0.75, 2.4, -0.6), point)
        head, H = pose(m, t, ros, o, yaw, nod=0.1 * together, turn=-0.5 * point, id="ros5", expression=face,
                       hands=[left, right])
    elif 41.85 <= t < 44.0:  # the kitchen has gone dark
        o, yaw = V(-2.9, 0, -12.2), pi
        face = "sad"
        head, H = pose(m, t, ros, o, yaw, turn=-1.1 * ease(43.3, 43.7, t), nod=0.15, id="ros6", expression=face)
    elif 44.0 <= t < 47.8:  # on the phone
        o, yaw = V(-4.4, 0, -11.4), 0.25
        R = rot(yaw)
        face = "determined" if t < 46.5 else "neutral" if t < 47.2 else "sad"
        hand = o + R @ V(0.5, 2.85, 0.15)
        head, H = pose(m, t, ros, o, yaw, nod=0.1 + 0.15 * ease(47.2, 47.6, t), id="ros7", expression=face,
                       hands=[o + R @ V(-0.45, 1.3, 0.25), hand])
        phone(m, hand + R @ V(0, -0.1, -0.05), R @ rot(-pi / 2))
    elif 47.8 <= t < 53.34:  # small in her yard, then telling us the facts
        if t < 49.42:
            o, yaw, face = V(-4.0, 0, -15.6), pi / 2 + 0.2, "sad"
        else:
            o, yaw, face = V(-3.2, 0, -16.2), pi - 0.35, "determined"
        R = rot(yaw)
        count = gesture(t, 51.5, 53.0)
        head, H = pose(m, t, ros, o, yaw, nod=0.05, id="ros8", expression=face,
                       hands=[o + R @ V(-0.5, 1.3, 0.2), lerp(o + R @ V(0.5, 1.3, 0.2), o + R @ V(0.6, 2.6, 0.5), count)])
    elif 57.18 <= t < 59.6:  # photographs the moss
        o, yaw = V(-2.8, 0, -11.6), pi / 2
        R = rot(yaw)
        hand = o + R @ V(0.05, 2.6, 0.6)
        face = "determined"
        head, H = pose(m, t, ros, o, yaw, nod=0.05, id="ros9", expression=face,
                       hands=[o + R @ V(-0.12, 2.55, 0.6), hand])
        phone(m, hand, R @ rot(pi), lit=True)
    elif t >= 59.6:  # what would you do?
        o = V(-3.5, 0, -15.3)
        turn_to_us = ease(65.9, 66.5, t)
        yaw = lerp(pi / 2 + 0.8, pi - 0.35, turn_to_us)
        R = rot(yaw)
        think = ease(60.0, 60.4, t) * (1 - turn_to_us)
        shrug = gesture(t, 66.6, 68.4) if t < 68.4 else 0.0
        face = ("smile" if mural_on(t) else "neutral") if t < 65.98 else "determined"
        chin = o + R @ V(0.15, 2.45, 0.5)
        right = lerp(lerp(o + R @ V(0.5, 1.3, 0.2), chin, think), o + R @ V(0.95, 2.1, 0.45), shrug)
        left = lerp(o + R @ V(-0.5, 1.3, 0.2), o + R @ V(-0.95, 2.1, 0.45), shrug)
        head, H = pose(m, t, ros, o, yaw, nod=-0.4 * (1 - turn_to_us) * ease(59.7, 60.3, t), id="ros10",
                       expression=face, hands=[left, right])
    else:
        return
    tudung(m, head, H)


def jiran_anim(m, t):
    if 10.25 <= t < 12.4:  # the new neighbour arrives with a suitcase
        tw = t - 10.25
        yaw = pi / 2
        origin = V(-1.2, 0, 18.7)
        head, H = walk(m, tw, jiran, origin, yaw, stride=0.8, cadence=2.3, id="j0", expression="smile",
                       turn=0.8 * ease(11.0, 11.4, t))
        A = rot(yaw)
        phase = tw * 2.3
        o = origin + A[:, 2] * phase * 0.8
        swing = cos(phase * pi)
        hand = o + A @ V(-0.476, 1.52 + 0.13 * swing**2, 0.12 - swing * 0.48)
        suitcase(m, hand, A)
    elif 19.42 <= t < 23.58:  # admiring his smooth side
        o, yaw = V(3.6, 0, -15.6), 2.35
        R = rot(yaw)
        head, H = pose(m, t, jiran, o, yaw, nod=-0.15, turn=0.15 * sin(t * 0.9), id="j1", expression="smile",
                       hands=[o + R @ V(-0.55, 1.5, -0.05), o + R @ V(0.55, 1.5, -0.05)])
    elif 28.14 <= t < 36.1:  # on his porch with a bowl of kuaci
        o, yaw = V(2.9, 0, 13.6), -pi / 2
        R = rot(yaw)
        bowl_hand = o + R @ V(-0.45, 1.75, 0.55)
        bites = (28.9, 30.5, 32.3, 33.1, 35.2)
        bite = max(gesture(t, b, b + 0.55) for b in bites)
        mouth = o + R @ V(0.12, 2.55, 0.55)
        hand = lerp(o + R @ V(0.5, 1.85, 0.5), mouth, bite)
        smug = t > 34.0
        face = "squint" if smug else "blink" if (t % 2.9) < 0.12 else "neutral"
        nod = -0.25 * ease(34.0, 34.4, t) + 0.05 * sin(t * 7)
        head, H = pose(m, t, jiran, o, yaw, nod=nod, turn=0.25 * ease(35.3, 35.8, t), id="j2", expression=face,
                       hands=[bowl_hand, hand])
        bowl(m, bowl_hand)
        for b in bites:  # shells spat out after each bite
            u = t - b - 0.5
            if 0 < u < 1.1:
                rng = np.random.default_rng(int(b * 10))
                v = rng.uniform(-1, 1, (5, 3)) * V(0.6, 0.4, 0.6) + R @ V(0, 0.8, 1.6)
                pts = mouth + R @ V(0, -0.15, 0.2) + v * u + V(0, -4.9 * u * u, 0)
                pts[:, 1] = np.maximum(pts[:, 1], 0.03)
                m.air.emit(pts, 0.04, 0.9, 0, rng.uniform(0, 1, 5))
    else:
        return


def builders(m, t):
    if not 14.55 <= t < 16.35:
        return
    o, yaw = V(1.7, 0, -15.0), -pi / 2
    R = rot(yaw)
    hits = [14.75 + 0.42 * j for j in range(5)]
    u = min(abs(t - h) for h in hits)
    hand = lerp(o + R @ V(0.5, 1.4, 0.8), o + R @ V(0.6, 2.8, 0.35), min(1.0, (u / 0.21) ** 0.7))
    head, H = pose(m, t, tukang1, o, yaw, nod=0.3, id="t1", expression="determined",
                   hands=[o + R @ V(-0.5, 1.45, 0.7), hand])
    hammer(m, hand, o + R @ V(0.4, 2.3, 0.05))
    helmet(m, head, H)
    o2, yaw2 = V(2.6, 0, -10.8), -pi / 2 - 0.3
    R2 = rot(yaw2)
    lift = gesture(t, 15.0, 15.9)
    hands2 = [lerp(o2 + R2 @ V(-0.35, 1.2, 0.5), o2 + R2 @ V(-0.25, 2.1, 0.9), lift),
              lerp(o2 + R2 @ V(0.35, 1.2, 0.5), o2 + R2 @ V(0.25, 2.1, 0.9), lift)]
    head2, H2 = pose(m, t, tukang2, o2, yaw2, nod=0.25, id="t2", expression="determined", hands=hands2)
    helmet(m, head2, H2)
    m.box((hands2[0] + hands2[1]) / 2 + V(0, 0.05, 0), V(0.46, 0.2, 0.22), PILE, 0, R2)


# ---------------------------------------------------------------- per-frame scene
def animate(m, t):
    new_wall(m, t)
    drip(m, t)
    damage(m, t)
    ros_anim(m, t)
    jiran_anim(m, t)
    builders(m, t)
    if 12.3 <= t < 14.6:
        lorry(m, t)
    if 13.5 <= t < 16.4:
        brick_pile(m, t, V(6.5, 0, -16.2))
    if 13.5 < t < 14.9:
        m.air.powder(V(6.5, 0.3, -16.2), (t - 13.55) / 1.3, 4.0)
    if 14.8 < t < 16.3:  # mortar dust from the hammering
        m.air.powder(V(0.4, 1.2, -15.0), ((t - 14.8) % 0.42) / 0.42, 0.8)
    if 28.14 <= t < 36.1:
        chair(m, V(4.7, 0, 13.0), -pi / 2)
    if 19.42 <= t < 23.58:
        chair(m, V(6.8, 0, -11.5), -pi / 2 - 0.4)
    if 36.1 <= t < 41.85:
        rain(m, t)
    elif 41.85 <= t < 47.8:
        rain(m, t, 0.45)
    # ceiling light in the kitchen, switched on in the daytime
    if t >= 43.3:
        box(m, -5.1, -3.9, STOREY - 0.14, STOREY - 0.1, -10.86, -10.74, BULB)
    for ft in (57.55, 58.35):  # phone camera flash
        a = exp(-(((t - ft) / 0.05) ** 2))
        if a > 0.02 and 57.18 <= t < 59.6:
            m.air.emit(V(-2.15, 2.75, -11.55) + np.array([[0, 0, 0], [0.03, 0.03, 0], [-0.03, 0.02, 0]]), 0.4 * a,
                       0.9 * a, 2, 0.5)


# ---------------------------------------------------------------- cameras (time = voiceover time)
def S(name, start, keys, light="pagi", **kw):
    kw.setdefault("shadow", ((-2, 0, -12), 34))
    kw.setdefault("sd", 0.3)
    return Shot(name, start, keys, light=light, **kw)


FRONT = ((0, 0, 12), 30)
shots = [
    S("hook", 0, [(-0.3, (7.6, 2.6, -8.6), (0.5, 5.2, -13.5), 58), (2.0, (6.2, 6.6, -11.0), (0.5, 8.2, -13.5), 52),
                  (3.3, (1.6, 12.2, -13.6), (-2.5, 7.0, -13.6), 52), (4.2, (-6.8, 4.3, -19.4), (0.0, 5.6, -13.8), 54),
                  (4.9, (-7.0, 4.1, -19.8), (0.0, 5.6, -13.8), 54)], fast=((2.1, 3.9),), sd=0.25),
    S("ros", 4.59, [(4.45, (-2.6, 2.9, -20.6), (-4.2, 2.3, -15.4), 44), (7.5, (-3.4, 3.1, -21.2), (-4.3, 2.6, -14.2), 48),
                    (10.5, (-5.2, 3.6, -22.6), (-4.5, 3.0, -13.0), 52)]),
    S("masuk", 10.25, [(10.1, (8.6, 3.2, 19.9), (-1.6, 2.4, 18.0), 42), (12.6, (10.8, 3.15, 20.3), (-1.2, 2.4, 18.0), 40)],
      light="depan", shadow=FRONT),
    S("lori", 12.4, [(12.25, (-8.0, 3.6, -28.5), (6.0, 1.8, -19.5), 50), (14.8, (-7.0, 4.0, -28.0), (6.0, 1.4, -18.0), 48)],
      shadow=((4, 0, -20), 30)),
    S("tukang", 14.6, [(14.45, (9.0, 3.0, -21.0), (1.2, 1.5, -13.0), 50), (16.5, (8.4, 3.2, -20.2), (1.2, 1.6, -13.0), 48)]),
    S("naik", 16.3, [(16.15, (-6.6, 1.2, -15.9), (-0.5, 3.6, -14.8), 62), (19.6, (-6.9, 1.0, -16.1), (-0.5, 6.0, -14.6), 66)]),
    S("licin", 19.42, [(19.27, (8.6, 3.2, -19.6), (0.5, 4.2, -12.6), 56), (23.8, (7.2, 3.4, -18.2), (0.5, 4.4, -12.6), 54)]),
    S("merah", 23.58, [(23.43, (-6.0, 3.2, -19.0), (-0.6, 3.4, -14.8), 50), (24.5, (-5.5, 3.1, -18.5), (-0.4, 3.0, -14.8), 48),
                       (25.4, (-1.9, 3.0, -15.6), (0.0, 3.0, -14.8), 42), (26.6, (-1.8, 2.7, -15.4), (0.0, 2.7, -14.6), 40),
                       (27.4, (-3.0, 6.6, -14.2), (0.2, 9.0, -13.2), 44), (28.3, (-3.2, 6.5, -14.0), (0.2, 9.0, -13.2), 44)],
      fast=((24.6, 25.5), (26.7, 27.5)), sd=0.25),
    S("tegur", 28.14, [(28.0, (6.2, 3.4, 16.2), (-1.0, 2.6, 14.0), 44), (29.6, (5.6, 3.35, 15.9), (-1.0, 2.65, 14.0), 42),
                       (32.1, (5.0, 3.3, 15.6), (-1.0, 2.7, 14.0), 38)], light="depan", shadow=FRONT),
    S("kuaci", 31.98, [(31.83, (-3.8, 3.4, 15.8), (2.9, 2.5, 13.5), 42), (34.1, (-3.4, 3.3, 15.6), (2.9, 2.55, 13.5), 40)],
      light="depan", shadow=FRONT),
    S("sukahati", 34.0, [(33.85, (-0.4, 3.1, 15.6), (2.9, 2.75, 13.55), 36), (36.25, (0.0, 3.05, 15.3), (2.9, 2.8, 13.55), 32)],
      light="depan", shadow=FRONT),
    S("hujan", 36.1, [(35.95, (-6.6, 2.0, -15.9), (-0.5, 5.6, -13.0), 58), (38.9, (-6.3, 2.3, -15.6), (-0.3, 4.6, -13.0), 58)],
      light="hujan"),
    S("kelupas", 38.75, [(38.6, (-7.2, 3.0, -8.7), (-0.3, 2.6, -10.6), 56), (42.0, (-5.6, 2.9, -8.8), (-0.3, 2.4, -10.9), 50)],
      light="mendung", shadow=((-4, 0, -10), 20)),
    S("matahari", 41.85, [(41.7, (-8.3, 3.4, -8.6), (-3.8, 2.5, -13.0), 54), (44.15, (-8.2, 3.3, -8.7), (-3.8, 2.5, -13.0), 52)],
      light="mendung", shadow=((-4, 0, -10), 20)),
    S("aduan", 44.0, [(43.85, (-5.8, 3.1, -8.4), (-4.4, 2.6, -11.4), 52), (47.95, (-5.6, 3.0, -8.5), (-4.4, 2.65, -11.4), 48)],
      light="mendung", shadow=((-4, 0, -10), 20)),
    S("senyap", 47.8, [(47.65, (-14.0, 7.5, -27.0), (-1.0, 5.4, -13.5), 50), (49.6, (-13.2, 7.0, -26.0), (-1.0, 5.4, -13.5), 50)],
      light="mendung", shadow=((-4, 0, -15), 34)),
    S("info", 49.42, [(49.27, (-6.6, 3.4, -21.8), (-2.2, 3.5, -15.2), 52), (53.5, (-5.6, 3.2, -21.0), (-2.4, 3.3, -15.4), 50)],
      light="redup"),
    S("tuntut", 53.34, [(53.19, (-3.0, 2.8, -9.2), (-0.26, 2.2, -11.2), 50), (57.33, (-2.4, 2.6, -9.4), (-0.26, 2.1, -11.3), 46)],
      light="redup", shadow=((-4, 0, -10), 20)),
    S("gambar", 57.18, [(57.03, (-0.7, 3.0, -8.4), (-2.3, 2.4, -12.0), 56), (59.75, (-0.75, 3.0, -8.5), (-2.3, 2.4, -12.0), 54)],
      light="redup", shadow=((-4, 0, -10), 20)),
    S("tapi", 59.6, [(59.45, (-8.0, 2.4, -21.5), (-1.5, 5.0, -14.0), 58), (64.2, (-7.0, 2.5, -20.5), (-1.5, 5.0, -14.0), 56)],
      light="redup"),
    S("mural", 64.02, [(63.87, (-9.0, 3.6, -22.4), (-0.5, 5.0, -14.0), 60), (66.1, (-8.6, 3.6, -22.0), (-0.5, 5.0, -14.0), 60)],
      light="redup"),
    S("korang", 65.98, [(65.83, (-5.6, 3.1, -20.4), (-3.3, 2.9, -15.3), 44), (69.2, (-5.3, 3.05, -19.8), (-3.3, 2.95, -15.3), 40)],
      light="redup"),
]

cues = (
    [(0.1, "rumble"), (2.2, "pass"), (3.45, "thump"), (4.6, "wind")]
    + [(8.95, "chime"), (10.3, "pass")] + [(10.25 + j / 2.3, "step") for j in range(4)]
    + [(12.4, "rumble"), (13.55, "thump"), (13.6, "crack")]
    + [(14.75 + 0.42 * j, "thump") for j in range(5)]
    + [(16.75 + 0.3 * j, "click") for j in range(7)] + [(16.8, "rumble"), (18.9, "thump")]
    + [(19.42, "pass"), (20.15, "wind"), (21.15, "wind"), (22.21, "click"), (22.45, "click"), (22.7, "click")]
    + [(23.58, "pass"), (24.6, "thump"), (25.65, "click"), (26.9, "thump")]
    + [(28.14, "pass"), (29.3, "click"), (30.9, "click"), (32.7, "click"), (33.5, "click"), (34.0, "thump")]
    + [(36.1, "wind"), (36.22, "crack"), (37.6, "crack"), (38.0, "rumble")]
    + [(39.8 + 0.07 * j, "click") for j in range(0, 10, 2)] + [(41.0, "pass"), (43.3, "click")]
    + [(44.1, "click"), (46.55, "chime"), (47.8, "wind")]
    + [(51.5, "chime"), (55.6, "chime"), (57.55, "click"), (58.35, "click")]
    + [(60.86, "chime"), (63.08, "chime"), (64.3, "pass"), (64.4, "chime"), (65.98, "thump"), (67.7, "chime")]
)

scene = Scene(
    length=69.0,
    shots=shots,
    world=world,
    animate=animate,
    cast=CAST,
    cues=sorted(cues),
    shader=Path(__file__).with_name("taman.glsl").read_text(encoding="utf-8"),
)
