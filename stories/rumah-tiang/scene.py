"""Rumah Atas Kaki: beats 1-3 preview (hook, the river, Pak Lang's joke)."""

from math import atan2, cos, pi, sin
from pathlib import Path

import numpy as np

from engine.animation import gesture, walk
from engine.camera import Shot
from engine.characters import CharacterSpec, _material, pose
from engine.core import V, ease, eye3, lathe, lerp, normals, roll, rot, roundmesh, tilt, unit, up
from engine.environments import terrain
from engine.scene import Scene

# Materials painted by kampung.glsl
TIMBER, ZINC, RIVER, FROND, TRUNK, WHITE, PELIKAT_G, PELIKAT_B = 81, 82, 83, 84, 85, 86, 87, 88
STRAW, DARK, HANDLE, IRON, STONE, COCONUT, WOOD, INK = 89, 90, 91, 92, 93, 94, 44, 3

atuk = CharacterSpec("Atuk", "plain", skin="#e9b48c", body="#f3efe2", clothes="#2f7d55", hair="#f5f5f5",
                     hat="#f5f5f5", cheek="#e07f6c", ratio=1.05, band=(1.01, 1.09), expression="smile")
paklang = CharacterSpec("PakLang", "plain", skin="#d49a70", body="#f0862a", clothes="#6b4026", hair="#2a1a14",
                        hat="#2a1a14", cheek="#d9735f", ratio=1.07, band=(1.03, 1.11), expression="smile")
makcik = CharacterSpec("MakCik", "swept", skin="#e3a77f", body="#c4508a", clothes="#f2cf63", hair="#2b1720",
                       cheek="#e0707a", ratio=1.04, band=(1.0, 1.08), expression="smile")
abang = CharacterSpec("Abang", "plain", skin="#c98d63", body="#3d78c2", clothes="#25324f", hair="#1e1410",
                      cheek="#d06d5c", ratio=1.06, band=(1.02, 1.10), expression="smile")
CAST = (atuk, paklang, makcik, abang)

F = 6.0          # main floor
FS = F - 0.45    # serambi floor
STAIR_X, STAIR_N, RUN = 2.5, 11, 0.58


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ground(x, z):
    xr = -15.5 + 3 * np.sin(z * 0.05)
    h = -2.3 * (1 - sstep(3.6, 6.8, np.abs(x - xr)))
    r = np.hypot(x, z)
    h += sstep(16, 32, r) * 0.35 * np.sin(x * 0.13 + z * 0.07)
    h += sstep(-55, -115, z) * (9 + 5 * np.sin(x * 0.045) + 3 * np.sin(x * 0.11 + 1))
    h += sstep(-26, -40, x) * 1.5
    return h


# ---------- outlined props ----------
def solid(m, o, r, h, k, R=eye3, n=24, w=0.022):
    q = lathe(r, h, n)
    p = q @ R.T + o
    nrm = normals(p)
    m.add(p, k, n=nrm, uv=q)
    if w:
        m.add(p + w * nrm, INK, n=nrm)


def blob(m, o, size, k, R=eye3, w=0.02):
    q = roundmesh(16, 10)
    p = (q * size) @ R.T + o
    nrm = unit(q / size) @ R.T
    m.add(p, k, n=nrm, uv=q)
    if w:
        m.add(p + w * nrm, INK, n=nrm)


def obox(m, o, size, k, R=eye3, w=0.02):
    m.box(o, size, k, 0, R)
    if w:
        m.box(o, np.asarray(size) + 2 * w, INK, 0, R)


# ---------- world ----------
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
        w = (0.62 * np.sin(pi * u**0.75))
        rows = np.stack((mid - sd * w - up * 0.1 * w, mid + up * 0.08 * w, mid + sd * w - up * 0.1 * w), 1)
        m.add(rows, FROND, c=i % 3, closed=False)
    for j in range(4):
        a = j * pi / 2 + phase
        m.ball(top + V(0.32 * cos(a), -0.38, 0.32 * sin(a)), 0.27, COCONUT)


def tri(m, a, b, c, k):
    m.add(np.array([[a, b], [c, c]]), k, closed=False)


