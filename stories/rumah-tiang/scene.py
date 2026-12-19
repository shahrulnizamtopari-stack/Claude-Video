"""Rumah Atas Kaki: the full Short, keyed to the supplied voiceover (words.json)."""

from math import atan2, cos, exp, pi, sin
from pathlib import Path

import numpy as np

import engine.renderer as _renderer
from engine.animation import gesture, steps, walk
from engine.camera import Shot
from engine.characters import CharacterSpec, _material, pose
from engine.core import Mesh, V, ease, eye3, lathe, lerp, normals, roll, rot, roundmesh, tilt, unit, up
from engine.environments import terrain
from engine.lighting import SUNS
from engine.scene import Scene

# ---------------------------------------------------------------- materials (painted by kampung.glsl)
TIMBER, ZINC, RIVER, FROND, TRUNK, WHITE, PELIKAT_G, PELIKAT_B = 81, 82, 83, 84, 85, 86, 87, 88
STRAW, DARK, HANDLE, IRON, STONE, COCONUT, WOOD, INK = 89, 90, 91, 92, 93, 94, 44, 3
GLASS, TILE, MARBLE, SOFA, COOL, WARM, CHICKEN, SHADES = 95, 96, 97, 98, 99, 100, 101, 102
SCREEN, BANANA, YELLOW, BLUE, LEATHER, RED, BRASS, SIGN = 103, 104, 105, 106, 107, 108, 48, 50

# ---------------------------------------------------------------- lights (extra presets for the renderer)
SUNS["golden"] = ((-0.78, 0.40, 0.48), 0.55, 0.0)
SUNS["stormy"] = ((-0.45, 0.85, 0.28), 0.0, 0.9)
SUNS["calm"] = ((-0.45, 0.85, 0.28), 0.0, 0.55)
SUNS["evening"] = ((0.62, 0.42, 0.66), 0.7, 0.08)

STRIKES = [9.18, 24.92, 27.05, 31.95, 35.45, 38.32]


def flash(t):
    return sum(exp(-(((t - s) / 0.045) ** 2)) + 0.7 * exp(-(((t - s - 0.14) / 0.035) ** 2)) for s in STRIKES)


def storm_at(t, base):
    """Storm level over time; lightning is a brief drop of the storm darkening."""
    if 8.85 < t < 10.0:
        base = 0.5 * ease(8.9, 9.1, t) * (1 - ease(9.55, 9.95, t))
    elif 23.8 <= t < 25.2:
        base = 0.92 * ease(23.9, 25.0, t)
    return max(0.0, base - 0.8 * flash(t) * (base > 0.3))


_exposure = _renderer.Renderer._exposure


def _storm_exposure(self, t, weight):
    _, dawn, storm = SUNS[self.current.light]
    self.dawn, self.storm = dawn, storm_at(t, storm)
    return _exposure(self, t, weight)


_renderer.Renderer._exposure = _storm_exposure

# ---------------------------------------------------------------- cast
atuk = CharacterSpec("Atuk", "plain", skin="#e9b48c", body="#f3efe2", clothes="#2f7d55", hair="#f5f5f5",
                     hat="#f5f5f5", cheek="#e07f6c", ratio=1.05, band=(1.01, 1.09), expression="smile")
paklang = CharacterSpec("PakLang", "plain", skin="#d49a70", body="#f0862a", clothes="#6b4026", hair="#2a1a14",
                        hat="#2a1a14", cheek="#d9735f", ratio=1.07, band=(1.03, 1.11), expression="smile")
makcik = CharacterSpec("MakCik", "swept", skin="#e3a77f", body="#c4508a", clothes="#f2cf63", hair="#2b1720",
                       cheek="#e0707a", ratio=1.04, band=(1.0, 1.08), expression="smile")
abang = CharacterSpec("Abang", "plain", skin="#c98d63", body="#3d78c2", clothes="#25324f", hair="#1e1410",
                      cheek="#d06d5c", ratio=1.06, band=(1.02, 1.10), expression="smile")
datuk = CharacterSpec("Datuk", "swept", skin="#e6ae86", body="#5b2a86", clothes="#e8b84a", hair="#17100c",
                      cheek="#dd7a68", ratio=1.09, band=(1.05, 1.13), expression="smile")
CAST = (atuk, paklang, makcik, abang, datuk)

# ---------------------------------------------------------------- layout
F = 6.0          # main floor of the stilt house
FS = F - 0.45    # serambi floor
STAIR_X, STAIR_N, RUN = 2.5, 11, 0.58
BC = V(17.0, 0.0, 2.0)   # bungalow centre on the ground
PL = 0.45                # bungalow floor (plinth top)
ROOF_Y, ROOF_H = 3.85, 2.6
APEX = BC + V(0, ROOF_Y + ROOF_H, 0)


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ground(x, z):
    xr = -15.5 + 3 * np.sin(z * 0.05)
    h = -2.3 * (1 - sstep(3.6, 6.8, np.abs(x - xr)))
    r = np.hypot(x, z)
    lot = sstep(9, 14, np.hypot(x - 17, z - 6))
    h += sstep(16, 32, r) * lot * 0.35 * np.sin(x * 0.13 + z * 0.07)
    h += sstep(-55, -115, z) * (9 + 5 * np.sin(x * 0.045) + 3 * np.sin(x * 0.11 + 1))
    h += sstep(-26, -40, x) * 1.5
    return h


def gy(x, z):
    return float(ground(np.array(x, float), np.array(z, float)))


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


def merge(dst, src, pos=lambda p: p, nrm=lambda n: n):
    if not src.count:
        return
    v = np.concatenate(src.v).copy()
    v[:, :3] = pos(v[:, :3])
    v[:, 3:6] = unit(nrm(v[:, 3:6]))
    dst.v.append(v.astype("f4"))
    dst.i.append(np.concatenate(src.i) + dst.count)
    dst.count += src.count


# ---------------------------------------------------------------- world
def palm(m, base, h, lean, phase):
    d = V(cos(lean), 0, sin(lean))
    s = np.linspace(0, 1, 18)
    spine = base[None] + up[None] * (h * s[:, None]) + d[None] * (0.16 * h * s[:, None] ** 2)
    ang = np.linspace(0, 2 * pi, 11)
    rad = 0.34 - 0.13 * s
    tang = unit(np.gradient(spine, axis=0))
    side = unit(np.cross(tang, V(0, 0, 1)))
    other = np.cross(side, tang)
    ring = side[:, None] * np.sin(ang)[None, :, None] + other[:, None] * np.cos(ang)[None, :, None]
    m.add(spine[:, None] + rad[:, None, None] * ring, TRUNK, n=ring)
    top = spine[-1]
    for i in range(10):
        a = i * 2 * pi / 10 + phase + 0.2 * sin(i * 2.3)
        fd = V(cos(a), 0, sin(a))
        sd = unit(np.cross(fd, up))
        L = h * (0.42 + 0.06 * sin(i * 1.7 + phase))
        u = np.linspace(0, 1, 14)[:, None]
        mid = top + fd * (L * u) + up * (L * (0.55 * u - 1.05 * u**2))
        w = 0.62 * np.sin(pi * u**0.75)
        rows = np.stack((mid - sd * w - up * 0.1 * w, mid + up * 0.08 * w, mid + sd * w - up * 0.1 * w), 1)
        m.add(rows, FROND, c=i % 3, closed=False)
    for j in range(4):
        a = j * pi / 2 + phase
        m.ball(top + V(0.32 * cos(a), -0.38, 0.32 * sin(a)), 0.27, COCONUT)


