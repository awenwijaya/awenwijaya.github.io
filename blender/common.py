"""Shared modelling kit for the nine realms.

Everything is built from plain vertex/face lists ("soups"), one per material,
so a realm ends up as a handful of draw calls. Cycles then bakes sky occlusion
and the spill of glowing things (lava, crystals, torches) into vertex colours.
"""
import colorsys
import json
import math
import os
import random
import struct

import bpy
import bmesh
import numpy as np
from mathutils import Euler, Matrix, Vector, noise
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

TAU = math.tau
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "blender", "out")
WORLD = os.path.join(ROOT, "public", "world")
CARDS = os.path.join(ROOT, "public", "cards")


# --------------------------------------------------------------- colour & maths
def hexc(h):
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def col(c):
    return hexc(c) if isinstance(c, str) else c


def mix(a, b, t):
    a, b = col(a), col(b)
    t = max(0.0, min(1.0, t))
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def smooth(a, b, x):
    if a == b:
        return float(x >= b)
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def fbm(x, y, s=0.05, o=4, z=0.0):
    v, a, f = 0.0, 0.5, s
    for _ in range(o):
        v += a * noise.noise(Vector((x * f, y * f, z)))
        a *= 0.5
        f *= 2.03
    return v


def T(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
    sc = Matrix.Diagonal(Vector((s, s, s, 1) if not isinstance(s, (tuple, list)) else (*s, 1)))
    return (Matrix.Translation((x, y, z))
            @ Euler((math.radians(rx), math.radians(ry), math.radians(rz))).to_matrix().to_4x4() @ sc)


def seg_dist(px, py, pts):
    """Distance to a polyline, and how far along it (0..1) the nearest point is."""
    best, along = 1e9, 0
    n = len(pts) - 1
    for i in range(n):
        ax, ay = pts[i][:2]
        bx, by = pts[i + 1][:2]
        dx, dy = bx - ax, by - ay
        t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy + 1e-9)))
        d = math.hypot(px - ax - t * dx, py - ay - t * dy)
        if d < best:
            best, along = d, (i + t) / n
    return best, along


def catmull(pts, k=6):
    pts = [Vector(p) for p in pts]
    p = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    out = []
    for i in range(1, len(p) - 2):
        for j in range(k):
            t = j / k
            a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                              + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(pts[-1])
    return out


_ICO = {}


def ico(sub):
    if sub not in _ICO:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
        bm.verts.ensure_lookup_table()
        _ICO[sub] = ([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces])
        bm.free()
    return _ICO[sub]


# Younger Futhark, long-branch: strokes in a unit cell, so inscriptions are real.
RUNES = {
    "f": [(0, 0, 0, 1), (0, .35, .3, .75), (0, .6, .3, 1)],
    "u": [(-.2, 0, -.2, 1), (-.2, 1, .2, .6), (.2, .6, .2, 0)],
    "þ": [(0, 0, 0, 1), (0, .78, .28, .52), (.28, .52, 0, .26)],
    "o": [(0, 0, 0, 1), (-.2, .76, .2, .6), (-.2, .54, .2, .38)],
    "r": [(-.15, 0, -.15, 1), (-.15, 1, .2, .78), (.2, .78, -.1, .5), (-.1, .5, .2, 0)],
    "k": [(0, 0, 0, 1), (0, .45, .3, .9)],
    "h": [(0, 0, 0, 1), (-.22, .68, .22, .32), (-.22, .32, .22, .68)],
    "n": [(0, 0, 0, 1), (-.2, .62, .2, .42)],
    "i": [(0, 0, 0, 1)],
    "a": [(0, 0, 0, 1), (-.2, .42, .2, .62)],
    "s": [(-.12, 1, -.12, .45), (-.12, .45, .12, .6), (.12, .6, .12, 0)],
    "t": [(0, 0, 0, 1), (0, 1, -.25, .74), (0, 1, .25, .74)],
    "b": [(0, 0, 0, 1), (0, 1, .25, .78), (.25, .78, 0, .52), (0, .52, .25, .26), (.25, .26, 0, 0)],
    "m": [(0, 0, 0, 1), (0, .6, -.28, 1), (0, .6, .28, 1)],
    "l": [(0, 0, 0, 1), (0, 1, .25, .74)],
    "R": [(0, 0, 0, 1), (0, .4, -.28, 0), (0, .4, .28, 0)],
}


SMALL = ("grass", "flower", "fern", "pebble", "mushrooms", "wheat", "clover")


def fn_is_tall(fn):
    """Scattered grass and flowers may grow on the landing strip; anything taller may not."""
    return not any(n in fn.__code__.co_names + fn.__code__.co_freevars for n in SMALL)


class Soup:
    def __init__(self):
        self.v, self.f, self.c, self.uv = [], [], [], []


def srgb(c):
    return [12.92 * v if v <= .0031308 else 1.055 * max(0, v) ** (1 / 2.4) - .055 for v in c]


def hexs(c):
    return "#" + "".join(f"{int(max(0, min(1, v)) * 255 + .5):02x}" for v in srgb(col(c)))


def surface(c):
    """What a colour is most likely made of: timber, stone, or something woven or painted."""
    h, s, v = colorsys.rgb_to_hsv(*[max(0, min(1, q)) for q in srgb(c)])
    if s < .2 or (s < .3 and v > .7):
        return "stone"
    return "wood" if 10 < h * 360 < 46 and s < .74 and v < .74 else "matte"


GRAINED = ("wood", "thatch")