def house(m):
    def box(x, y, z, sx, sy, sz, k, c=0, R=eye3):
        m.box(V(x, y, z), V(sx, sy, sz), k, c, R)

    posts = [(x, z) for x in (-4.6, -1.55, 1.55, 4.6) for z in (-3.6, 0, 3.6)]
    posts += [(-4.6, 7.25), (-1.55, 7.25), (1.35, 7.25), (3.65, 7.25), (4.6, 7.25)]
    for x, z in posts:
        top = F if z < 5 else FS
        m.rod(V(x, -0.1, z), V(x, top, z), 0.19, TIMBER, 0, 10)
        box(x, 0.16, z, 0.62, 0.32, 0.62, STONE)
    # floors
    box(0, F - 0.28, 0, 10.3, 0.56, 8.3, TIMBER)
    box(0, FS - 0.12, 5.85, 10.2, 0.24, 3.5, WOOD, 0.7)
    box(0, FS - 0.42, 5.85, 10.3, 0.36, 3.55, TIMBER)
    # walls with battens
    box(0, F + 2.2, 0, 10, 4.4, 8, WOOD, 0.45)
    for x in np.arange(-4.5, 4.6, 0.9):
        for z in (-4.03, 4.03):
            box(x, F + 2.2, z, 0.11, 4.4, 0.08, TIMBER)
    for z in np.arange(-3.6, 3.7, 0.9):
        for x in (-5.03, 5.03):
            box(x, F + 2.2, z, 0.08, 4.4, 0.11, TIMBER)
    for y in (F + 0.12, F + 4.3):
        box(0, y, 0, 10.16, 0.24, 8.16, TIMBER)
    # door and windows (front), windows (sides)
    box(0, F + 1.55, 4.05, 1.6, 3.1, 0.06, DARK)
    for sx in (-3.0, 3.0):
        box(sx, F + 2.2, 4.06, 1.5, 1.9, 0.06, DARK)
        for d in (-1, 1):
            box(sx + d * 1.18, F + 2.2, 4.1, 0.72, 1.9, 0.07, WOOD, 0.95)
        box(sx, F + 1.18, 4.12, 1.9, 0.14, 0.2, TIMBER)
    for sz in (-1.8, 1.8):
        for sxw in (-5.06, 5.06):
            box(sxw, F + 2.2, sz, 0.06, 1.9, 1.5, DARK)
    # serambi railing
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
    # stairs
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
    # main gable roof, ridge front to back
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
    # serambi lean-to roof
    phi = atan2(1.15, 4.3)
    box(0, F + 3.5, 6.05, 10.7, 0.14, 4.45, ZINC, 0, tilt(phi))
    box(0, F + 3.36, 6.05, 10.6, 0.1, 4.4, TIMBER, 0, tilt(phi))


def world(m):
    terrain(m, np.linspace(-80, 60, 141), np.linspace(-170, 50, 190), ground)
    q = np.array([[[-90, -0.95, -180], [70, -0.95, -180]], [[-90, -0.95, 60], [70, -0.95, 60]]], float)
    m.add(q, RIVER, n=np.broadcast_to(up, q.shape).copy(), closed=False)
    house(m)
    rng = np.random.default_rng(11)
    spots = [(-9, 5, 11), (-11.5, -4, 13), (9, 9, 10), (11, -3, 12), (7.5, -13, 13), (-7, -15, 11),
             (17, 15, 12), (-8, -9, 12), (22, -6, 13), (-3, -24, 14), (13, -28, 12),
             (-24, 8, 12), (-25, -14, 11), (-31, 31, 13), (26, 22, 12), (4, 27, 11), (-10, 30, 13)]
    for i, (x, z, h) in enumerate(spots):
        palm(m, V(x, ground(np.array(x), np.array(z)) - 0.1, z), h, rng.uniform(0, 2 * pi), i * 0.7)
    for i in range(34):  # far palms along the paddies and hills
        x, z = rng.uniform(-60, 50), rng.uniform(-110, -35)
        palm(m, V(x, float(ground(np.array(x), np.array(z))) - 0.1, z), rng.uniform(10, 15), rng.uniform(0, 6), i)


# ---------- costume add-ons ----------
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


def straw_hat(m, o, R):
    solid(m, o, [0.005, 0.86, 0.86, 0.42, 0.41, 0.3, 0.005], [0.0, 0.0, 0.05, 0.08, 0.34, 0.42, 0.42], STRAW, R)