def banana(m, base, h, phase):
    m.rod(base - up * 0.2, base + up * h, 0.2, TRUNK, 0, 10)
    top = base + up * h
    for i in range(7):
        a = i * 2 * pi / 7 + phase
        fd = V(cos(a), 0, sin(a))
        sd = unit(np.cross(fd, up))
        L = 2.6 + 0.4 * sin(i * 2.1 + phase)
        u = np.linspace(0, 1, 12)[:, None]
        mid = top + fd * (L * u) + up * (L * (0.9 * u - 1.1 * u**2) + 0.6 * u)
        w = 0.55 * np.sin(pi * u**0.6)
        rows = np.stack((mid - sd * w - up * 0.12 * w, mid, mid + sd * w - up * 0.12 * w), 1)
        m.add(rows, BANANA, closed=False)


def jar(m, o, s=1.0):
    solid(m, o, s * np.array([0.3, 0.5, 0.62, 0.55, 0.35, 0.36, 0.01]),
          s * np.array([0, 0.25, 0.7, 1.1, 1.35, 1.45, 1.45]), COCONUT, w=0.03)


def house(m):
    def box(x, y, z, sx, sy, sz, k, c=0, R=eye3):
        m.box(V(x, y, z), V(sx, sy, sz), k, c, R)

    posts = [(x, z) for x in (-4.6, -1.55, 1.55, 4.6) for z in (-3.6, 0, 3.6)]
    posts += [(-4.6, 7.25), (-1.55, 7.25), (1.35, 7.25), (3.65, 7.25), (4.6, 7.25)]
    for x, z in posts:
        top = F if z < 5 else FS
        m.rod(V(x, -0.1, z), V(x, top, z), 0.19, TIMBER, 0, 10)
        box(x, 0.16, z, 0.62, 0.32, 0.62, STONE)
    box(0, F - 0.28, 0, 10.3, 0.56, 8.3, TIMBER)
    box(0, FS - 0.12, 5.85, 10.2, 0.24, 3.5, WOOD, 0.7)
    box(0, FS - 0.42, 5.85, 10.3, 0.36, 3.55, TIMBER)
    box(0, F + 2.2, 0, 10, 4.4, 8, WOOD, 0.45)
    for x in np.arange(-4.5, 4.6, 0.9):
        for z in (-4.03, 4.03):
            box(x, F + 2.2, z, 0.11, 4.4, 0.08, TIMBER)
    for z in np.arange(-3.6, 3.7, 0.9):
        for x in (-5.03, 5.03):
            box(x, F + 2.2, z, 0.08, 4.4, 0.11, TIMBER)
    for y in (F + 0.12, F + 4.3):
        box(0, y, 0, 10.16, 0.24, 8.16, TIMBER)
    box(0, F + 1.55, 4.05, 1.6, 3.1, 0.06, DARK)
    for sx in (-3.0, 3.0):
        box(sx, F + 2.2, 4.06, 1.5, 1.9, 0.06, DARK)
        for d in (-1, 1):
            box(sx + d * 1.18, F + 2.2, 4.1, 0.72, 1.9, 0.07, WOOD, 0.95)
        box(sx, F + 1.18, 4.12, 1.9, 0.14, 0.2, TIMBER)
    for sz in (-1.8, 1.8):
        for sxw in (-5.06, 5.06):
            box(sxw, F + 2.2, sz, 0.06, 1.9, 1.5, DARK)
    rail_y = FS + 1.05
    for a, b in ((-5.0, 1.35), (3.65, 5.0)):
        box((a + b) / 2, rail_y, 7.45, b - a, 0.12, 0.18, WOOD, 0.9)
        for x in np.arange(a + 0.2, b, 0.38):
            box(x, FS + 0.52, 7.45, 0.09, 1.0, 0.09, TIMBER)
    for sx in (-5.0, 5.0):
        box(sx, rail_y, 5.85, 0.18, 0.12, 3.5, WOOD, 0.9)
        for z in np.arange(4.3, 7.4, 0.38):
            box(sx, FS + 0.52, z, 0.09, 1.0, 0.09, TIMBER)
    for x in (-5.0, 1.35, 3.65, 5.0):
        m.rod(V(x, FS, 7.45), V(x, 9.25, 7.45), 0.11, TIMBER, 0, 8)
    # little gate at the top of the stairs
    for d in (-1, 1):
        box(STAIR_X + d * 0.57, FS + 0.5, 7.45, 1.08, 0.9, 0.07, WOOD, 0.85)
    for i in range(1, STAIR_N):
        y = FS - i * FS / STAIR_N
        box(STAIR_X, y - 0.06, 7.6 + (i - 0.5) * RUN, 2.0, 0.12, RUN + 0.06, WOOD, 0.8)
    length = np.hypot(FS, STAIR_N * RUN)
    R = tilt(atan2(FS, STAIR_N * RUN))
    for sx in (STAIR_X - 1.05, STAIR_X + 1.05):
        box(sx, FS / 2 - 0.15, 7.6 + STAIR_N * RUN / 2, 0.14, 0.4, length, TIMBER, 0, R)
        box(sx, FS / 2 + 1.0, 7.6 + STAIR_N * RUN / 2, 0.12, 0.12, length, WOOD, 0.9, R)
        for i in range(2, STAIR_N, 3):
            z = 7.6 + i * RUN
            y = FS - i * FS / STAIR_N
            box(sx, y + 0.5, z, 0.09, 1.0, 0.09, TIMBER)
    th = 0.72
    wall_top = F + 4.4
    ridge = wall_top + 5 * np.tan(th)
    for s in (-1, 1):
        ex, ey = s * 6.1, wall_top - 1.1 * np.tan(th)
        cx, cy = ex / 2, (ey + ridge) / 2
        L = np.hypot(ex, ridge - ey) + 0.2
        box(cx, cy + 0.08, 0, L, 0.16, 10.0, ZINC, 0, roll(-s * th))
        box(cx, cy - 0.05, 0, L, 0.1, 9.9, TIMBER, 0, roll(-s * th))
        for z in (-5.0, 5.0):
            box(cx, cy + 0.02, z, L, 0.3, 0.14, WHITE, 0, roll(-s * th))
    box(0, ridge + 0.12, 0, 0.5, 0.3, 10.1, ZINC)
    for z in (-4.02, 4.02):
        tri(m, V(-5, wall_top, z), V(5, wall_top, z), V(0, ridge, z), WOOD)
        zz = z + np.sign(z) * 0.06
        for x in np.arange(-4.2, 4.3, 0.6):
            hgt = (ridge - wall_top) * (1 - abs(x) / 5) - 0.1
            box(x, wall_top + hgt / 2, zz, 0.09, hgt, 0.06, TIMBER)
        tri(m, V(-1.0, ridge - 2.6, zz + np.sign(z) * 0.02), V(1.0, ridge - 2.6, zz + np.sign(z) * 0.02),
            V(0, ridge - 1.2, zz + np.sign(z) * 0.02), DARK)
    phi = atan2(1.15, 4.3)
    box(0, F + 3.5, 6.05, 10.7, 0.14, 4.45, ZINC, 0, tilt(phi))
    box(0, F + 3.36, 6.05, 10.6, 0.1, 4.4, TIMBER, 0, tilt(phi))


RIDGE_Y = F + 4.4 + 5 * np.tan(0.72)


