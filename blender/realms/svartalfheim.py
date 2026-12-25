"""Svartalfheim: the dwarves' hollow. A forge, an anchor still warm, and a full wall of tools."""
from common import *
from props import wobble


def gear(s, M, r, w, n, c, m="gold"):
    P = []
    for i in range(n * 4):
        a = TAU * i / (n * 4)
        q = r if i % 4 in (1, 2) else r * .84
        P.append((q * math.cos(a), q * math.sin(a)))
    s.slab(M, P, w, c, m, .05)
    s.cyl(M @ T(0, w * .75, 0, rx=90), r * .3, r * .3, w * 1.5, 8, mix(c, "#000000", .4), m)
    for i in range(5):
        a = TAU * i / 5
        s.cyl(M @ T(r * .56 * math.cos(a), w * .58, r * .56 * math.sin(a), rx=90), r * .13, r * .13, w * 1.16, 6, "#1d1a22")


def anchor(s, M, k=1.0, hot=True):
    iron = "#4a4c55"
    s.tube([(0, 0, .9 * k), (0, 0, 7.4 * k)], [.42 * k, .3 * k], 8, iron, "gold", M=M)
    s.tube([(-2.2 * k, 0, 6.5 * k), (2.2 * k, 0, 6.5 * k)], .24 * k, 7, iron, "gold", M=M)
    for q in (-1, 1):
        s.ball(M @ T(q * 2.3 * k, 0, 6.5 * k, s=.38 * k), iron, 1, 0, "gold")
    ring = [(.75 * k * math.cos(a), 0, 8.1 * k + .75 * k * math.sin(a)) for a in [TAU * i / 12 for i in range(13)]]
    s.tube(ring, .15 * k, 6, iron, "gold", caps=False, M=M)
    arc = [(3.3 * k * math.sin(a), 0, 3.6 * k - 3.3 * k * math.cos(a)) for a in [math.radians(-72 + 144 * i / 12) for i in range(13)]]
    s.tube(arc, [.16 * k, .36 * k, .5 * k, .36 * k, .16 * k], 8,
           (lambda p, n: mix("#ff7a2a", iron, smooth(.4, 2.4, (M.inverted() @ p).z))) if hot else iron, "gold", M=M)
    if hot:
        s.tube([(a[0], a[1] - .02, a[2]) for a in arc[4:9]], [.3 * k, .53 * k, .3 * k], 8, "#ff8a35", "glow", M=M)
    for q in (-1, 1):
        t = Vector(arc[-1 if q > 0 else 0])
        s.add([tuple(t + Vector((q * .5 * k, 0, 1.0 * k))), tuple(t + Vector((-q * .95 * k, -.55 * k, -.15 * k))),
               tuple(t + Vector((-q * .95 * k, .55 * k, -.15 * k))), tuple(t + Vector((q * .5 * k, 0, -.6 * k)))],
              [(0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)] if q > 0 else [(0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 3)], iron, M, "gold")