def belly(m, spec, head, yaw, expression):
    B = rot(yaw)
    hip = head - B @ V(0, 1.49, 0.082)
    _, slot = _material(m, spec, expression)
    q = roundmesh(18, 12)
    size = V(0.38, 0.4, 0.3)
    p = (q * size) @ B.T + hip + B @ V(0, 0.46, 0.14)
    m.add(p, 5, slot, n=unit(q / size) @ B.T, uv=q * 0.25 + V(0, 0.5, 0))


def hammer(m, hand, shoulder):
    d = unit(hand - shoulder + V(0, 0.15, 0))
    head = hand + d * 0.42
    m.rod(hand - d * 0.08, head, 0.035, HANDLE, 0, 8)
    side = unit(np.cross(d, V(1, 0, 0)))
    m.rod(head - side * 0.14, head + side * 0.12, 0.07, IRON, 0, 10)


# ---------- animation ----------
HITS = [0.35, 0.95, 1.55]


def animate(m, t):
    # Atuk on the serambi, hammering the rail, then a proud look at the camera.
    o = V(-1.2, FS, 6.55)
    sh = o + V(0.4, 2.3, 0.05)
    raised, hit = o + V(0.62, 2.75, 0.35), o + V(0.55, 1.32, 0.78)
    if t < 1.85:
        u = min(abs(t - h) for h in HITS)
        s = min(1.0, (u / 0.3) ** 0.7)
        hand = lerp(hit, raised, s)
    else:
        hand = lerp(hit, o + V(0.6, 2.35, 0.55), ease(1.85, 2.25, t))
    rest = o + V(-0.5, 1.22, 0.8)
    face = "determined" if t < 1.8 else "blink" if 2.6 < t < 2.72 else "smile"
    head, H = pose(m, t, atuk, o, 0, turn=0.06 * sin(t * 2), nod=0.12 - 0.2 * ease(1.8, 2.3, t),
                   hands=[rest, hand], id="atuk", expression=face)
    kopiah(m, head, H)
    misai(m, head, H)
    sarong(m, head, 0, PELIKAT_G)
    hammer(m, hand, sh)

    if t > 8.2:
        pak_lang(m, t)
    if t > 11.2:
        villagers(m, t)


def hat_head():
    # Where his head was just before the cut, so the fallen hat stays put.
    from engine.core import Mesh
    from engine.effects import Air
    m = Mesh()
    m.eye, m.air = V(0, 2, 30), Air()
    tw = 11.39 - 8.35
    clock = 0.55 + 0.5
    nod = -0.55 * (1 - ease(11.5, 11.7, 11.39))
    return walk(m, clock, paklang, V(1.0, 0, 20.3), pi, stride=0.82, cadence=2.3, nod=nod,
                wave=gesture(11.39, 9.75, 11.3), expression="smile", id="paklang")


def pak_lang(m, t):
    tw = t - 8.35
    dt = min(1.0, max(0.0, tw - 0.55))
    clock = min(max(tw, 0), 0.55) + dt - 0.5 * dt**2
    look = ease(9.1, 9.45, t)
    laugh = ease(11.5, 11.7, t)
    nod = -0.55 * look * (1 - laugh) + 0.12 * laugh * sin(t * 15)
    face = "surprised" if 9.2 < t < 9.7 else "squint" if laugh > 0.5 else "smile"
    if t < 11.4:
        yaw = pi
        head, H = walk(m, clock, paklang, V(1.0, 0, 20.3), yaw, stride=0.82, cadence=2.3,
                       nod=nod, wave=gesture(t, 9.75, 11.3), expression=face, id="paklang")
    else:  # after the cut he has turned round, laughing with the others
        yaw = -0.45
        head, H = pose(m, t, paklang, V(1.0, 0, 18.3), yaw, nod=-0.2 * laugh + nod, lean=0,
                       bob=0.08 * abs(sin(t * 13 + 1.4)), id="paklang2", expression=face,
                       hands=[V(1.0, 0, 18.3) + rot(yaw) @ V(-0.42, 1.45, 0.42),
                              V(1.0, 0, 18.3) + rot(yaw) @ V(0.45, 1.5, 0.45)])
    belly(m, paklang, head, yaw, face)
    sarong(m, head, yaw, PELIKAT_B)
    # straw hat: falls off backwards when he looks up
    fall = t - 9.38
    if t >= 11.4:
        head, H = hat_head()
    if fall <= 0:
        straw_hat(m, head + H @ V(0, 0.18, 0), H)
    else:
        start = head + H @ V(0, 0.18, 0)
        y = max(0.02, start[1] + 2.2 * fall - 7.5 * fall**2)
        travel = min(fall, 0.62)
        pos = V(start[0] + 0.3 * travel, y, start[2] + 2.1 * travel)
        spin = min(fall * 9, 4.4)
        straw_hat(m, pos, rot(spin) @ tilt(-0.6 * min(fall * 3, 1)) @ roll(0.3 * sin(fall * 6) * (y > 0.03)))