def world(m):
    terrain(m, np.linspace(-80, 60, 141), np.linspace(-170, 50, 190), ground)
    q = np.array([[[-90, -0.95, -180], [70, -0.95, -180]], [[-90, -0.95, 60], [70, -0.95, 60]]], float)
    m.add(q, RIVER, n=np.broadcast_to(up, q.shape).copy(), closed=False)
    hm = Mesh()
    house(hm)
    merge(m, hm)
    # neighbours along the river, for the closing aerial shot
    for x, z, yaw, s in ((-31, -16, 0.7, 0.8), (-31, 3, -0.5, 0.8), (6, -36, 0.25, 0.85),
                         (-6, -55, -0.3, 0.85), (-27, -44, 0.9, 0.75), (-38, 30, 2.9, 0.8)):
        R = rot(yaw)
        o = V(x, gy(x, z), z)
        merge(m, hm, lambda p, R=R, o=o, s=s: (p * s) @ R.T + o, lambda n, R=R: n @ R.T)
    rng = np.random.default_rng(11)
    spots = [(-9, 5, 11), (-11.5, -4, 13), (8.5, 10, 10), (10.5, -4, 12), (7.5, -13, 13), (-7, -15, 11),
             (25, 16, 12), (-8, -9, 12), (24, -5, 13), (-3, -24, 14), (13, -28, 12),
             (-24, 8, 12), (-25, -14, 11), (-31, 31, 13), (27, 24, 12), (-16, 36, 11), (-10, 30, 13)]
    for i, (x, z, h) in enumerate(spots):
        palm(m, V(x, gy(x, z) - 0.1, z), h, rng.uniform(0, 2 * pi), i * 0.7)
    for i in range(40):
        x, z = rng.uniform(-60, 50), rng.uniform(-110, -32)
        palm(m, V(x, gy(x, z) - 0.1, z), rng.uniform(10, 15), rng.uniform(0, 6), i)
    for i, (x, z) in enumerate(((-6.5, -6.5), (6.5, -7.5), (-3, -9.5), (9, -2), (-8, 1))):
        banana(m, V(x, 0, z), 2.6 + 0.4 * sin(i), i * 1.3)
    jar(m, V(4.4, 0, 12.6))
    jar(m, V(0.7, 0, 12.2), 0.8)
    # ampaian with kain on the left of the house
    a, b = V(-8.0, 0, 10.5), V(-13.5, 0, 8.5)
    for p in (a, b):
        m.rod(p, p + up * 3.2, 0.08, TIMBER, 0, 8)
    m.rod(a + up * 3.1, b + up * 3.1, 0.02, DARK, 0, 6)
    d = unit(b - a)
    for j, k in enumerate((RED, BLUE, YELLOW, WHITE, PELIKAT_G, RED)):
        p = a + d * (0.6 + j * 0.85) + up * (3.1 - 0.6)
        m.box(p, V(0.72, 1.1 + 0.15 * sin(j * 3), 0.03), k, 0, rot(atan2(d[0], d[2]) + pi / 2))
    for x, z, s in ((-5.6, 9, 0.8), (6.0, 9.5, 0.9), (-6.5, -2, 1.0), (6.2, 3, 0.8), (-3.5, 11.5, 0.6)):
        m.ball(V(x, 0.3 * s, z), (1.1 * s, 0.8 * s, 1.0 * s), FROND)


# ---------------------------------------------------------------- props
def sarong(m, head, yaw, k):
    B = rot(yaw)
    hip = head - B @ V(0, 1.49, 0.082)
    w = 0.36 * 1.06
    q = lathe(w * np.array([0.82, 0.97, 1.06, 1.08, 1.06]), [-0.02, 0.06, 0.2, 0.36, 0.44], 33)
    q[:, :, 2] *= 0.84
    p = q @ B.T + hip
    nrm = normals(p)
    m.add(p, k, n=nrm, uv=q)
    m.add(p + 0.022 * nrm, INK, n=nrm)


def kopiah(m, head, H):
    solid(m, head, [0.005, 0.42, 0.425, 0.39, 0.005], [0.24, 0.24, 0.40, 0.49, 0.5], WHITE, H)


def songkok(m, head, H):
    solid(m, head, [0.005, 0.43, 0.43, 0.005], [0.22, 0.22, 0.58, 0.58], DARK, H)


def misai(m, head, H):
    blob(m, head + H @ V(0, -0.135, 0.47), V(0.12, 0.034, 0.05), WHITE, H, 0.014)


def shades(m, head, H, tilt_=0.0):
    R = H @ roll(tilt_)
    for d in (-1, 1):
        blob(m, head + R @ V(0.17 * d, -0.02, 0.47), V(0.15, 0.1, 0.03), SHADES, R, 0.012)
    m.rod(head + R @ V(-0.05, 0.0, 0.5), head + R @ V(0.05, 0.0, 0.5), 0.015, SHADES, 0, 6)


def straw_hat(m, o, R):
    solid(m, o, [0.005, 0.86, 0.86, 0.42, 0.41, 0.3, 0.005], [0.0, 0.0, 0.05, 0.08, 0.34, 0.42, 0.42], STRAW, R)


def belly(m, spec, head, yaw, expression, size=(0.38, 0.4, 0.3)):
    B = rot(yaw)
    hip = head - B @ V(0, 1.49, 0.082)
    _, slot = _material(m, spec, expression)
    q = roundmesh(18, 12)
    size = V(*size)
    p = (q * size) @ B.T + hip + B @ V(0, 0.46, 0.14)
    m.add(p, 5, slot, n=unit(q / size) @ B.T, uv=q * 0.25 + V(0, 0.5, 0))


def hammer(m, hand, shoulder):
    d = unit(hand - shoulder + V(0, 0.15, 0))
    head = hand + d * 0.42
    m.rod(hand - d * 0.08, head, 0.035, HANDLE, 0, 8)
    side = unit(np.cross(d, V(1, 0, 0)))
    m.rod(head - side * 0.14, head + side * 0.12, 0.07, IRON, 0, 10)


def phone(m, hand, facing, lit=True):
    R = rot(facing)
    obox(m, hand + R @ V(0, 0.18, 0.02), (0.2, 0.36, 0.03), DARK, R, 0.012)
    m.box(hand + R @ V(0, 0.18, -0.01), V(0.17, 0.31, 0.02), SCREEN if lit else DARK, 0, R)


def cup(m, hand, t, steam=True):
    solid(m, hand + V(0, 0.02, 0.05), [0.005, 0.1, 0.12, 0.13, 0.005], [0, 0, 0.18, 0.2, 0.2], WHITE, w=0.012)
    if steam:
        u = (np.arange(14) / 14 + t * 0.6) % 1
        m.air.emit(hand + np.stack((0.05 * np.sin(9 * u + t), 0.3 + 0.9 * u, 0.05 + 0.04 * np.cos(7 * u)), 1),
                   0.05 + 0.12 * u, 0.22 * (1 - u), 2, u)


def suitcase(m, hand, yaw):
    R = rot(yaw)
    obox(m, hand + R @ V(0, -0.42, 0), (0.75, 0.55, 0.25), LEATHER, R, 0.018)
    m.rod(hand + R @ V(-0.15, -0.13, 0), hand + R @ V(0.15, -0.13, 0), 0.025, DARK, 0, 6)