class Stage:
    """One realm (or the tree, or the raven): soups, terrain and markers."""

    def __init__(self, sid, R=36.0, seed=1, edge=0.07):
        self.id, self.R, self.edge = sid, R, edge
        self.rng = random.Random(seed)
        self.seed = seed
        self.soups = {}
        self.flats = []
        self.height = lambda x, y: 0.0
        self.meta = {"id": sid, "R": R, "relics": [], "flames": [], "labels": [], "spawn": [0, 0, 0], "yaw": 0,
                     "folk": [], "smoke": [], "flocks": [], "firs": [], "crowns": []}
        self.blocks = []            # (x, y, r): places nobody can stand, beyond what the mesh itself blocks
        self.flora = None           # fn(x, y) -> (colour, density 0..1) for the grass the web grows
        self.cam = None
        self.landing = None         # segment kept clear for the arriving raven and the camera behind him

    # ------------------------------------------------------------ raw geometry
    def add(self, vs, fs, c, M=None, m="matte", var=0.07, uv=None):
        if m.startswith("matte!"):           # already known not to be timber or stone
            m = "matte" + m[6:]
        elif m.rstrip("+^") == "matte":
            p = [Vector(vs[i]) for i in fs[0]]
            tone = col(c(sum(((M @ q) if M else q for q in p), Vector()) / len(p), Vector((0, 0, 1)))) if callable(c) else col(c)
            m = surface(tone) + m[5:]
        s = self.soups.setdefault(m, Soup())
        if m.rstrip("+^") in GRAINED:        # the grain follows the long side of every plank and pole
            if uv is None:
                k = [Vector(v) for v in vs]
                if M:
                    sc = M.to_scale()
                    k = [Vector((v.x * sc.x, v.y * sc.y, v.z * sc.z)) for v in k]
                size = [max(v[a] for v in k) - min(v[a] for v in k) for a in range(3)]
                g = Vector([float(a == size.index(max(size))) for a in range(3)])
                ou, ov, uv = self.rng.random(), self.rng.random(), []
                for f in fs:
                    n = (k[f[1]] - k[f[0]]).cross(k[f[2]] - k[f[0]])
                    side = g.cross(n)
                    side = side.normalized() if side.length > 1e-9 else g.orthogonal()
                    end = n.length > 1e-9 and abs(n.normalized().dot(g)) > .8
                    e = g.orthogonal() if end else g
                    uv.append([((k[i].dot(e)) / 2 + ou, k[i].dot(side if not end else g.cross(e)) / 2 + ov) for i in f])
            s.uv += [t[::-1] for t in uv] if M is not None and M.determinant() < 0 else uv
        o = len(s.v)
        vv = [(M @ Vector(v)) if M else Vector(v) for v in vs]
        s.v += vv
        flip = M is not None and M.determinant() < 0
        fixed = None if callable(c) else col(c)
        for f in fs:
            if flip:
                f = f[::-1]
            s.f.append([i + o for i in f])
            if fixed is None:
                p = sum((vv[i] for i in f), Vector()) / len(f)
                n = (vv[f[1]] - vv[f[0]]).cross(vv[f[2]] - vv[f[0]])
                n = n.normalized() if n.length > 1e-9 else Vector((0, 0, 1))
                cc = col(c(p, n))
            else:
                cc = fixed
            k = 1 + self.rng.uniform(-var, var)
            s.c.append((cc[0] * k, cc[1] * k, cc[2] * k))

    def box(self, M, size, c, m="matte", taper=1.0, var=0.05):
        """Box standing on its base; taper scales the top face."""
        x, y, z = size[0] / 2, size[1] / 2, size[2]
        t = taper if isinstance(taper, (tuple, list)) else (taper, taper)
        vs = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0),
              (-x * t[0], -y * t[1], z), (x * t[0], -y * t[1], z), (x * t[0], y * t[1], z), (-x * t[0], y * t[1], z)]
        self.add(vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], c, M, m, var)

    def cyl(self, M, r1, r2, h, n, c, m="matte", var=0.05, caps=True):
        vs = [(r1 * math.cos(TAU * i / n), r1 * math.sin(TAU * i / n), 0) for i in range(n)]
        if r2 > 1e-4:
            vs += [(r2 * math.cos(TAU * i / n), r2 * math.sin(TAU * i / n), h) for i in range(n)]
            fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
            if caps:
                fs.append(tuple(range(n, 2 * n)))
        else:
            vs.append((0, 0, h))
            fs = [(i, (i + 1) % n, n) for i in range(n)]
        if caps:
            fs.append(tuple(range(n))[::-1])
        self.add(vs, fs, c, M, m, var)

    def ball(self, M, c, sub=1, rough=0.0, m="matte", var=0.06, freq=1.3):
        vs, fs = ico(sub)
        if m.startswith("matte"):
            m = ("stone" if rough else "matte!") + m[5:]
        if rough:
            o = self.rng.uniform(0, 99)
            vs = [v * (1 + rough * noise.noise(v * freq + Vector((o, o, o))) * 1.8) for v in vs]
        self.add(vs, fs, c, M, m, var)

    def lathe(self, M, prof, n, c, m="matte", var=0.05):
        vs, fs = [], []
        for r, z in prof:
            vs += [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z) for i in range(n)]
        for k in range(len(prof) - 1):
            for i in range(n):
                j = (i + 1) % n
                fs.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
        fs.append(tuple(range(n))[::-1])
        fs.append(tuple(range((len(prof) - 1) * n, len(prof) * n)))
        self.add(vs, fs, c, M, m, var)

    def slab(self, M, poly, depth, c, m="matte", var=0.05):
        """Extrude a CCW polygon in the XZ plane along +/-Y."""
        n = len(poly)
        d = depth / 2
        vs = [(x, -d, z) for x, z in poly] + [(x, d, z) for x, z in poly]
        fs = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]]
        fs += [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
        self.add(vs, fs, c, M, m, var)

    def tube(self, pts, radii, n, c, m="matte", var=0.05, flat=1.0, caps=True, M=None, twist=0.0):
        pts = [Vector(p) for p in pts]
        k = len(pts)
        if not isinstance(radii, (list, tuple)):
            radii = [radii] * k
        elif len(radii) != k:
            src = radii
            radii = []
            for i in range(k):
                u = i / (k - 1) * (len(src) - 1)
                a = min(int(u), len(src) - 2)
                radii.append(lerp(src[a], src[a + 1], u - a))
        tan = (pts[1] - pts[0]).normalized()
        up = Vector((0, 0, 1)) if abs(tan.z) < 0.9 else Vector((1, 0, 0))
        nrm = (up - tan * up.dot(tan)).normalized()
        vs, fs = [], []
        for i, p in enumerate(pts):
            t = ((pts[min(i + 1, k - 1)] - pts[max(i - 1, 0)])).normalized()
            nrm = (nrm - t * nrm.dot(t)).normalized()
            b = t.cross(nrm)
            for j in range(n):
                a = TAU * j / n + twist * i
                vs.append(p + (nrm * math.cos(a) * flat + b * math.sin(a)) * radii[i])
        for i in range(k - 1):
            for j in range(n):
                q = (j + 1) % n
                fs.append((i * n + j, i * n + q, (i + 1) * n + q, (i + 1) * n + j))
        run, o, girth = [0.0], self.rng.random(), TAU * sum(radii) / k
        for a, b in zip(pts, pts[1:]):
            run.append(run[-1] + (b - a).length)
        uv = [[(run[a] / 2 + o, b * girth / n / 2 + o) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))] for i in range(k - 1) for j in range(n)]
        if caps:
            fs.append(tuple(range(n))[::-1])
            fs.append(tuple(range((k - 1) * n, k * n)))
            uv += [[(o, o + j * .02) for j in range(n)] for _ in range(2)]
        self.add(vs, fs, c, M, m, var, uv)

    def crystal(self, M, r, h, c, m="ice", n=6, tip=0.28):
        vs = [(r * .72 * math.cos(TAU * i / n), r * .72 * math.sin(TAU * i / n), 0) for i in range(n)]
        vs += [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), h * (1 - tip)) for i in range(n)]
        vs.append((r * .18, 0, h))
        fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        fs += [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)]
        self.add(vs, fs, c, M, m, 0.12)

    def runes(self, M, text, size, c, m="matte", gap=0.62, vertical=False, w=0.09):
        """Paint an inscription on the XZ face of M, centred, facing -Y."""
        n = len(text)
        for i, ch in enumerate(text):
            for x0, z0, x1, z1 in RUNES.get(ch, []):
                if vertical:
                    ox, oz = 0, -(i - (n - 1) / 2) * 1.18 - .5
                else:
                    ox, oz = (i - (n - 1) / 2) * gap, -.5
                a = Vector(((x0 + ox) * size, 0, (z0 + oz) * size))
                b = Vector(((x1 + ox) * size, 0, (z1 + oz) * size))
                d = b - a
                L = d.length + w * size * .6
                R = Matrix.Translation((a + b) / 2) @ Matrix.Rotation(math.atan2(d.x, d.z), 4, "Y")
                self.box(M @ R @ T(0, 0, -L / 2), (w * size, .05 * size + .02, L), c, m, var=.02)

    # ----------------------------------------------------------------- terrain
    def rim(self, a):
        v = Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, self.seed * 3.1))
        return self.R * (1 + self.edge * 2 * noise.noise(v) + self.edge * .7 * noise.noise(v * 3.3))

    def h(self, x, y):
        z = self.height(x, y)
        for fx, fy, r, fz in self.flats:
            d = math.hypot(x - fx, y - fy)
            z = lerp(fz, z, smooth(r * .75, r * 1.45, d))
        return z

    def flat(self, x, y, r, z=None):
        z = self.h(x, y) if z is None else z
        self.flats.append((x, y, r, z))
        return z

    def at(self, x, y, dz=0, rz=0, s=1, rx=0, ry=0):
        return T(x, y, self.h(x, y) + dz, rx, ry, rz, s)

    def lattice(self, step):
        pts, n = [], int(self.R * 1.2 / step) + 1
        for j in range(-n, n + 1):
            for i in range(-n, n + 1):
                x = (i + .5 * (j % 2)) * step + self.rng.uniform(-.22, .22) * step
                y = j * step * .866 + self.rng.uniform(-.22, .22) * step
                if math.hypot(x, y) < self.rim(math.atan2(y, x)) - step * .6:
                    pts.append(Vector((x, y)))
        return pts

    def terrain(self, colour, step=.86, rock="#5b5f63", rock2="#3c4046", depth=20, m="ground", water=None,
                water_col="#3d7f8c", water_m="water", falls=True):
        """Triangulated island top plus a torn-off rocky underside."""
        self.ground_colour = colour
        step = min(step, .86)
        nb = int(TAU * self.R / step) // 2 * 2
        ring = []
        for i in range(nb):
            a = TAU * i / nb
            r = self.rim(a)
            ring.append(Vector((r * math.cos(a), r * math.sin(a))))
        pts = ring + self.lattice(step)
        edges = [(i, (i + 1) % nb) for i in range(nb)]
        v2, _, f2, *_ = delaunay_2d_cdt(pts, edges, [], 1, 1e-4)
        vs = [Vector((p.x, p.y, self.h(p.x, p.y))) for p in v2]
        self.add(vs, f2, colour, None, m, .05)

        prof = [(1.0, 0), (.985, -.07), (.9, -.2), (.8, -.32), (.6, -.52), (.42, -.7), (.22, -.86), (.05, -1.0)]
        vv, ff, n2 = [], [], nb // 2
        for k, (pr, pz) in enumerate(prof):
            for i in range(n2):
                a = TAU * i / n2
                p = ring[(i * 2) % nb]
                r = p.length * pr
                j = 0 if k == 0 else noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, k * .9 + self.seed)))
                r *= 1 + j * .22
                z = pz * depth * (1 + j * .5)
                if k == 0:
                    vv.append(Vector((p.x, p.y, self.h(p.x, p.y))))
                else:
                    vv.append(Vector((r * math.cos(a), r * math.sin(a), z + min(0, self.h(p.x, p.y)))))
        for k in range(len(prof) - 1):
            for i in range(n2):
                q = (i + 1) % n2
                ff.append((k * n2 + q, k * n2 + i, (k + 1) * n2 + i, (k + 1) * n2 + q))
        ff.append(tuple(range((len(prof) - 1) * n2, len(prof) * n2))[::-1])
        self.add(vv, ff, lambda p, n: mix(rock, rock2, -p.z / depth * 1.1 + .5 * noise.noise(p * .35)), None, "stone", .1)

        if water is not None:
            wl = water
            keep = [f for f in f2 if min(vs[i].z for i in f) < wl]
            wv = [Vector((v.x, v.y, wl)) for v in vs]
            used = sorted({i for f in keep for i in f})
            ix = {o: i for i, o in enumerate(used)}
            self.add([wv[i] for i in used], [[ix[i] for i in f] for f in keep], water_col, None, water_m, .04)
            if falls:
                for i in range(nb):
                    a, b = ring[i], ring[(i + 1) % nb]
                    if self.h(a.x, a.y) < wl and self.h(b.x, b.y) < wl:
                        n, m = self.rng.randint(2, 5), (a + b) / 2
                        col_v = []
                        for k in range(n + 1):
                            o = 1 + .028 * math.sqrt(k)
                            z = wl - .55 * k * k
                            w = 1 - .8 * (k / n) ** 1.6
                            for q in (a, b):
                                e = m + (q - m) * w
                                col_v.append(Vector((e.x * o, e.y * o, z)))
                        self.add(col_v, [(2 * k + 1, 2 * k, 2 * k + 2, 2 * k + 3) for k in range(n)],
                                 mix(water_col, "#ffffff", .35), None, water_m, .1)

    def scatter(self, n, fn, rmin=0, rmax=None, ok=None, tries=30):
        rmax = rmax or self.R * .9
        done, placed = 0, []
        for _ in range(n * tries):
            if done >= n:
                break
            a, r = self.rng.uniform(0, TAU), math.sqrt(self.rng.uniform((rmin / rmax) ** 2, 1)) * rmax
            x, y = r * math.cos(a), r * math.sin(a)
            if self.landing and fn_is_tall(fn) and seg_dist(x, y, self.landing)[0] < 7:
                continue
            if any(math.hypot(x - f[0], y - f[1]) < f[2] * .95 for f in self.flats):
                continue
            if ok and not ok(x, y):
                continue
            fn(x, y)
            placed.append((x, y))
            done += 1
        return placed

    # ------------------------------------------------------------------ props
    def rock(self, x, y, r, c="#6b7076", dz=None, squash=.7):
        M = self.at(x, y, -r * .2 if dz is None else dz, self.rng.uniform(0, 360),
                    (r * self.rng.uniform(.8, 1.2), r * self.rng.uniform(.8, 1.2), r * squash))
        top = mix(c, "#ffffff", .12)
        self.ball(M, lambda p, n: mix(c, top, max(0, n.z)), 1 if r < .45 else 2, .4, "matte" if r > .4 else "matte+", .09)
        if r > .8:                      # a couple of chips that broke off it
            for _ in range(3):
                a = self.rng.uniform(0, TAU)
                q = r * self.rng.uniform(1.05, 1.5)
                k = r * self.rng.uniform(.12, .26)
                self.ball(self.at(x + q * math.cos(a), y + q * math.sin(a), k * .2, a * 57, (k, k * .8, k * .7)), c, 1, .3, "matte+")

    def pine(self, x, y, h, c="#2f5138", trunk="#4a3628", snow=None, dz=0):
        M = self.at(x, y, dz - .1, self.rng.uniform(0, 360), rx=self.rng.uniform(-3, 3), ry=self.rng.uniform(-3, 3))
        p = M.translation
        self.meta["firs"].append([p.x, p.y, p.z, round(h, 2), round(M.to_euler().z, 2), hexs(c), int(bool(snow))])
        self.cyl(M, h * .045, h * .02, h * .55, 6, trunk, "fir", caps=False)
        self.blocks.append((x, y, .42 + h * .05))
        tiers = 7 if h > 5 else 6 if h > 3 else 5
        for i in range(tiers):
            t = i / tiers
            r = h * .235 * (1 - t * .84)
            z = h * (.17 + t * .7)
            n = 11
            hh = h * (.2 - .05 * t)
            vs = []
            for k in range(n):
                a = TAU * k / n + i * 1.3
                long = k % 2 == 0
                rr = r * (self.rng.uniform(.95, 1.18) if long else self.rng.uniform(.66, .8))
                vs.append((rr * math.cos(a), rr * math.sin(a), z - (.045 if long else .005) * h * (1 - t * .5)))
            vs += [(0, 0, z + hh), (0, 0, z + h * .03)]
            fs = [(k, (k + 1) % n, n) for k in range(n)] + [((k + 1) % n, k, n + 1) for k in range(n)]
            cc = mix(c, "#7f9a4d", t * .26)
            dark = mix(cc, "#0e1a14", .45)
            if snow:
                self.add(vs, fs, lambda p, nn, cc=cc, dark=dark: mix(mix(dark, cc, smooth(-.4, .2, nn.z)), snow, smooth(.1, .6, nn.z)), M, "fir", .1)
            else:
                self.add(vs, fs, lambda p, nn, cc=cc, dark=dark: mix(dark, cc, smooth(-.4, .3, nn.z)), M, "fir", .12)

    def tree(self, x, y, h, leaf="#6d8a3a", trunk="#5a4230", blobs=5, fruit=None, dz=0, spread=.36):
        """Broadleaf tree: a flared trunk, real boughs, and a crown of overlapping leaf masses."""
        rng = self.rng
        M = self.at(x, y, dz - .1, rng.uniform(0, 360))
        self.blocks.append((x, y, .35 + h * .055))
        lean = Vector((rng.uniform(-.08, .08), rng.uniform(-.08, .08), 0)) * h
        fork = lean * .5 + Vector((0, 0, h * .36))
        bark = lambda p, n: mix(trunk, mix(trunk, "#000000", .35), .5 + noise.noise(p * 2.2))
        self.tube([(0, 0, -.1), (0, 0, h * .06), lean * .25 + Vector((0, 0, h * .2)), fork, lean + Vector((0, 0, h * .66))],
                  [h * .085, h * .056, h * .042, h * .036, h * .012], 8, bark, M=M)
        for i in range(4):              # root flare
            a = TAU * i / 4 + rng.uniform(-.4, .4)
            self.tube([(math.cos(a) * h * .03, math.sin(a) * h * .03, h * .07), (math.cos(a) * h * .1, math.sin(a) * h * .1, .02), (math.cos(a) * h * .16, math.sin(a) * h * .16, -.12)],
                      [h * .03, h * .02, .02], 5, bark, "matte+", M=M)
        top, low = mix(leaf, "#ffffff", .14), mix(leaf, "#142014", .42)
        tone = lambda p, n: mix(low, top, smooth(-.7, .9, n.z))
        spots = [(lean + Vector((0, 0, h * .82)), h * .235)]
        n = max(5, blobs + 1)
        for i in range(n):
            a = TAU * i / n + rng.uniform(-.25, .25)
            rr = h * spread * rng.uniform(.56, .82)
            q = lean + Vector((rr * math.cos(a), rr * math.sin(a), h * rng.uniform(.54, .74)))
            spots.append((q, h * rng.uniform(.145, .2)))
            self.tube([fork - Vector((0, 0, h * rng.uniform(0, .08))), fork.lerp(q, .55) + Vector((0, 0, -h * .03)), q], [h * .024, h * .016, h * .006], 5, bark, "matte+", M=M)
        for q, r in spots:
            B = M @ T(*q, rz=rng.uniform(0, 360), s=(r, r, r * .8))
            self.crown(B, tone, leaf)
            for _ in range(3):          # smaller masses break the outline
                d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-.35, .8))).normalized()
                k = rng.uniform(.34, .52)
                self.ball(B @ T(*(d * .86), s=k), tone, 1, .2, "crown", .12, 1.6)
            if fruit:
                for _ in range(5):
                    d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-.7, .4))).normalized()
                    self.ball(B @ T(*(d * 1.0), s=(.12, .12, .145)), fruit, 1, 0, "matte+", .08)

    def crown(self, M, tone, c, sub=2, rough=.2):
        """A mass of leaves: a rough ball for the bake, real foliage on the web."""
        p, k = M.translation, M.to_scale()
        self.meta["crowns"].append([p.x, p.y, p.z, round(max(k), 2), round(k.z / max(k), 2), hexs(c)])
        self.ball(M, tone, sub, rough, "crown", .1, 1.7)

    def grass(self, x, y, s, c="#7c9a4a", blades=4):
        """A tall accent tuft; the lawn itself is grown on the web side from the flora map."""
        for _ in range(blades):
            M = self.at(x + self.rng.uniform(-.2, .2), y + self.rng.uniform(-.2, .2), -.03, self.rng.uniform(0, 360),
                        rx=self.rng.uniform(-22, 22))
            w, h = .045 * s, s * self.rng.uniform(.5, 1)
            self.add([(-w, 0, 0), (w, 0, 0), (w * .7, .05 * s, h * .55), (0, .16 * s, h), (-w * .7, .05 * s, h * .55)], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], c, M, "grass", .16)

    def runestone(self, x, y, h, text, rz=0, c="#8d9391", paint="#a5301f", s=.62, lean=3):
        M = self.at(x, y, -.25, rz, rx=lean)
        w = h * .36
        for k in (-.7, 0, .7):
            self.blocks.append((x + math.cos(math.radians(rz)) * w * k, y + math.sin(math.radians(rz)) * w * k, .55))
        poly = [(-w * .92, 0), (w, 0), (w * 1.05, h * .5), (w * .78, h * .86), (w * .2, h), (-w * .5, h * .95), (-w, h * .6)]
        self.slab(M, poly, h * .16, c, var=.1)
        band = [(-w * .7, h * .12), (-w * .78, h * .58), (-w * .4, h * .84), (w * .16, h * .88), (w * .6, h * .76),
                (w * .82, h * .5), (w * .72, h * .12)]
        F = M @ T(0, -h * .083, 0)
        for (ax, az), (bx, bz) in zip(band, band[1:]):
            d = Vector((bx - ax, 0, bz - az))
            self.box(F @ T(ax, 0, az) @ Matrix.Rotation(math.atan2(d.x, d.z), 4, "Y"), (.05 * h / 3, .05, d.length + .03), paint)
        self.runes(F @ T(0, 0, h * .46), text, s, paint, vertical=len(text) < 5)
        return M

    def fence(self, pts, c="#5f4a36", step=1.5):
        P = catmull([(x, y, 0) for x, y in pts], 4)
        acc, last = 0, None
        posts = []
        for a, b in zip(P, P[1:]):
            L = (b - a).length
            while acc < L:
                q = a.lerp(b, acc / L)
                posts.append(q)
                acc += step
            acc -= L
        for q in posts:
            self.box(self.at(q.x, q.y, -.2, self.rng.uniform(-20, 20), rx=self.rng.uniform(-5, 5)), (.13, .13, 1.25), c, taper=.7)
            self.blocks.append((q.x, q.y, .42))
            if last is not None:
                for t in (.33, .66):
                    self.blocks.append((lerp(last.x, q.x, t), lerp(last.y, q.y, t), .42))
                for hz in (.42, .76):
                    a = Vector((last.x, last.y, self.h(last.x, last.y) + hz))
                    b = Vector((q.x, q.y, self.h(q.x, q.y) + hz + self.rng.uniform(-.05, .05)))
                    self.tube([a, b], .045, 4, c)
            last = q

    def flame(self, p, s=1.0, c="#ffae45"):
        """Emissive core in Blender (so the bake catches its light); the web adds the moving flame."""
        p = Vector(p)
        self.ball(T(*p, s=(.16 * s, .16 * s, .26 * s)), c, 1, 0, "glow", .05)
        self.meta["flames"].append([p.x, p.y, p.z, s, int(c[1:3] > c[5:7])])        # last: burns warm even where fire is cold

    def brazier(self, x, y, h=1.7, s=1.0, c="#3a3b3d", dz=0, fc="#ffae45"):
        M = self.at(x, y, dz, self.rng.uniform(0, 90))
        self.blocks.append((x, y, .5 * s))
        for a in range(3):
            q = TAU * a / 3
            self.tube([(math.cos(q) * .42 * s, math.sin(q) * .42 * s, 0), (math.cos(q) * .08, math.sin(q) * .08, h * .55),
                       (math.cos(q) * .3 * s, math.sin(q) * .3 * s, h)], .04 * s, 4, c, M=M)
        self.lathe(M @ T(0, 0, h - .12), [(.1 * s, 0), (.36 * s, .1), (.46 * s, .32 * s), (.38 * s, .3 * s)], 12, c)
        self.lathe(M @ T(0, 0, h * .5), [(.13 * s, 0), (.15 * s, .03), (.13 * s, .06)], 8, c, "matte+")
        for i in range(6):
            a = TAU * i / 6
            self.ball(M @ T(math.cos(a) * .2 * s, math.sin(a) * .2 * s, h + .14 * s, s=.1 * s), "#2a2320", 1, .3, "matte+")
        self.flame(M @ Vector((0, 0, h + .3 * s)), s, fc)

    def shield(self, M, r, c1, c2, m="matte", rimc="#44403a", boss="#b9b7ab"):
        n = 12
        vs = [(0, 0, .12 * r)] + [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), 0) for i in range(n)]
        fs = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
        s = self
        for i, f in enumerate(fs):
            s.add([vs[j] for j in f], [(0, 1, 2)], c1 if (i // 3) % 2 else c2, M, m, .04)
        s.cyl(M @ T(0, 0, -.06 * r), r * 1.05, r * 1.02, .07 * r, n, rimc, m)
        s.cyl(M @ T(0, 0, .06 * r), r * .24, r * .12, .16 * r, 8, boss, m if m == "gold" else "matte")

    def barrel(self, M, r=.45, h=1.1, c="#7a5636"):
        self.lathe(M, [(r * .82, 0), (r, h * .3), (r, h * .7), (r * .82, h), (r * .74, h * .97)], 10, c, var=.1)
        for z in (.2, .78):
            self.lathe(M, [(r * .97, h * z), (r * 1.03, h * z), (r * 1.03, h * (z + .07)), (r * .97, h * (z + .07))], 10, "#3f3d3b")

    def crate(self, M, s=.9, c="#8a6a45"):
        self.box(M, (s, s, s * .85), c, var=.08)
        for sx in (-1, 1):
            for sy in (-1, 1):
                self.box(M @ T(sx * s * .47, sy * s * .47, 0), (s * .12, s * .12, s * .88), mix(c, "#000000", .35))
        self.box(M @ T(0, 0, s * .84), (s * 1.04, s * .16, s * .05), mix(c, "#000000", .35))

    def longhouse(self, x, y, rz, L=11, W=5, H=2.2, roof="#55523f", wall="#6d5138", door="#a5301f", z=None, RH=3.6,
                  trim="#3f2f24", m_roof="matte", m_trim="matte"):
        """Bowed walls and roof ridge, crossed gable beasts, like the reconstructed halls at Trelleborg."""
        z = self.h(x, y) if z is None else z
        M = T(x, y, z - .15, rz=rz)
        n = 8

        def ring(t):
            u = 2 * t - 1
            bow = 1 - .24 * u * u
            return u * L / 2, W / 2 * bow, H * (1 - .1 * u * u), RH * (1 - .16 * (1 - u * u)) + H

        R = [ring(i / n) for i in range(n + 1)]
        for i in range(n):
            (x0, w0, h0, r0), (x1, w1, h1, r1) = R[i], R[i + 1]
            e = 1.22
            for s in (1, -1):
                q = [(x0, s * w0, 0), (x1, s * w1, 0), (x1, s * w1, h1), (x0, s * w0, h0)]
                self.add(q, [(0, 1, 2, 3)[::-1] if s > 0 else (0, 1, 2, 3)], wall, M, var=.12)
                a = [(x0, s * w0 * e, h0 - .35), (x1, s * w1 * e, h1 - .35), (x1, 0, r1), (x0, 0, r0)]
                mid = [(x0, s * w0 * .62, lerp(h0, r0, .5) - .1), (x1, s * w1 * .62, lerp(h1, r1, .5) - .1)]
                for quad in ([a[0], a[1], mid[1], mid[0]], [mid[0], mid[1], a[2], a[3]]):
                    self.add(quad, [(0, 1, 2, 3)[::-1] if s > 0 else (0, 1, 2, 3)], roof, M, m_roof, .13)
                    dn = [(p[0], p[1], p[2] - .12) for p in quad]
                    self.add(dn, [(0, 1, 2, 3) if s > 0 else (0, 1, 2, 3)[::-1]], trim, M)
            if i % 2 == 0:
                for s in (1, -1):
                    self.tube([(x0, s * w0 * 1.3, 0), (x0, s * w0 * 1.02, h0 * .95)], .09, 4, trim, M=M)
        for e, s in ((0, -1), (n, 1)):
            xx, w, hh, rr = R[e]
            self.add([(xx, -w, 0), (xx, w, 0), (xx, w, hh), (xx, 0, rr - .1), (xx, -w, hh)],
                     [(0, 1, 2, 3, 4) if s > 0 else (4, 3, 2, 1, 0)], wall, M, var=.1)
            self.box(M @ T(xx + s * .06, 0, 0), (.1, 1.25, 1.95), door)
            self.box(M @ T(xx + s * .1, 0, 1.95), (.16, 1.6, .16), trim, m_trim)
            for k in (-1, 1):
                self.box(M @ T(xx + s * .1, k * .72, 0), (.16, .16, 2.0), trim, m_trim)
                # barge boards crossing into beast heads
                a = Vector((xx + s * .28, k * w * 1.25, hh - .45))
                b = Vector((xx + s * .28, 0, rr + .05))
                d = (b - a)
                tip = b + d.normalized() * 1.25
                self.tube([a, b, tip, tip + Vector((0, -k * .32, .42)), tip + Vector((0, -k * .78, .34))],
                          [.11, .13, .1, .13, .035], 4, trim, m_trim, M=M)
        return M

    def longship(self, M, L=13, W=2.8, hull="#6a4a30", sail=("#d8d2c0", "#a5301f"), shields=True, furled=False,
                 sc=("#a5301f", "#d9b04a", "#2f5a73", "#e6e2d5")):
        n = 14
        rows = []
        for i in range(n + 1):
            u = 2 * i / n - 1
            w = W / 2 * (1 - abs(u) ** 2.6)
            k = .1 + 1.25 * abs(u) ** 3.2
            x = u * L / 2
            rows.append([(x, w, k + 1.05), (x, w * .84, k + .5), (x, w * .4, k + .08), (x, 0, k - .12),
                         (x, -w * .4, k + .08), (x, -w * .84, k + .5), (x, -w, k + 1.05)])
        vs = [p for r in rows for p in r]
        fs, fi = [], []
        for i in range(n):
            for j in range(6):
                a, b = i * 7 + j, i * 7 + j + 1
                fs.append((a, b, b + 7, a + 7)[::-1])
                fi.append((a, b, b + 7, a + 7))
        self.add(vs, fs, lambda p, q: hull, M, var=.12)
        ins = [(p[0], p[1] * .93, p[2] + .02) for p in vs]
        self.add(ins, fi, mix(hull, "#000000", .3), M, var=.1)
        deck = [(r[1][0], r[1][1], .72) for r in rows[2:-2]] + [(r[5][0], r[5][1], .72) for r in rows[2:-2]][::-1]
        self.add(deck, [tuple(range(len(deck)))[::-1]], mix(hull, "#d8b98a", .35), M)
        for s in (-1, 1):
            b = Vector((s * L / 2, 0, 1.2))
            neck = catmull([b + Vector((-s * .9, 0, -.6)), b, b + Vector((s * .75, 0, 1.1)), b + Vector((s * .55, 0, 2.2)),
                            b + Vector((s * 1.05, 0, 2.6))], 4)
            self.tube(neck, [.2, .2, .17, .15, .06], 5, mix(hull, "#000000", .15), M=M)
            if s > 0:
                self.ball(M @ T(b.x + .72, 0, 3.72, s=(.42, .2, .24)), mix(hull, "#000000", .15), 1)
        if shields:
            for i in range(3, n - 2):
                r = rows[i]
                for s in (-1, 1):
                    p = r[0] if s > 0 else r[6]
                    k = sc[i % len(sc)]
                    self.shield(M @ T(p[0], p[1] + s * .1, p[2] - .12, rx=-90 * s), .4, k, sc[(i + 1) % len(sc)])
        self.cyl(M @ T(0, 0, .5), .13, .08, 7.4, 6, "#4a3526")
        self.tube([(0, -2.9, 6.7), (0, 2.9, 6.7)], .09, 5, "#4a3526", M=M)
        if not furled:
            k = 8
            for j in range(k):
                y0, y1 = -2.7 + 5.4 * j / k, -2.7 + 5.4 * (j + 1) / k
                for q in range(4):
                    def P(y, t):
                        belly = .95 * math.sin(math.pi * t) * (1 - .35 * (y / 2.7) ** 2)
                        return (.15 + belly, y * (1 - .06 * t), 6.65 - 4.3 * t)
                    quad = [P(y0, q / 4), P(y1, q / 4), P(y1, (q + 1) / 4), P(y0, (q + 1) / 4)]
                    c = sail[j % 2]
                    self.add(quad, [(0, 1, 2, 3)], c, M, "leaf", .03)
                    self.add(quad, [(3, 2, 1, 0)], mix(c, "#000000", .12), M, "leaf", .03)
        for s in (-1, 1):
            self.tube([(0, 0, 7.6), (s * L * .44, 0, 1.9)], .025, 3, "#2f2620", M=M)

    def cloud(self, M, c="#eef1f2", n=5):
        for i in range(n):
            r = self.rng.uniform(.6, 1.2) * (1 - abs(i - n / 2) / n * .8)
            self.ball(M @ T((i - n / 2) * .95, self.rng.uniform(-.4, .4), r * .25, s=(r, r * .9, r * .6)), c, 2, .1, "cloud", .02)

    def dead_tree(self, x, y, h, c="#4a4749", dz=0):
        M = self.at(x, y, dz - .2, self.rng.uniform(0, 360))
        self.blocks.append((x, y, .3 + h * .05))
        rng = self.rng

        def limb(p, d, L, r, lvl):
            pts = [p]
            q = p.copy()
            dd = d.copy()
            for _ in range(3):
                dd = (dd + Vector((rng.uniform(-.35, .35), rng.uniform(-.35, .35), rng.uniform(-.1, .3)))).normalized()
                q = q + dd * L / 3
                pts.append(q.copy())
            self.tube(pts, [r, r * .75, r * .55, r * .3], (7, 5, 4, 3)[lvl], c, "matte" if lvl < 2 else "matte+", M=M)
            if lvl < 3:
                for _ in range((4, 3, 2)[lvl]):
                    a = rng.uniform(0, TAU)
                    nd = (dd * .6 + Vector((math.cos(a), math.sin(a), rng.uniform(.1, .7)))).normalized()
                    limb(pts[rng.choice([2, 3])], nd, L * .55, r * .42, lvl + 1)

        limb(Vector((0, 0, 0)), Vector((0, 0, 1)), h * .6, h * .055, 0)

    def root(self, pts, r0, r1, c="#4b423b", n=9, k=6):
        P = catmull(pts, k)
        N = len(P)
        P = [p + Vector((noise.noise(p * .3), noise.noise(p * .3 + Vector((9, 0, 0))), 0)) * r0 * .5 for p in P]
        self.tube(P, [lerp(r0, r1, (i / (N - 1)) ** .8) * (1 + .14 * noise.noise(p * .8)) for i, p in enumerate(P)], n, c, var=.1, twist=.12)

    # --------------------------------------------------------------- markers
    def relic(self, rid, pos, cam, reach=5.0):
        """A find: where it is, where to view it from, and how close one must stand."""
        self.meta["relics"].append({"id": rid, "pos": list(pos), "cam": list(cam), "reach": reach})

    def spawn(self, x, y, yaw=0):
        self.meta["spawn"], self.meta["yaw"] = [x, y, self.h(x, y)], yaw

    # ------------------------------------------------------- to Blender objects
    def objects(self):
        out = []
        for key, s in self.soups.items():
            base = key.rstrip("+^")
            me = bpy.data.meshes.new(f"{self.id}_{key}")
            me.from_pydata([tuple(v) for v in s.v], [], s.f)
            ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
            buf = []
            for f, c in zip(s.f, s.c):
                buf += [max(0, c[0]), max(0, c[1]), max(0, c[2]), 1.0] * len(f)
            ca.data.foreach_set("color", buf)
            if s.uv:
                me.uv_layers.new(name="grain").data.foreach_set("uv", [q for f in s.uv for p in f for q in p])
            me.materials.append(material(base))
            ob = bpy.data.objects.new(base + ("_fine" if key.endswith("+") else "_big" if key.endswith("^") else ""), me)
            bpy.context.scene.collection.objects.link(ob)
            out.append(ob)
        return out


# ------------------------------------------------------------------ materials
GLOW = {"glow": 6.0, "lava": 5.0, "bifrost": 1.6}


def material(key):
    name = f"m_{key}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mt = bpy.data.materials.new(name)
    mt.use_nodes = True
    nt = mt.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    at = nt.nodes.new("ShaderNodeVertexColor")
    at.layer_name = "Col"
    if key in GLOW:
        sh = nt.nodes.new("ShaderNodeEmission")
        sh.inputs["Strength"].default_value = GLOW[key]
        nt.links.new(at.outputs["Color"], sh.inputs["Color"])
    else:
        sh = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(at.outputs["Color"], sh.inputs["Base Color"])
        rough, metal = {"gold": (.35, .8), "ice": (.18, 0), "water": (.12, 0)}.get(key, (.9, 0))
        sh.inputs["Roughness"].default_value = rough
        sh.inputs["Metallic"].default_value = metal
    nt.links.new(sh.outputs[0], out.inputs["Surface"])
    return mt


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    return sc


def world_flat(c, strength=1.0):
    nt = bpy.context.scene.world.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputWorld")
    b = nt.nodes.new("ShaderNodeBackground")
    b.inputs["Color"].default_value = (*col(c), 1)
    b.inputs["Strength"].default_value = strength
    nt.links.new(b.outputs[0], o.inputs[0])


def world_sky(low, high, strength=1.0):
    nt = bpy.context.scene.world.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputWorld")
    b = nt.nodes.new("ShaderNodeBackground")
    r = nt.nodes.new("ShaderNodeValToRGB")
    s = nt.nodes.new("ShaderNodeSeparateXYZ")
    g = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(g.outputs["Generated"], s.inputs[0])
    nt.links.new(s.outputs["Z"], r.inputs[0])
    r.color_ramp.elements[0].position = 0.0
    r.color_ramp.elements[0].color = (*col(low), 1)
    r.color_ramp.elements[1].position = 0.55
    r.color_ramp.elements[1].color = (*col(high), 1)
    nt.links.new(r.outputs[0], b.inputs["Color"])
    b.inputs["Strength"].default_value = strength
    nt.links.new(b.outputs[0], o.inputs[0])


# ------------------------------------------------------------ bake and export
NO_BAKE = {"glow", "lava", "bifrost", "water", "cloud"}


def bake(objs, samples=192, sky="#ffffff", floor=.24):
    """albedo x (sky light + bounce + glow spill) into a corner colour attribute."""
    sc = bpy.context.scene
    world_flat(sky, 1.0)
    sc.cycles.samples = samples
    sc.cycles.max_bounces = 3
    sc.cycles.use_denoising = False
    sc.render.bake.target = "VERTEX_COLORS"
    sc.render.bake.margin = 0
    for ob in objs:
        if ob.name.split(".")[0].replace("_fine", "").replace("_big", "") in NO_BAKE:
            continue
        me = ob.data
        b = me.color_attributes.new("Bake", "FLOAT_COLOR", "CORNER")
        me.color_attributes.active_color = b
        for o in bpy.context.selected_objects:
            o.select_set(False)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        metal = None
        if ob.name.startswith("gold"):
            metal = next(n for n in me.materials[0].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Metallic"]
            keep, metal.default_value = metal.default_value, 0
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT", "COLOR"}, target="VERTEX_COLORS")
        if metal is not None:
            metal.default_value = keep
        n = len(me.loops) * 4
        A, B = np.empty(n, np.float32), np.empty(n, np.float32)
        me.color_attributes["Col"].data.foreach_get("color", A)
        me.color_attributes["Bake"].data.foreach_get("color", B)
        # Soften occlusion a little, and never let a corner buried in another mesh go fully black.
        k = B / np.maximum(A, 1e-5)
        k = np.where(k < 1, np.maximum(k, 0) ** .78, k)
        B = np.minimum(1, np.maximum(A * k, A * floor))
        shut = np.clip(np.stack([k[0::4], k[1::4], k[2::4]]).min(0), 0, 1)
        B[3::4] = np.where(np.isfinite(shut), shut, 1)       # how open to the sky: the web shades snow and firelight with it
        me.color_attributes["Bake"].data.foreach_set("color", B)
    return objs


def finalize(objs):
    """Keep one colour attribute (the baked one where there is one) for export."""
    for ob in objs:
        me = ob.data
        if "Bake" in me.color_attributes:
            me.color_attributes.remove(me.color_attributes["Col"])
            me.color_attributes["Bake"].name = "Col"
        me.color_attributes.active_color = me.color_attributes["Col"]
        me.color_attributes.render_color_index = 0


def export(objs, path, skins=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for o in bpy.context.scene.objects:
        o.select_set(o in objs)
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True, export_normals=False, export_texcoords=True,
        export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True,
        export_yup=True, export_animations=False, export_skins=skins, export_morph=False)


def grids(stage, cell=.5):
    """What the web needs to know about the ground, as four layers on one grid:
    top    tallest solid surface in cm, odd = liquid (camera, raven)
    walk   floor height in cm wherever someone on foot can get to from the spawn, else -32768
    earth  the bare terrain in cm (water depth, shoreline foam)
    flora  r, g, b, density of the grass
    """
    skip = {"cloud", "grass", "beam", "glow", "leaf", "fir", "crown"}
    V, F, W, LV, LF = [], [], [], [], []
    HV, HF = [], []
    for key, sp in stage.soups.items():
        k = key.rstrip("+^")
        if k in ("water", "lava"):
            o = len(LV)
            LV += sp.v
            LF += [[i + o for i in f] for f in sp.f]
            W += [k == "lava"] * len(sp.f)
            continue
        if k not in ("cloud", "grass", "beam", "glow", "bifrost"):
            o = len(HV)
            HV += sp.v
            HF += [[i + o for i in f] for f in sp.f]
        if k in skip:
            continue
        o = len(V)
        V += sp.v
        F += [[i + o for i in f] for f in sp.f]
    solid = BVHTree.FromPolygons(V, F)
    wall = BVHTree.FromPolygons(HV, HF)
    liquid = BVHTree.FromPolygons(LV, LF) if LF else None
    half = math.ceil(stage.R * 1.15 / cell)
    n = half * 2 + 1
    down, NO = Vector((0, 0, -1)), -32768
    top, earth, floors, wet = [NO] * (n * n), [-4000] * (n * n), [()] * (n * n), {}
    xy = lambda c: ((c % n - half) * cell, -(c // n - half) * cell)          # rows run along web +z, i.e. Blender -y
    inside = lambda x, y, m: math.hypot(x, y) < stage.rim(math.atan2(y, x)) + m
    for c in range(n * n):
        x, y = xy(c)
        if not inside(x, y, 1.0):
            top[c] = -4000
            continue
        if inside(x, y, 0):
            earth[c] = max(-4000, int(stage.h(x, y) * 100))
        lq = liquid.ray_cast(Vector((x, y, 120)), down) if liquid else (None,) * 4
        z, depth, prev, out = 120.0, 0, 200.0, []
        first = None
        for _ in range(24):
            hit = solid.ray_cast(Vector((x, y, z)), down)
            if not hit[0]:
                break
            hz = hit[0].z
            if first is None:
                first = hz
            if hit[1].z > 0:
                if depth == 0 and hit[1].z > .5 and prev - hz > 1.95:
                    out.append(hz)
                depth += 1
            else:
                depth -= 1
            prev, z = hz, hz - .004
        lz = lq[0].z if lq[0] else -99
        if first is None and lz < -90:
            top[c] = -4000
            continue
        t = max(first if first is not None else -99, lz)
        top[c] = max(-4000, min(32000, int(t * 50) * 2)) + (1 if lz >= t - .01 else 0)
        if lz > -90:
            lava = W[lq[2]]
            out = [q for q in out if q > lz + .25 or (not lava and q > lz - .5)]
            wet[c] = lz
        if inside(x, y, -.9):
            floors[c] = tuple(out)
    for bx, by, r in stage.blocks:
        ci, cj, k = bx / cell + half, -by / cell + half, int(r / cell) + 1
        for j in range(int(cj) - k, int(cj) + k + 2):
            for i in range(int(ci) - k, int(ci) + k + 2):
                if 0 <= i < n and 0 <= j < n:
                    x, y = xy(j * n + i)
                    if math.hypot(x - bx, y - by) < r:
                        floors[j * n + i] = ()
    near8 = (-1, 1, -n, n, -n - 1, -n + 1, n - 1, n + 1)
    even = lambda c, z: sum(any(abs(q - z) < .36 for q in floors[c + d]) for d in near8) >= 4
    sx, sy, sz = stage.meta["spawn"]
    c0 = min((c for c in range(n * n) if floors[c]), key=lambda c: math.dist(xy(c), (sx, sy)))
    z0 = min(floors[c0], key=lambda q: abs(q - sz))

    def flood(ban):
        got, tight, todo = {c0: z0}, set(), [c0]
        while todo:
            c = todo.pop()
            z = got[c]
            x, y = xy(c)
            for d in (-1, 1, -n, n):
                e = c + d
                if e in ban:
                    continue
                cand = [q for q in floors[e] if abs(q - z) <= 1.05]
                if not cand:
                    continue
                q = min(cand, key=lambda q: abs(q - z))
                if abs(q - z) > .5 and not (even(c, z) and even(e, q)):      # a ledge you can hop, not a cliff you can climb
                    continue
                ex, ey = xy(e)
                hi, dv = max(z, q), Vector((ex - x, ey - y, 0)).normalized()
                if any(wall.ray_cast(Vector((x, y, hi + h)), dv, cell)[0] for h in (.55, 1.05, 1.6)):
                    tight.add(c)
                    tight.add(e)
                    continue
                if e not in got:
                    got[e] = q
                    todo.append(e)
        return got, tight

    _, tight = flood(set())
    tight.discard(c0)
    walk, _ = flood(tight)
    for r in stage.meta["relics"]:
        d = min(math.hypot(xy(c)[0] - r["pos"][0], xy(c)[1] - r["pos"][1]) for c in walk)
        flag = "" if d < r["reach"] - 1.2 else "   <-- OUT OF REACH"
        print(f"## {stage.id}: {r['id']} can be reached to within {d:.1f} (needs {r['reach']}){flag}")
    if stage.meta.get("gate"):
        (gx, gy, _), a = stage.meta["gate"]["pos"], math.radians(stage.meta["gate"]["yaw"])
        off = max(min(math.dist(xy(c), (gx + k * math.sin(a), gy - k * math.cos(a))) for c in walk) for k in (-1.6, -.8, 0, .8, 1.6))
        print(f"## {stage.id}: the gate to the next realm " + ("can be walked through" if off < .4 else "IS BLOCKED"))
    print(f"## {stage.id}: {len(walk) * cell * cell:.0f} square units to walk on")
    stage.walk = {xy(c): z for c, z in walk.items()}
    flora = bytearray(n * n * 4)
    if stage.flora:
        for c in range(n * n):
            x, y = xy(c)
            if earth[c] <= -3900 or (c in wet and wet[c] > earth[c] / 100 - .12):
                continue
            t = top[c] / 100
            if c in walk and abs(walk[c] - earth[c] / 100) > .12:            # floors, bridges, steps
                continue
            if c not in walk and t - earth[c] / 100 > .25:
                continue
            cc, dn = stage.flora(x, y)
            g = [int(255 * min(1, max(0, v)) ** (1 / 2.2)) for v in col(cc)]
            flora[c * 4:c * 4 + 4] = bytes((*g, int(255 * max(0, min(1, dn)))))
    os.makedirs(WORLD, exist_ok=True)
    w = [int(round(walk[c] * 100)) if c in walk else NO for c in range(n * n)]
    with open(os.path.join(WORLD, f"{stage.id}.bin"), "wb") as f:
        for layer in (top, w, earth):
            f.write(struct.pack(f"<{n * n}h", *layer))
        f.write(flora)
    stage.meta["grid"] = {"n": n, "cell": cell}


def web(p):
    return [round(p[0], 2), round(p[2], 2), round(-p[1], 2)]


def write_meta(stage):
    m = dict(stage.meta)
    m["spawn"] = web(m["spawn"])
    m["relics"] = [{**r, "pos": web(r["pos"]), "cam": web(r["cam"])} for r in m["relics"]]
    if m.get("gate"):
        m["gate"] = {**m["gate"], "pos": web(m["gate"]["pos"])}
    m["labels"] = [{**r, "pos": web(r["pos"])} for r in m["labels"]]
    m["flames"] = [[*web(f[:3]), round(f[3], 2), *f[4:]] for f in m["flames"]]
    m["smoke"] = [[*web(f[:3]), *f[3:]] for f in m["smoke"]]
    m["flocks"] = [{**f, "pos": web(f["pos"])} for f in m["flocks"]]
    m["firs"] = [[*web(f[:3]), *f[3:]] for f in m["firs"]]
    m["crowns"] = [[*web(f[:3]), *f[3:]] for f in m["crowns"]]
    for f in m["folk"]:
        def floor(x, y):
            c = [z for (a, b), z in stage.walk.items() if abs(a - x) < .3 and abs(b - y) < .3]
            return c[0] if c else stage.h(x, y)
        if f.get("z") is None:
            f["z"] = floor(f["x"], f["y"])
        f["pos"] = web((f.pop("x"), f.pop("y"), f.pop("z")))
        if f.get("path"):
            f["path"] = [web((x, y, floor(x, y))) for x, y in f["path"]]
    os.makedirs(WORLD, exist_ok=True)
    with open(os.path.join(WORLD, f"{stage.id}.json"), "w") as f:
        json.dump(m, f, separators=(",", ":"))


def render(path, eye, target, lens=32, size=(1200, 750), sun=None, samples=48, exposure=0.0, scale=100):
    sc = bpy.context.scene
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.lens = lens
    cam.data.clip_end = 900
    cam.location = eye
    cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    lamp = None
    if sun:
        lamp = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sc.collection.objects.link(lamp)
        d, c, e = sun
        lamp.data.color = col(c)
        lamp.data.energy = e
        lamp.data.angle = .02
        lamp.rotation_euler = (-Vector(d)).to_track_quat("-Z", "Y").to_euler()
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 5
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = scale
    sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    if lamp:
        bpy.data.objects.remove(lamp)


import props  # noqa: E402  (needs everything above)

for _k, _v in vars(props.Props).items():
    if not _k.startswith("__"):
        setattr(Stage, _k, _v)