def villagers(m, t):
    k = ease(11.45, 11.65, t)
    for spec, o, yaw, phase, extra in ((makcik, V(-1.3, 0, 19.3), 0.75, 0.0, None),
                                       (abang, V(-2.8, 0, 18.5), 1.0, 0.7, songkok)):
        b = 0.09 * k * abs(sin(t * 13 + phase))
        face = "squint" if k > 0.5 else "smile"
        head, H = pose(m, t, spec, o, yaw, nod=-0.25 * k + 0.1 * k * sin(t * 13 + phase),
                       bob=b, id=spec.name, expression=face,
                       hands=[o + rot(yaw) @ V(-0.5, 1.55 + 0.1 * k, 0.25 + 0.15 * k),
                              o + rot(yaw) @ V(0.5, 1.55 + 0.1 * k, 0.25 + 0.15 * k)])
        if extra:
            extra(m, head, H)


# ---------- cameras ----------
hook = Shot("kaki", 0, [
    (-0.4, (0.4, 7.6, 12.6), (-1.15, 7.55, 6.4), 38),
    (1.75, (0.9, 7.45, 12.4), (-1.1, 7.45, 6.5), 37),
    (3.3, (6.5, 0.9, 21.5), (0.2, 6.2, 2.0), 56),
    (4.0, (6.8, 0.8, 22.2), (0.2, 6.4, 1.8), 56),
], light="noon", shadow=((0, 0, 0), 32), sd=0.22, fast=((1.8, 3.2),))

river = Shot("sungai", 3.7, [
    (3.401, (-23.0, 3.6, 17.0), (-6.0, 3.2, 1.0), 52),
    (6.2, (-26.0, 9.5, 23.0), (-8.0, 1.0, -3.0), 52),
    (8.6, (-25.0, 15.0, 27.0), (-13.0, -0.6, -6.0), 50),
], light="noon", shadow=((0, 0, 0), 32), sd=0.35)

lalu = Shot("lalu", 8.4, [
    (8.2, (2.6, 2.7, 12.2), (1.0, 2.6, 18.8), 44),
    (9.35, (2.3, 2.6, 13.2), (1.0, 2.7, 18.5), 44),
], light="noon", shadow=((0, 0, 0), 32), sd=0.3)

dongak = Shot("dongak", 9.35, [
    (9.201, (3.7, 0.75, 24.2), (0.6, 5.5, 6.0), 62),
    (11.5, (3.5, 0.6, 24.0), (0.2, 8.5, 3.0), 62),
], light="noon", shadow=((0, 0, 0), 32), sd=0.35)

gelak = Shot("gelak", 11.45, [
    (11.301, (-0.2, 3.0, 30.0), (-0.6, 2.3, 18.6), 42),
    (13.0, (-0.5, 2.9, 28.8), (-0.6, 2.3, 18.6), 42),
], light="noon", shadow=((0, 0, 0), 32), sd=0.35)

scene = Scene(
    length=12.8,
    shots=[hook, river, lalu, dongak, gelak],
    world=world,
    animate=animate,
    cast=CAST,
    cues=[(h, "thump") for h in HITS] + [(1.9, "pass"), (3.75, "wind")]
    + [(8.35 + j / 2.3, "step") for j in range(3)] + [(9.38, "click"), (9.98, "thump"), (11.5, "chime")],
    shader=Path(__file__).with_name("kampung.glsl").read_text(encoding="utf-8"),
)