def chicken(m, o, yaw, t, phase):
    R = rot(yaw)
    peck = max(0.0, sin(t * 3.1 + phase)) ** 6
    blob(m, o + R @ V(0, 0.55, 0), (0.3, 0.27, 0.4), CHICKEN, R)
    blob(m, o + R @ V(0, 0.75, -0.36), (0.12, 0.24, 0.1), CHICKEN, R @ tilt(-0.5))
    hd = o + R @ V(0, 0.95 - 0.55 * peck, 0.36 + 0.12 * peck)
    blob(m, hd, (0.15, 0.15, 0.15), CHICKEN, R)
    blob(m, hd + R @ V(0, 0.14, 0.02), (0.03, 0.08, 0.09), RED, R, 0.008)
    solid(m, hd + R @ V(0, -0.02, 0.12), [0.05, 0.001], [0, 0.12], YELLOW, R @ tilt(pi / 2), 8, 0.008)
    for d in (-1, 1):
        m.rod(o + R @ V(0.1 * d, 0.0, 0.02), o + R @ V(0.1 * d, 0.35, 0), 0.025, YELLOW, 0, 6)


def flock(m, t):
    for i, (x, z, yaw) in enumerate(((4.3, 15.5, -2.4), (5.6, 14.2, 0.6), (-1.0, 15.8, 1.9))):
        wander = 0.25 * sin(t * 0.7 + i)
        chicken(m, V(x + wander, 0, z + 0.2 * cos(t * 0.5 + i)), yaw + 0.4 * sin(t * 0.9 + i), t, i * 2.1)


# ---------------------------------------------------------------- the bungalow (dynamic so it can appear)
def bungalow(m, t):
    if t < BUILD:
        return
    b = Mesh()

    def box(x, y, z, sx, sy, sz, k, c=0, R=eye3):
        b.box(BC + V(x, y, z), V(sx, sy, sz), k, c, R)

    box(0, PL / 2, 1.05, 9.6, PL, 9.7, STONE)
    box(0, PL + 1.7, 0.0, 9.0, 3.4, 7.0, WHITE)
    box(0, PL + 3.45, 0, 9.3, 0.25, 7.3, WHITE)
    # porch: marble floor, columns, roof
    box(0, PL + 0.05, 4.65, 6.2, 0.12, 2.5, MARBLE)
    for x in (-2.4, -0.8, 0.8, 2.4):
        b.rod(BC + V(x, PL, 5.6), BC + V(x, PL + 3.35, 5.6), 0.2, WHITE, 0, 14)
        box(x, PL + 0.12, 5.6, 0.55, 0.24, 0.55, WHITE)
        box(x, PL + 3.25, 5.6, 0.6, 0.2, 0.6, WHITE)
    box(0, PL + 3.55, 4.6, 6.8, 0.32, 2.8, WHITE)
    box(0, PL + 3.78, 4.6, 7.0, 0.14, 3.0, BRASS)
    # door
    op = ease(32.6, 33.1, t) if 32.0 < t < 41.8 else 0.0
    box(0, PL + 1.35, 3.53, 1.9, 2.7, 0.05, DARK)
    for d in (-1, 1):
        hinge = V(0.95 * d, PL + 1.35, 3.56)
        R = rot(-d * 1.6 * op)
        b.box(BC + hinge + R @ V(-0.47 * d, 0, 0), V(0.92, 2.65, 0.09), TIMBER, 0, R)
        b.ball(BC + hinge + R @ V(-0.8 * d, 0, 0.08), 0.06, BRASS)
    # windows
    for x in (-3.0, 3.0):
        box(x, PL + 1.9, 3.52, 1.5, 1.8, 0.06, GLASS)
        box(x, PL + 1.9, 3.5, 1.75, 2.05, 0.04, BRASS)
        box(x, PL + 0.92, 3.6, 1.9, 0.12, 0.22, WHITE)
    for z in (-0.5, 2.0):
        box(4.53, PL + 1.9, z, 0.06, 1.8, 1.4, GLASS)
        box(-4.53, PL + 1.9, z, 0.06, 1.8, 1.4, GLASS)
    # pavilion roof (four flat faces)
    hx, hz = 5.2, 4.3
    base_y = ROOF_Y
    corners = [V(-hx, base_y, -hz), V(hx, base_y, -hz), V(hx, base_y, hz), V(-hx, base_y, hz)]
    apex = V(0, ROOF_Y + ROOF_H, 0)
    for i in range(4):
        tri(b, BC + corners[i], BC + corners[(i + 1) % 4], BC + apex, TILE)
    box(0, base_y - 0.08, 0, 2 * hx + 0.1, 0.16, 2 * hz + 0.1, WHITE)
    # fence
    for x in np.arange(-5.0, 5.01, 0.9):
        if abs(x) < 1.6:
            continue
        box(x, 0.55, 9.0, 0.16, 1.1, 0.16, WHITE)
    for a0, a1 in ((-5.0, -1.6), (1.6, 5.0)):
        for y in (0.4, 0.95):
            box((a0 + a1) / 2, y, 9.0, a1 - a0, 0.1, 0.08, WHITE)
    for x in (-5.0, 5.0):
        for z in np.arange(4.4, 9.0, 0.9):
            box(x, 0.55, z, 0.16, 1.1, 0.16, WHITE)
        for y in (0.4, 0.95):
            box(x, y, 6.7, 0.08, 0.1, 4.6, WHITE)
    for d in (-1, 1):
        box(1.6 * d, 0.7, 9.0, 0.32, 1.4, 0.32, WHITE)
        b.ball(BC + V(1.6 * d, 1.5, 9.0), 0.2, BRASS)
    # aircond units on the right wall
    for j, z in enumerate((-1.2, 0.8, 2.8)):
        s = pop(t - AC[j]) if t > AC[j] else 0.0
        if s <= 0.01:
            continue
        c = BC + V(4.72, PL + 2.6, z)
        R = eye3
        b.box(c, V(0.32, 0.62, 1.0) * s, WHITE, 0, R)
        for k in range(4):
            b.box(c + V(0.17, -0.18 + 0.09 * k, 0) * s, V(0.02, 0.03, 0.85) * s, DARK, 0, R)
        b.box(c + V(0.17, 0.2, 0.36) * s, V(0.03, 0.05, 0.05) * s, SCREEN if t > 27.16 else DARK, 0, R)
    s = pop(t - BUILD, 0.55)
    squash = V(1.0 + 0.12 * (1 - s), s, 1.0 + 0.12 * (1 - s))
    merge(m, b, lambda p: (p - BC) * squash + BC, lambda n: n / squash)


BUILD = 17.26
AC = (20.5, 20.9, 21.46)


def pop(dt, dur=0.35):
    if dt <= 0:
        return 0.0
    x = min(dt / dur, 1.0)
    return min(1.0, x) + 0.18 * sin(pi * min(dt / (dur * 1.6), 1.0)) * (1 - min(dt / (dur * 2.2), 1.0))


def sofa(m, o, yaw, tilt_a):
    R = rot(yaw) @ roll(tilt_a)
    obox(m, o + R @ V(0, 0.25, 0), (2.2, 0.5, 0.95), SOFA, R)
    obox(m, o + R @ V(0, 0.75, -0.36), (2.2, 0.7, 0.26), SOFA, R)
    for d in (-1, 1):
        obox(m, o + R @ V(1.0 * d, 0.6, 0), (0.25, 0.42, 0.95), SOFA, R)
    for d in (-1, 1):
        for e in (-1, 1):
            m.box(o + R @ V(0.95 * d, -0.06, 0.38 * e), V(0.1, 0.14, 0.1), HANDLE, 0, R)