def build():
    s = Stage("svartalfheim", 36, 61, .05)
    s.landing = [(0, -27), (0, -9)]

    def height(x, y):
        r = math.hypot(x, y)
        z = 1.2 + 1.2 * fbm(x, y, .07)
        gate = smooth(5, 11, math.hypot(x * 1.0, y + 34))
        wall = smooth(23, 35, r + 5 * fbm(x, y, .06)) * (10 + 11 * abs(noise.noise(Vector((x * .1, y * .1, 2)))))
        step = math.floor(wall / 2.6) * 2.6
        return z + lerp(wall, step, .75) * gate

    s.height = height
    s.flat(0, 9, 10, 1.8)
    s.flat(-14, -5, 5.2, 1.4)
    s.flat(15, 0, 5.2, 1.5)
    s.flat(0, -29, 5, 1.2)

    path = [(0, -36), (0, -20), (-1, -8), (0, 0)]
    ch = [(0, 14), (-6, 10.5), (-9, 5), (-8, -1), (-3, -5.5), (5, -7), (13, -11), (22, -13), (30, -17)]

    def ground(p, n):
        g = mix("#4a4358", "#5e5468", .5 + fbm(p.x, p.y, .1) * 1.8)
        g = mix("#7b6a66", g, smooth(1.2, 2.2, seg_dist(p.x, p.y, path)[0]))
        g = mix("#2a2430", g, smooth(.7, 1.6, seg_dist(p.x, p.y, ch)[0]))
        return mix("#3d374a", g, smooth(.5, .85, n.z))

    s.terrain(ground, .92, "#3c3648", "#1d1a26", 22)

    # a running channel of molten metal, from the furnace to the sea of night
    P = catmull([Vector((x, y, 0)) for x, y in ch], 7)
    vs, fs = [], []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        nn = Vector((-d.y, d.x, 0))
        for k in (-1, 1):
            q = p + nn * k * .62
            vs.append(Vector((q.x, q.y, max(s.h(p.x, p.y), s.h(q.x, q.y)) + .14)))
        for k in (-1, 1):
            q = p + nn * k * .95
            if i % 2 == 0:
                s.box(T(q.x, q.y, s.h(q.x, q.y) - .25, rz=math.degrees(math.atan2(d.y, d.x)) + s.rng.uniform(-6, 6)), (1.15, .42, .62), "#3a3546", var=.14)
    fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[::-1] for i in range(len(P) - 1)]
    s.add(vs, fs, "#ff7a1f", None, "lava", .05)

    # the furnace -------------------------------------------------------------
    z = s.h(0, 16)
    F = T(0, 17, z - .3)
    s.lathe(F, [(5.2, 0), (4.7, 2.5), (3.5, 5.2), (2.6, 9), (2.3, 13.2), (2.9, 13.8), (2.9, 14.6), (2.2, 14.6), (2.0, 13.2)], 12, "#544a5c", var=.13)
    for h, r in ((2.4, 4.85), (5.2, 3.62), (9, 2.75)):
        s.lathe(F, [(r, h), (r + .16, h + .05), (r + .16, h + .5), (r, h + .55)], 12, "#b98236", "gold")
    s.cyl(F @ T(0, 0, 13.4), 2.0, 2.0, .2, 12, "#ff8a2a", "glow")
    s.box(F @ T(0, -4.1, .2), (4.4, 2.6, 4.6), "#463d50", taper=.86)
    s.slab(F @ T(0, -5.36, 0), [(-1.35, .3), (1.35, .3), (1.35, 2.5), (.7, 3.4), (-.7, 3.4), (-1.35, 2.5)], .1, "#ff7a1f", "glow")
    for x in (-.8, 0, .8):
        s.box(F @ T(x, -5.5, .3), (.14, .14, 2.9), "#1d1a22")
    s.runes(F @ T(0, -5.42, 4.1), "niþauiliR", .62, "#e0a83a", "gold")
    for k in (-1, 1):                                             # bellows and pipes
        s.tube([(k * 3.6, -1, 5.5), (k * 6.4, -1.5, 6.5), (k * 7.6, -2, 4), (k * 7.6, -2, -.5)], .5, 8, "#6d5a4c", M=F)
        s.lathe(F @ T(k * 6.4, -4.8, 0), [(1.15, 0), (1.25, .4), (.95, .7), (1.2, 1.1), (.9, 1.5), (1.1, 1.9), (.6, 2.2)], 9, "#7a4f36")
    gear(s, F @ T(-4.6, -3.4, 7.2, rz=-24), 2.1, .4, 12, "#b98236")
    gear(s, F @ T(-6.9, -2.6, 9.6, rz=-24, ry=12), 1.35, .4, 9, "#8a8d95")
    gear(s, F @ T(4.4, -3.2, 8.6, rz=22), 1.7, .4, 10, "#b98236")
    for i in range(5):
        s.ball(F @ T(s.rng.uniform(-.5, .5), s.rng.uniform(-.5, .5), 16 + i * 1.8, s=(1.2 + i * .45, 1.2 + i * .45, 1 + i * .3)), "#5a5262", 1, .25, "cloud")

    # the anchor on its anvil: jangkar -----------------------------------------
    z = s.h(0, 5)
    for i, (r, h) in enumerate(((4.4, .4), (3.8, .4))):
        s.cyl(T(0, 4.5, z - .15 + i * .38), r, r, h, 10, "#6a5f70")
    V = T(0, 5.0, z + .6)
    s.box(V, (3.6, 2.5, .8), "#3a3c46", "gold", .8)
    s.box(V @ T(0, 0, .8), (2.1, 1.6, 1.0), "#3a3c46", "gold", 1.0)
    s.box(V @ T(0, 0, 1.8), (4.6, 2.2, .95), "#4b4e59", "gold", 1.0)
    s.cyl(V @ T(2.3, 0, 2.3, ry=90), .46, .05, 1.8, 8, "#4b4e59", "gold")
    anchor(s, T(0, 3.9, z + .55, rx=-13), .92)
    gant = "#4c3a34"
    for k in (-1, 1):
        s.box(T(k * 4.4, 5.4, z), (.55, .55, 10.6), gant)
        s.tube([(k * 4.4, 5.4, z + 8), (k * 2.6, 5.4, z + 10.4)], .2, 5, gant)
    s.box(T(0, 5.4, z + 10.5), (10.4, .65, .6), gant)
    for i in range(9):
        s.ball(T(0, 5.15 - i * .02, z + 10.3 - i * .24, rz=90 * (i % 2), s=(.16, .05, .17)), "#8a8d95", 1, 0, "gold")
    H = T(3.4, 2.0, z + .75, rx=78, rz=38)
    s.tube([(0, 0, 0), (0, 0, 3.4)], .13, 6, "#6b4a34", M=H)
    s.box(H @ T(0, 0, 3.1), (1.5, .8, .8), "#8a8d95", "gold")
    s.relic("jangkar", (0, 4.2, z + 3.9), (-6.6, -5.6, z + 4.8))

    # wall of tools --------------------------------------------------------------
    z = s.h(15, 0)
    W = T(16.6, .8, z, rz=-68)
    s.box(W, (6.6, .3, 4.2), "#6b4a34", var=.1)
    for k in (-1, 1):
        s.box(W @ T(k * 3.3, 0, -.1), (.36, .46, 4.9), "#4c3a34")
    s.box(W @ T(0, 0, 4.4), (7.6, .5, .32), "#4c3a34")
    s.runes(W @ T(0, -.3, 4.56), "smiþia", .5, "#e0a83a", "gold")
    X = lambda x, zz, r=0: W @ T(x, -.32, zz, ry=r)
    st, wd = "#a9b1b8", "#8a6242"
    s.tube([(0, 0, 0), (0, 0, 1.7)], .06, 5, wd, M=X(-2.6, 1.6)); s.box(X(-2.6, 3.1), (.9, .3, .42), st, "gold")
    for k in (-1, 1):                                                        # tongs
        s.tube([(k * .24, 0, 0), (k * .06, 0, 1.1), (-k * .16, 0, 1.5), (-k * .03, 0, 1.8)], .045, 4, st, "gold", M=X(-1.55, 1.6))
    s.tube([(0, 0, 0), (0, 0, 1.8)], .055, 5, wd, M=X(-.6, 1.6))              # axe
    s.slab(X(-.6, 1.6), [(0, 1.3), (.5, 1.05), (.6, 1.5), (.5, 1.9), (0, 1.7)], .09, st, "gold")
    s.slab(X(.45, 1.55), [(-.14, .4), (.14, .4), (.12, 1.8), (0, 2.1), (-.12, 1.8)], .07, st, "gold")  # blade
    s.box(X(.45, 1.85), (.6, .16, .1), "#e0a83a", "gold"); s.box(X(.45, 1.45), (.1, .1, .42), wd)
    gear(s, X(1.55, 2.6), .52, .12, 9, "#e0a83a")
    s.tube([(.3 * math.cos(a), 0, .3 * math.sin(a)) for a in [TAU * i / 10 for i in range(11)]], .05, 4, st, "gold", caps=False, M=X(2.55, 3.1))
    s.tube([(0, 0, 0), (0, 0, 1.1)], .05, 4, st, "gold", M=X(2.55, 1.7))
    B = W @ T(-.2, -1.7, 0)
    s.box(B @ T(0, 0, .95), (5.4, 1.4, .2), "#8a6242", var=.1)
    for k in (-1, 1):
        for q in (-1, 1):
            s.box(B @ T(k * 2.4, q * .5, 0), (.2, .2, .98), "#4c3a34")
    s.crystal(B @ T(1.7, 0, 1.12), .22, .95, "#63e0d2", "glow")
    s.box(B @ T(-1.6, 0, 1.12, rz=14), (1.1, .8, .05), "#e6dcc0")
    s.box(B @ T(.1, .05, 1.15, rz=-20), (.9, .4, .3), "#4b4e59", "gold")
    s.relic("toolkit", (15.4, .3, z + 2.3), (9.2, -3.8, z + 3.5))

    # over the molten metal
    s.bridge((-1.2, -9.0, s.h(-1.2, -9.0) + .05), (-.6, -3.2, s.h(-.6, -3.2) + .05), 2.6, .75, "#6a5f70", stone=True)
    # smiths at work
    for x, y, r in ((-6.6, 1.4, 50), (7.4, -2.2, -40)):
        s.anvil(s.at(x, y, 0, r), 1.15)
    s.folk("dwarf", -7.5, 1.0, -62, "hammer", "s_smith", block=False)
    s.folk("dwarfb", 8.2, -1.7, 120, "hammer", "s_smith2", block=False)
    s.folk("dwarf", 4.6, -11.2, 150, "idle", "s_guide")
    s.folk("dwarfb", -11.6, -9.6, 40, "talk", "s_miner")
    s.folk("dwarfb", 5.2, 1.8, 110, "guard", s=1.05)
    s.box(s.at(-6.6, 1.4, .92, 50), (.9, .1, .05), "#ffb24a", "glow")
    s.box(s.at(7.4, -2.2, .92, -40), (.7, .12, .05), "#ff8a35", "glow")
    # Mjolnir, short in the handle, on show
    P = s.at(-6.4, -13.0, 0, 20)
    s.cyl(P, 1.0, .85, .45, 8, "#6a5f70")
    s.cyl(P @ T(0, 0, .45), .55, .48, .75, 8, "#544a5c")
    H = P @ T(0, 0, 1.24, ry=0)
    s.box(H, (.95, .5, .5), "#a9b1b8", "gold", .94)
    for k in (-1, 1):
        s.box(H @ T(k * .4, 0, -.02), (.1, .55, .54), "#e0a83a", "gold")
    s.tube([(0, 0, .5), (0, 0, 1.05)], .07, 7, "#5a3a2c", M=H)
    s.tube([(.11 * math.cos(a), 0, 1.14 + .11 * math.sin(a)) for a in [TAU * i / 8 for i in range(9)]], .025, 4, "#e0a83a", "gold", caps=False, M=H)
    s.runes(P @ T(0, -.52, .82), "miulnir", .22, "#63e0d2", "glow", w=.12)
    s.blocks.append((-6.4, -13.0, 1.2))
    # stock: bars of gold, heaps of ore and coal, racks, barrels
    s.ingots(s.at(-9.4, 9.6, 0, 40), "#e0a83a", 5)
    s.ingots(s.at(-11.0, 8.6, 0, 60), "#b9c0c8", 4)
    s.ingots(s.at(9.6, 9.2, 0, -35), "#d08a4a", 5)
    for x, y, c, k in ((8.6, 5.2, "#2a262e", 1.2), (-12.6, 3.6, "#2a262e", 1.0), (-16, -11.2, "#6f86a8", 1.0)):
        for i in range(26):
            a, r = s.rng.uniform(0, TAU), k * s.rng.uniform(0, 1) ** .7
            q = s.rng.uniform(.16, .32) * k
            s.ball(s.at(x + r * math.cos(a), y + r * math.sin(a), (1 - r / k) * .75 * k, a * 57, q), wobble(s.rng, c, .2), 1, .3)
        s.blocks.append((x, y, k))
    s.weapon_rack(s.at(11.4, 5.6, 0, -64), ("#5b4a7a", "#b98236"))
    s.weapon_rack(s.at(-12.8, -1.2, 0, 86), ("#b98236", "#2f7a78"))
    for x, y in ((10.6, 3.6), (11.2, 4.2), (-10.6, 1.0)):
        s.barrel(s.at(x, y), .42, 1.0, "#5c4334")
    s.crate(s.at(12.4, -4.8, 0, 30), .9, "#6b4a34")
    s.crate(s.at(13.3, -5.2, 0, 10), .7, "#7a5640")
    s.lathe(s.at(-5.0, 2.6), [(.42, 0), (.55, .5), (.5, .52), (.45, .4)], 12, "#5c4334")
    s.cyl(s.at(-5.0, 2.6, .36), .46, .46, .05, 12, "#3f7f93", "water")
    s.blocks.append((-5.0, 2.6, .7))
    s.table(s.at(5.6, -14.2, 0, 24), 2.4, feast=True)
    s.bench(s.at(5.2, -15.1, 0, 24), 2.0)
    for x, y in ((-3.6, -16.4), (3.6, -17.0), (-9.4, -3.0), (10.2, -7.4), (6.2, 7.6), (-4.6, -10.2)):
        s.lantern(x, y, 2.1, "#5a4a5c", "#ffb95a", 1.0)
    # timbering round the mine door, chains overhead
    for i in range(3):
        x, y = -16.6 + i * 1.7, -5.6 - i * .55
        for k in (-1, 1):
            X, Y = x + k * .75, y + k * 2.3
            s.box(s.at(X, Y, -.3, 72), (.3, .3, 4.2), "#5c4334")
            s.blocks.append((X, Y, .5))
        s.box(T(x, y, s.h(x, y) + 3.8, rz=72), (5.4, .34, .34), "#5c4334")
        s.lamp(T(x, y, s.h(x, y) + 3.8), "#63e0d2", .9, .4)
    for a, b in (((-4.4, 5.4, 11.6), (-9.0, 13.2, 9.4)), ((4.4, 5.4, 11.6), (9.2, 12.8, 9.0))):
        s.chain(a, b, 1.4, .2)
    s.cobbles(path, 1.3, "#7f7480", chance=.8)
    s.signpost(-2.0, -14.6, [("smiþia", 40, "#6b4a34"), ("akkiri", 78, "#7a5640")])
    s.flock("crow", 0, 0, 12, 9, 14)

    # sleeping door into the rock, ore cart, crystals ------------------------------
    z = s.h(-14, -5)
    D = T(-19.4, -6.6, z - .2, rz=72)
    s.slab(D, [(-3, 0), (3, 0), (3, 4.4), (1.7, 6.3), (-1.7, 6.3), (-3, 4.4)], 1.6, "#5e5468")
    s.slab(D @ T(0, -.72, 0), [(-2, 0), (2, 0), (2, 3.9), (1.1, 5.2), (-1.1, 5.2), (-2, 3.9)], .4, "#2c3440")
    s.tube([(-1.9, -1, .3), (-1.9, -1, 3.9), (-1.05, -1, 5.1), (1.05, -1, 5.1), (1.9, -1, 3.9), (1.9, -1, .3)], .08, 5, "#63e0d2", "glow", M=D)
    s.box(D @ T(0, -1, .2), (.07, .1, 4.7), "#63e0d2", "glow")
    s.runes(D @ T(0, -1.0, 3.2), "sintri", .55, "#63e0d2", "glow")
    for i in range(14):
        u = i / 13
        x, y = lerp(-17, -7.5, u), lerp(-9.5, -14.5, u)
        s.box(T(x, y, s.h(x, y) - .05, rz=-28), (.28, 1.9, .16), "#4c3a34")
    for k in (-.6, .6):
        pts = []
        for i in range(8):
            u = i / 7
            x, y = lerp(-17, -7.5, u) + k * .46, lerp(-9.5, -14.5, u) + k * .88
            pts.append((x, y, s.h(x, y) + .18))
        s.tube(pts, .055, 4, "#8a8d95", "gold")
    Q = T(-12.2, -12.0, s.h(-12.2, -12.0) + .25, rz=-28)
    s.box(Q @ T(0, 0, .3), (1.9, 1.3, .95), "#5a5f6a", "gold", 1.22)
    for a in (-.6, .6):
        for b in (-.66, .66):
            s.cyl(Q @ T(a, b + .06, .3, rx=90), .3, .3, .12, 8, "#2a2c33")
    for i in range(7):
        s.crystal(Q @ T(s.rng.uniform(-.6, .6), s.rng.uniform(-.35, .35), 1.05, rx=s.rng.uniform(-35, 35), ry=s.rng.uniform(-35, 35)), .16, .75, s.rng.choice(["#63e0d2", "#b48bff"]), "glow" if i % 3 == 0 else "ice")

    def cluster(x, y, k=1.0):
        c = s.rng.choice(["#4fd6c8", "#a582f0", "#5b8df0"])
        for i in range(5):
            M = s.at(x + s.rng.uniform(-.6, .6) * k, y + s.rng.uniform(-.6, .6) * k, -.3, s.rng.uniform(0, 360), rx=s.rng.uniform(-28, 28), ry=s.rng.uniform(-28, 28))
            s.crystal(M, s.rng.uniform(.18, .4) * k, s.rng.uniform(1.0, 2.8) * k, mix(c, "#ffffff", .1), "glow" if i < 2 else "ice")

    clear = lambda x, y: seg_dist(x, y, path)[0] > 2.6 and seg_dist(x, y, ch)[0] > 2.2
    s.scatter(15, lambda x, y: cluster(x, y, s.rng.uniform(.7, 1.5)), ok=clear, rmin=8)

    def pillar(x, y):
        h = s.rng.uniform(5, 13)
        M = s.at(x, y, -.6, s.rng.uniform(0, 360), rx=s.rng.uniform(-4, 4))
        r = h * s.rng.uniform(.11, .16)
        s.lathe(M, [(r * 1.5, 0), (r, h * .15), (r * .7, h * .45), (r * .45, h * .75), (.05, h)], 7, "#4a4358", var=.16)

    s.scatter(17, pillar, ok=lambda x, y: clear(x, y) and math.hypot(x, y) > 16 and not (abs(x) < 7 and y < 0))
    s.scatter(34, lambda x, y: s.rock(x, y, s.rng.uniform(.3, 1.4), "#5b5166"), ok=clear)
    s.scatter(46, lambda x, y: s.mushrooms(x, y, s.rng.choice(["#4fd6c8", "#a582f0", "#e8a85a"]), s.rng.uniform(1.0, 2.0), True), ok=clear)
    s.scatter(200, lambda x, y: s.pebble(x, y, "#6d6278"), ok=lambda x, y: seg_dist(x, y, ch)[0] > 1.6)
    s.scatter(40, lambda x, y: s.fern(x, y, s.rng.uniform(.6, 1.0), "#4f7f80"), ok=clear)
    for x, y in ((-3, -21), (3, -21), (-3, -12), (3.2, -12.5), (9, 2), (-9.8, -8.6)):
        s.brazier(x, y, 1.9, 1.0, "#3a3b46")
    for k in (-1, 1):
        x = k * 4.6
        s.box(T(x, -29, s.h(x, -29) - .4), (2.2, 2.2, 7.2), "#544a5c", taper=.8, var=.12)
        s.box(T(x, -29, s.h(x, -29) + 6.7), (2.3, 2.3, .5), "#b98236", "gold")
    s.box(T(0, -29, 8.4), (12.4, 1.9, 1.3), "#544a5c", taper=(.92, .9))
    s.runes(T(0, -30.0, 9.05), "suartalfahaim", .75, "#e0a83a", "gold")

    s.spawn(0, -17, 0)
    s.bifrost_gate(-8, -6, "#565061")
    s.cam = dict(eye=(-8, -27, 13.5), at=(1, 4, 4), lens=24, low="#5b4a78", high="#1c1a3a", sky=.55, sun=((-.4, -.3, .8), "#b9a8ff", 1.1), exp=.9)
    return s