# ---------------------------------------------------------------- flood, rain, arrows, fan
def level(t):
    if t < 25.2 or t >= 48.75:
        return None
    if t < 27.7:
        return lerp(-0.7, -0.35, ease(25.2, 27.7, t))
    if t < 30.15:
        return lerp(0.1, 0.62, ease(27.8, 29.7, t))
    if t < 32.1:
        return lerp(1.05, 1.25, ease(30.2, 31.5, t))
    if t < 36.35:
        return lerp(1.95, 2.25, ease(32.1, 34.5, t))
    return 2.6


def flood(m, t, lv):
    q = np.array([[[-90, lv, -180], [70, lv, -180]], [[-90, lv, 60], [70, lv, 60]]], float)
    m.add(q, RIVER, n=np.broadcast_to(up, q.shape).copy(), closed=False)
    if lv > 0.5:
        rng = np.random.default_rng(5)
        for j in range(14):
            x0, z0 = rng.uniform(-14, 26), rng.uniform(-30, 30)
            z = (z0 + t * 0.9 - (-30)) % 60 - 30
            p = V(x0 + 0.4 * sin(t * 0.7 + j), lv + 0.04 * sin(t * 2 + j), z)
            if j % 3:
                m.ball(p, 0.26, COCONUT)
            else:
                m.box(p, V(1.6, 0.12, 0.3), TIMBER, 0, rot(j + 0.2 * sin(t + j)))


def rain(m, t, heavy=1.0):
    n = int(1400 * heavy)
    a, b, c, d = np.random.default_rng(77).random((4, n))
    span = 18.0
    pos = np.stack((a * span + t * 2.2, b * span - t * 19.0, c * span), 1)
    base = m.eye + (pos - m.eye) % span - span * 0.5
    keep = np.linalg.norm(base - m.eye, axis=1) > 3.0
    base, d = base[keep], d[keep]
    for j in range(3):
        m.air.emit(base + V(0.035 * j, 0.2 * j, 0), 0.016 + 0.008 * d, 0.55 - 0.1 * j, 0, d)


def chevron(m, p, angle, size, k):
    R = roll(angle)
    for d in (-1, 1):
        m.box(p + R @ V(-0.25 * size, 0.22 * size * d, 0), V(0.75 * size, 0.16 * size, 0.08), k, 0,
              R @ roll(-d * 0.75))


def stream(m, t, path, k, start, count=7, speed=0.22, size=0.8):
    vis = ease(start, start + 0.4, t)
    if vis <= 0:
        return
    for j in range(count):
        s = (j / count + (t - start) * speed) % 1.0
        p, p2 = path(s), path(min(s + 0.01, 1.0))
        ang = atan2(p2[1] - p[1], p2[0] - p[0])
        fade = min(1.0, s * 6, (1 - s) * 6) * vis
        if fade > 0.05:
            chevron(m, p, ang, size * fade, k)


def water_path(s):
    return V(-6.5 + 13.0 * s, 2.9 + 0.12 * sin(s * 12), 8.2)


def cool_path(s):
    if s < 0.5:
        return V(-6.0 + 11.0 * s, 1.8, 8.3)
    u = (s - 0.5) / 0.5
    return V(-0.5 + 0.6 * u, 1.8 + 7.6 * u, 8.3 - 3.6 * min(1, u * 1.4))


def warm_path(s):
    return V(0.3 * sin(s * 6), RIDGE_Y + 0.3 + 4.5 * s, 0.0)


def fan(m, t, o, s):
    if s <= 0.01:
        return
    R = rot(pi / 2)  # faces +x

    def P(x, y, z):
        return o + (R @ V(x, y, z)) * s

    solid(m, P(0, 0, 0), np.array([0.01, 1.3, 1.25, 0.01]) * s, np.array([0, 0, 0.25, 0.3]) * s, IRON)
    m.rod(P(0, 0.2, 0), P(0, 3.2, 0), 0.14 * s, IRON, 0, 10)
    hub = P(0, 3.6, 0.35)
    blob(m, P(0, 3.6, -0.25), V(0.45, 0.45, 0.6) * s, IRON, R)
    spin = t * 14
    for j in range(3):
        a = spin + j * 2 * pi / 3
        blade = R @ (roll(a) @ V(0, 0.75, 0)) * s
        blob(m, hub + blade, V(0.42, 0.7, 0.06) * s, BLUE, R @ roll(a) @ tilt(0.25), 0.012)
    blob(m, hub + R @ V(0, 0, 0.08) * s, V(0.18, 0.18, 0.12) * s, WHITE, R)
    for ring in (0.25, 0.5):
        pts = [hub + R @ V(1.55 * cos(a), 1.55 * sin(a), ring - 0.3) * s for a in np.linspace(0, 2 * pi, 25)]
        for p0, p1 in zip(pts, pts[1:]):
            m.rod(p0, p1, 0.035 * s, IRON, 0, 5)
    for a in np.linspace(0, 2 * pi, 13)[:-1]:
        m.rod(hub + R @ V(0, 0, 0.3) * s, hub + R @ V(1.55 * cos(a), 1.55 * sin(a), 0.2) * s, 0.02 * s, IRON, 0, 4)


# ---------------------------------------------------------------- characters over time
HITS = [0.3, 0.9, 1.5]
TP = 9.85  # Pak Lang walks in


def atuk_anim(m, t):
    o = V(-1.2, FS, 6.55)
    sh = o + V(0.4, 2.3, 0.05)
    raised, hit = o + V(0.62, 2.75, 0.35), o + V(0.55, 1.32, 0.78)
    rest = o + V(-0.5, 1.22, 0.8)
    if t < 4.25:
        if t < 2.0:
            u = min(abs(t - h) for h in HITS)
            hand = lerp(hit, raised, min(1.0, (u / 0.3) ** 0.7))
        else:
            hand = lerp(hit, o + V(0.6, 2.35, 0.55), ease(2.0, 2.4, t))
        face = "determined" if t < 2.0 else "blink" if 3.0 < t < 3.12 else "smile"
        head, H = pose(m, t, atuk, o, 0, turn=0.06 * sin(t * 2), nod=0.12 - 0.2 * ease(2.0, 2.45, t),
                       hands=[rest, hand], id="atuk", expression=face)
        hammer(m, hand, sh)
    elif t < 38.9 or 48.75 <= t < 60.2:
        face = "blink" if (t % 4.1) < 0.12 else "smile"
        head, H = pose(m, t, atuk, o, 0, turn=0.25 * sin(t * 0.4), hands=[rest, o + V(0.5, 1.22, 0.8)],
                       id="atuk", expression=face)
    elif t < 48.75:
        sip = gesture(t, 40.85, 41.75)
        wave = gesture(t, 47.4, 48.6)
        hand = lerp(o + V(0.45, 1.55, 0.55), o + V(0.18, 2.55, 0.5), sip)
        face = "squint" if 40.95 < t < 41.6 else "blink" if (t % 3.7) < 0.12 else "smile"
        left = lerp(rest, o + V(-0.75, 2.9 + 0.12 * sin(t * 14), 0.4), wave)
        head, H = pose(m, t, atuk, o, 0, turn=0.15 * sin(t * 0.5), nod=-0.1 * sip, hands=[left, hand],
                       id="atuk", expression=face)
        cup(m, hand, t)
    else:  # the ending, at the gate with his coffee
        o = V(2.3, FS, 6.35)
        sip = gesture(t, 64.0, 65.2)
        hand = lerp(o + V(0.45, 1.55, 0.55), o + V(0.18, 2.55, 0.5), sip)
        face = "squint" if t > 64.55 else "neutral" if t > 62.9 else "smile"
        head, H = pose(m, t, atuk, o, 0, nod=0.08 - 0.12 * sip, hands=[o + V(-0.5, 1.22, 0.8), hand],
                       id="atuk", expression=face)
        cup(m, hand, t)
    kopiah(m, head, H)
    misai(m, head, H)
    sarong(m, head, 0, PELIKAT_G)


def pak_lang(m, t):
    tw = t - TP
    dt = min(1.0, max(0.0, tw - 0.55))
    clock = min(max(tw, 0), 0.55) + dt - 0.5 * dt**2
    look = ease(TP + 0.8, TP + 1.1, t)
    laugh = ease(13.55, 13.75, t)
    nod = -0.55 * look * (1 - laugh) + 0.12 * laugh * sin(t * 15)
    face = "surprised" if TP + 0.9 < t < TP + 1.6 else "squint" if laugh > 0.5 else "smile"
    if t < 13.45:
        yaw = pi
        head, H = walk(m, clock, paklang, V(1.0, 0, 20.3), yaw, stride=0.82, cadence=2.3,
                       nod=nod, wave=gesture(t, 11.5, 13.2), expression=face, id="paklang")
    else:
        yaw = -0.45
        head, H = pose(m, t, paklang, V(1.0, 0, 18.3), yaw, nod=-0.2 * laugh + nod,
                       bob=0.08 * abs(sin(t * 13 + 1.4)), id="paklang2", expression=face,
                       hands=[V(1.0, 0, 18.3) + rot(yaw) @ V(-0.42, 1.45, 0.42),
                              V(1.0, 0, 18.3) + rot(yaw) @ V(0.45, 1.5, 0.45)])
    belly(m, paklang, head, yaw, face)
    sarong(m, head, yaw, PELIKAT_B)
    fall = t - (TP + 1.05)
    if t >= 13.45:
        head, H = HAT_HEAD
    if fall <= 0:
        straw_hat(m, head + H @ V(0, 0.18, 0), H)
    else:
        start = head + H @ V(0, 0.18, 0)
        y = max(0.02, start[1] + 2.2 * fall - 7.5 * fall**2)
        travel = min(fall, 0.62)
        pos = V(start[0] + 0.3 * travel, y, start[2] + 2.1 * travel)
        spin = min(fall * 9, 4.4)
        straw_hat(m, pos, rot(spin) @ tilt(-0.6 * min(fall * 3, 1)) @ roll(0.3 * sin(fall * 6) * (y > 0.03)))


def _hat_head():
    m = Mesh()
    from engine.effects import Air
    m.eye, m.air = V(0, 2, 30), Air()
    return walk(m, 1.05, paklang, V(1.0, 0, 20.3), pi, stride=0.82, cadence=2.3, nod=-0.55,
                wave=gesture(13.44, 11.5, 13.2), expression="smile", id="paklang")


HAT_HEAD = _hat_head()


def laughers(m, t):
    k = ease(13.5, 13.7, t)
    for spec, o, yaw, phase, extra in ((makcik, V(-1.3, 0, 19.3), 0.75, 0.0, None),
                                       (abang, V(-2.8, 0, 18.5), 1.0, 0.7, songkok)):
        b = 0.09 * k * abs(sin(t * 13 + phase))
        head, H = pose(m, t, spec, o, yaw, nod=-0.25 * k + 0.1 * k * sin(t * 13 + phase), bob=b, id=spec.name,
                       expression="squint" if k > 0.5 else "smile",
                       hands=[o + rot(yaw) @ V(-0.5, 1.55 + 0.1 * k, 0.25 + 0.15 * k),
                              o + rot(yaw) @ V(0.5, 1.55 + 0.1 * k, 0.25 + 0.15 * k)])
        if extra:
            extra(m, head, H)


def photographers(m, t):
    for spec, o, yaw, phase in ((makcik, V(15.6, 0, 12.4), pi + 0.15, 0.0), (abang, V(19.3, 0, 12.2), pi - 0.2, 1.1),
                                (paklang, V(17.4, 0, 13.4), pi, 2.0)):
        R = rot(yaw)
        hand = o + R @ V(0.12, 2.75 + 0.05 * sin(t * 3 + phase), 0.55)
        head, H = pose(m, t, spec, o, yaw, nod=-0.05, id=spec.name + "f", expression="smile",
                       hands=[o + R @ V(-0.12, 2.7, 0.55), hand])
        phone(m, hand, yaw + pi)
        if spec is abang:
            songkok(m, head, H)
        if spec is paklang:
            belly(m, paklang, head, yaw, "smile")
            sarong(m, head, yaw, PELIKAT_B)
            straw_hat(m, head + H @ V(0, 0.18, 0), H)


def datuk_dress(m, head, H, yaw, face, glasses=True):
    belly(m, datuk, head, yaw, face, (0.42, 0.42, 0.34))
    if glasses:
        shades(m, head, H)


def datuk_anim(m, t):
    if 14.7 <= t < 19.25:   # arrives on foot, then admires the instant bungalow
        tw = t - 14.7
        dt = min(1.0, max(0.0, tw - 1.25))
        clock = min(tw, 1.25) + dt - 0.5 * dt**2
        if t < 16.95:
            yaw = -pi / 2
            head, H = walk(m, clock, datuk, V(23.5, 0, 12.6), yaw, stride=0.78, cadence=2.4,
                           turn=0.3 * sin(t * 2.4), id="datuk", expression="smile")
        else:
            yaw = pi + 0.25
            o = V(18.0, 0, 13.0)
            arms = ease(17.3, 17.6, t)
            R = rot(yaw)
            head, H = pose(m, t, datuk, o, yaw, nod=-0.15 * arms, id="datuk2", expression="smile",
                           hands=[o + R @ V(-0.8, 1.6 + 1.1 * arms, 0.3), o + R @ V(0.8, 1.6 + 1.1 * arms, 0.3)])
        datuk_dress(m, head, H, yaw, "smile")
    elif 19.25 <= t < 23.8:  # posing on the marble porch
        o = V(17.0, PL, 6.9)
        yaw = 0.0
        R = rot(yaw)
        thumbs = ease(19.4, 19.65, t)
        face = "smile" if (t % 2.3) > 0.12 else "blink"
        hip_l = o + R @ V(-0.55, 1.45, 0.25)
        head, H = pose(m, t, datuk, o, yaw, nod=0.05 * sin(t * 3), id="datuk3", expression=face,
                       hands=[hip_l, lerp(o + R @ V(0.55, 1.45, 0.25), o + R @ V(0.7, 2.6, 0.5), thumbs)])
        datuk_dress(m, head, H, yaw, face)
    elif 25.2 <= t < 27.7:  # remote control in the rain, dry under the porch
        o = V(18.2, PL, 6.7)
        yaw = 0.9
        R = rot(yaw)
        aim = ease(26.75, 27.0, t)
        hand = lerp(o + R @ V(0.5, 1.4, 0.3), o + R @ V(0.35, 2.35, 0.9), aim)
        head, H = pose(m, t, datuk, o, yaw, nod=-0.05, id="datuk4", expression="smile",
                       hands=[o + R @ V(-0.5, 1.3, 0.2), hand])
        m.box(hand + R @ V(0, 0.1, 0.1), V(0.1, 0.05, 0.3), DARK, 0, R @ tilt(-0.5))
        datuk_dress(m, head, H, yaw, "smile")
    elif 30.15 <= t < 32.1:  # knee deep on his porch
        o = V(16.6, PL, 6.9)
        yaw = 0.05
        R = rot(yaw)
        head, H = pose(m, t, datuk, o, yaw, nod=0.25, id="datuk5", expression="sad",
                       hands=[o + R @ V(-0.75, 2.2 + 0.08 * sin(t * 5), 0.3), o + R @ V(0.75, 2.2, 0.3)])
        datuk_dress(m, head, H, yaw, "sad")
    elif 36.35 <= t < 38.9:  # on the roof with his phone
        o = APEX + V(0, 0.22 - 1.36, 0.25)
        yaw = 0.0
        R = rot(yaw)
        feet = [(APEX + V(d * 0.35, -0.75, 1.3), 900 + d) for d in (-1, 1)]
        reach = 0.15 * sin(t * 2.2)
        phone_hand = o + R @ V(0.45 + reach, 3.35, 0.35)
        head, H = pose(m, t, datuk, o, yaw, nod=-0.35, feet=feet, id="datuk6", expression="sad",
                       hands=[o + R @ V(-0.55, 1.25, 0.35), phone_hand])
        phone(m, phone_hand, pi)
        datuk_dress(m, head, H, yaw, "sad")
    elif t >= 60.2:  # next season: soaked, climbing the stilt-house stairs with a suitcase
        if t < 62.8:
            phase = min((t - 60.2) * 4.2 + 4.6, STAIR_N - 1.0)

            def tread(j, d):
                i = max(0.0, STAIR_N - j)
                return V(STAIR_X + 0.19 * d, FS - i * FS / STAIR_N, 7.6 + (i - 0.5) * RUN - 0.05)

            feet = steps(phase, tread)
            o = tread(phase, 0)
            yaw = pi
            R = rot(yaw)
            knock = gesture(t, 61.7, 62.45)
            kn = o + R @ V(0.55, 2.1 + 0.18 * sin(t * 26) * knock, 0.75)
            hand = lerp(o + R @ V(0.55, 1.45, 0.2), kn, knock)
            head, H = pose(m, t, datuk, o, yaw, feet=feet, nod=0.1, lean=0.08, id="datuk7", expression="sad",
                           hands=[o + R @ V(-0.6, 1.4, 0.1), hand])
            suitcase(m, o + R @ V(-0.6, 1.4, 0.1), yaw)
        else:
            o = V(STAIR_X, FS - FS / STAIR_N, 7.6 + 0.5 * RUN)
            yaw = pi
            R = rot(yaw)
            plead = gesture(t, 62.9, 65.6)
            head, H = pose(m, t, datuk, o, yaw, nod=-0.18 * plead, id="datuk8", expression="sad",
                           hands=[o + R @ V(-0.6, 1.4, 0.1), o + R @ V(0.45, 1.9 + 0.25 * plead, 0.5)])
            suitcase(m, o + R @ V(-0.6, 1.4, 0.1), yaw)
        datuk_dress(m, head, H, yaw, "sad", glasses=False)
        shades(m, head, H, 0.35)
        u = (np.arange(16) / 16 + t * 1.3) % 1
        rng = np.random.default_rng(3)
        off = rng.uniform(-0.45, 0.45, (16, 2))
        m.air.emit(head - V(0, 0.4, 0) + np.stack((off[:, 0], -2.0 * u, off[:, 1]), 1), 0.02, 0.5 * (1 - u), 0, u)


def sofa_anim(m, t, lv):
    if not 32.1 <= t < 36.35:
        return
    s = ease(33.0, 35.2, t)
    p = lerp(BC + V(0, 0, 2.4), BC + V(0, 0, 8.2), s)
    yaw, tl = 0.0, 0.0
    if t > 35.35:
        u = t - 35.35
        p = p + V(-2.2 * u, 0, 1.6 * u)
        yaw = 1.8 * u
        tl = 0.12 * sin(u * 6)
    p[1] = lv - 0.25 + 0.06 * sin(t * 3.1)
    sofa(m, p, yaw, tl + 0.04 * sin(t * 2.3))


# ---------------------------------------------------------------- per-frame scene
def animate(m, t):
    lv = level(t)
    if lv is not None:
        flood(m, t, lv)
    if 25.2 <= t < 41.8:
        rain(m, t)
    elif 41.8 <= t < 48.75:
        rain(m, t, 0.35)
    atuk_anim(m, t)
    if 9.6 < t < 14.7:
        pak_lang(m, t)
    if 13.4 < t < 14.7:
        laughers(m, t)
    if 21.9 < t < 23.8:
        photographers(m, t)
    datuk_anim(m, t)
    if t < 23.8 or 48.75 <= t < 60.2 or t >= 60.2:
        flock(m, t)
    if 16.8 < t < 48.75:
        bungalow(m, t)
    sofa_anim(m, t, lv if lv is not None else 0)
    # explanation graphics
    if 43.0 <= t < 48.75:
        stream(m, t, water_path, COOL, 43.4, 8, 0.28, 1.3)
    if 48.75 <= t < 56.0:
        stream(m, t, cool_path, COOL, 50.4, 9, 0.2, 0.8)
        stream(m, t, warm_path, WARM, 52.2, 5, 0.3, 0.9)
    if 53.85 <= t < 56.0:
        s = pop(t - 53.97, 0.4)
        fan(m, t, V(-7.2, 0, 10.2), 1.4 * s)
        stream(m, t, lambda u: V(-5.2 + 4.8 * u, 5.0 + 0.2 * sin(u * 9), 10.4), COOL, 54.2, 5, 0.6, 0.7)
        b = pop(t - 55.2, 0.3)
        if b > 0.01:
            m.box(V(-6.0, 8.9, 10.6), V(3.4, 1.2, 0.12) * b, SIGN)
            m.box(V(-6.0, 8.9, 10.54), V(3.5, 1.3, 0.1) * b, INK)
    if 16.8 < t < 18.6:
        m.air.powder(BC + V(0, 0.4, 3.0), (t - BUILD) / 1.3, 5.5)
    for ft in (22.7, 23.0, 23.35):  # phone camera flashes
        a = exp(-(((t - ft) / 0.05) ** 2))
        if a > 0.02 and 21.95 < t < 23.8:
            for o in (V(15.4, 2.95, 11.9), V(19.0, 2.95, 11.7), V(17.3, 3.0, 12.9)):
                m.air.emit(o + np.array([[0, 0, 0], [0.05, 0.03, 0], [-0.04, 0.02, 0]]), 0.35 * a, 0.9 * a, 2, 0.5)


# ---------------------------------------------------------------- cameras (time = voiceover time)
def S(name, start, keys, light="golden", **kw):
    kw.setdefault("shadow", ((4, 0, 4), 34))
    kw.setdefault("sd", 0.3)
    return Shot(name, start, keys, light=light, **kw)


shots = [
    S("kaki", 0, [(-0.4, (0.4, 7.6, 12.6), (-1.15, 7.55, 6.4), 38), (1.95, (0.9, 7.45, 12.4), (-1.1, 7.45, 6.5), 37),
                  (3.5, (6.5, 0.9, 21.5), (0.2, 6.2, 2.0), 56), (4.6, (6.9, 0.8, 22.4), (0.2, 6.4, 1.8), 56)],
      sd=0.22, fast=((2.0, 3.4),)),
    S("sungai", 4.25, [(4.001, (-23.0, 3.6, 17.0), (-6.0, 3.2, 1.0), 52), (6.8, (-26.0, 9.5, 23.0), (-8.0, 1.0, -3.0), 52),
                       (10.2, (-25.0, 15.0, 27.0), (-13.0, -0.6, -6.0), 50)], sd=0.35),
    S("lalu", 9.9, [(9.6979, (2.6, 2.7, 12.2), (1.0, 2.6, 18.8), 44), (11.3, (2.3, 2.6, 13.2), (1.0, 2.7, 18.5), 44)]),
    S("dongak", 11.15, [(11.0058, (3.7, 0.75, 24.2), (0.6, 5.5, 6.0), 62), (13.6, (3.5, 0.6, 24.0), (0.2, 9.5, 2.0), 66)],
      sd=0.35),
    S("gelak", 13.45, [(13.301, (-0.2, 3.0, 30.0), (-0.6, 2.3, 18.6), 42), (14.9, (-0.5, 2.9, 28.8), (-0.6, 2.3, 18.6), 42)],
      sd=0.35),
    S("tiba", 14.7, [(14.5097, (13.0, 1.5, 15.2), (21.5, 2.6, 12.4), 44), (17.1, (13.6, 1.6, 15.8), (18.5, 2.6, 12.8), 44)]),
    S("banglo", 16.95, [(16.801, (24.0, 4.2, 25.0), (16.0, 3.0, 4.0), 50), (17.9, (24.5, 4.6, 26.0), (15.5, 3.2, 3.5), 50),
                        (19.5, (12.0, 0.7, 20.0), (11.0, 3.5, 2.0), 58)], sd=0.3, fast=((17.9, 19.2),)),
    S("marmar", 19.25, [(19.101, (17.9, 1.5, 13.4), (17.0, 1.7, 6.9), 46), (20.5, (17.8, 1.4, 12.6), (17.0, 1.9, 6.9), 44)]),
    S("aircond", 20.35, [(20.201, (27.5, 3.0, 6.0), (21.7, 2.9, 2.6), 44), (22.1, (27.0, 3.1, 5.0), (21.7, 2.9, 1.5), 44)]),
    S("gambar", 21.95, [(21.8040, (10.0, 4.3, 21.0), (17.2, 2.4, 9.3), 44), (24.0, (10.5, 4.2, 20.2), (17.2, 2.4, 9.3), 44)]),
    S("disember", 23.8, [(23.601, (8.0, 6.0, 38.0), (8.0, 5.5, 0.0), 46), (25.4, (8.0, 7.0, 35.0), (8.0, 6.0, 0.0), 46)],
      light="golden"),
    S("hari1", 25.2, [(25.0097, (23.5, 2.6, 15.0), (18.0, 2.2, 6.5), 44), (27.9, (23.0, 2.5, 14.0), (18.0, 2.4, 6.5), 44)],
      light="stormy"),
    S("hari3", 27.7, [(27.5097, (20.3, 1.1, 15.8), (17.5, 1.0, 9.5), 48), (30.3, (20.0, 1.4, 15.0), (17.5, 1.1, 9.5), 48)],
      light="stormy"),
    S("hari5", 30.15, [(30.0079, (17.6, 2.3, 12.5), (16.6, 2.0, 6.9), 44), (32.3, (17.5, 2.3, 11.8), (16.6, 2.0, 6.9), 42)],
      light="stormy"),
    S("hari7", 32.1, [(31.901, (22.0, 4.2, 15.5), (17.0, 2.4, 4.5), 46), (34.6, (20.5, 3.8, 16.5), (17.0, 2.3, 8.5), 46),
                      (36.5, (16.0, 4.0, 21.0), (13.5, 2.3, 11.0), 48)], light="stormy"),
    S("bumbung", 36.35, [(36.2097, (20.0, 6.6, 12.5), (17.0, 7.7, 2.2), 44), (39.0, (19.4, 6.9, 11.0), (17.0, 7.8, 2.2), 40)],
      light="stormy"),
    S("kering", 38.9, [(38.7037, (-8.5, 5.6, 17.5), (-1.4, 6.4, 6.0), 48), (42.0, (-6.8, 6.4, 14.5), (-1.3, 7.2, 6.3), 42)],
      light="stormy"),
    S("kejap", 41.8, [(41.601, (1.5, 8.0, 46.0), (1.0, 6.8, 0.0), 30), (43.2, (1.5, 8.0, 45.0), (1.0, 6.8, 0.0), 30)],
      light="calm", sd=0.2),
    S("jambatan", 43.0, [(42.8097, (1.5, 8.0, 45.0), (1.0, 6.8, 0.0), 30), (49.0, (1.0, 7.0, 40.0), (0.8, 6.0, 0.0), 30)],
      light="calm"),
    S("panas", 48.75, [(48.5597, (1.0, 9.5, 44.0), (0.8, 8.6, 0.0), 32), (54.0, (0.6, 10.0, 43.0), (0.6, 9.4, 0.0), 33)],
      light="noon"),
    S("kipas", 53.85, [(53.6597, (-2.6, 6.8, 44.0), (-2.6, 5.8, 0.0), 34), (56.2, (-2.8, 6.9, 42.0), (-2.8, 5.9, 0.0), 34)],
      light="noon"),
    S("dulu", 56.0, [(55.8076, (-46.0, 34.0, 48.0), (-14.0, 0.0, -14.0), 48), (60.4, (-40.0, 24.0, 22.0), (-12.0, 2.0, -6.0), 48)],
      light="golden", shadow=((-10, 0, -8), 60), sd=0.4),
    S("ketuk", 60.2, [(60.0037, (6.8, 2.3, 21.5), (2.6, 4.2, 9.5), 50), (63.0, (6.4, 2.6, 20.5), (2.6, 5.0, 8.5), 50)],
      light="evening"),
    S("minta", 62.8, [(62.601, (-0.3, 8.3, 4.4), (2.5, 7.6, 7.9), 50), (64.7, (-0.1, 8.25, 4.6), (2.5, 7.7, 7.9), 46)],
      light="evening"),
    S("jawab", 64.5, [(64.301, (0.4, 8.7, 11.0), (2.3, 8.35, 6.35), 30), (65.9, (0.5, 8.65, 10.6), (2.3, 8.35, 6.35), 28)],
      light="evening"),
]

cues = (
    [(h, "thump") for h in HITS] + [(2.12, "pass"), (4.3, "wind"), (9.05, "rumble")]
    + [(TP + j / 2.3, "step") for j in range(3)] + [(TP + 1.05, "click"), (TP + 1.6, "thump"), (13.6, "chime")]
    + [(14.75 + j / 2.4, "step") for j in range(5)] + [(17.26, "thump"), (17.3, "rumble"), (19.45, "chime")]
    + [(a, "click") for a in AC] + [(22.7, "click"), (23.0, "click"), (23.35, "click")]
    + [(24.0, "rumble"), (24.6, "wind"), (24.95, "crack"), (25.3, "wind"), (27.07, "crack"), (27.16, "click")]
    + [(29.0, "rumble"), (31.97, "crack"), (33.15, "thump"), (35.4, "pass"), (38.34, "crack"), (38.5, "rumble")]
    + [(41.24, "chime"), (41.9, "pass"), (43.45, "pass"), (47.55, "chime"), (50.4, "wind"), (52.3, "pass")]
    + [(53.97, "thump"), (55.2, "click"), (56.1, "chime"), (56.4, "wind")]
    + [(60.2 + j / 4.2, "step") for j in range(6)] + [(61.78, "thump"), (61.98, "thump"), (62.18, "thump")]
    + [(64.9, "chime")]
)

scene = Scene(
    length=65.7,
    shots=shots,
    world=world,
    animate=animate,
    cast=CAST,
    cues=sorted(cues),
    signs=("", "BIL: RM0"),
    shader=Path(__file__).with_name("kampung.glsl").read_text(encoding="utf-8"),
)
