"""Niflheim: ice, mist and Hvergelmir, the spring every river starts from."""
from common import *
from props import wobble


def build():
    s = Stage("niflheim", 36, 71)
    s.landing = [(0, -38), (0, -20)]

    def height(x, y):
        z = 1.3 + 1.5 * fbm(x, y, .05) + 4.2 * smooth(17, 36, math.hypot(x, y - 3)) * (.4 + abs(fbm(x + 9, y, .08)) * 2) * smooth(-34, -12, y)
        d = math.hypot(x - 3, y - 2)
        return lerp(-3.4, z, smooth(3.8, 6.2, d))

    s.height = height
    s.flat(-14, 7, 5.2, 1.9)
    s.flat(16, -6, 5, 1.6)
    s.flats.append((3, 2, .1, -3.4))

    path = [(0, -33), (-2, -20), (-5, -9), (-10, 0), (-13, 4)]
    riv = []
    for i in range(11):                                            # the eleven rivers, the Elivagar
        a = TAU * i / 11 + .35
        w = s.rng.uniform(-.35, .35)
        riv.append([(3 + 4.6 * math.cos(a), 2 + 4.6 * math.sin(a)), (3 + 13 * math.cos(a + w * .6), 2 + 13 * math.sin(a + w * .6)),
                    (3 + 23 * math.cos(a + w), 2 + 23 * math.sin(a + w)), (3 + 40 * math.cos(a + w * .7), 2 + 40 * math.sin(a + w * .7))])

    def ground(p, n):
        d = min(seg_dist(p.x, p.y, r)[0] for r in riv)
        g = mix("#dfe9ee", "#b9cdd8", .5 + fbm(p.x, p.y, .09) * 1.9)
        g = mix("#7fb6cc", g, smooth(.5, 1.5, d))
        g = mix("#a9b9c4", g, smooth(.8, 1.7, seg_dist(p.x, p.y, path)[0]))
        return mix("#6f8ea3", g, smooth(.55, .86, n.z))

    s.terrain(ground, .92, "#6b8aa0", "#2c3e55", 24)

    for r in riv:                                                  # each one a ribbon of ice
        P = catmull([Vector((*q, 0)) for q in r], 9)
        vs = []
        for i, p in enumerate(P):
            if math.hypot(p.x, p.y) > 33:
                P = P[:i]
                break
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            w = .75 + .2 * math.sin(i * .9)
            for k in (-1, 1):
                q = p + Vector((-d.y, d.x, 0)) * k * w
                vs.append((q.x, q.y, max(s.h(q.x, q.y), s.h(p.x, p.y)) + .05))
        s.add(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[::-1] for i in range(len(P) - 1)], "#8fcbe2", None, "ice", .1)

    # Hvergelmir
    s.cyl(T(3, 2, -2.2), 5.2, 5.2, .1, 20, "#3fb4d8", "water")
    s.cyl(T(3, 2, -3.0), 3.4, 3.4, .1, 16, "#4fd0f0", "glow")
    for i in range(17):
        a = TAU * i / 17
        x, y = 3 + 6 * math.cos(a), 2 + 6 * math.sin(a)
        s.crystal(T(x, y, s.h(x, y) - .7, rx=s.rng.uniform(-10, 10), rz=math.degrees(a)) @ T(ry=s.rng.uniform(8, 30)), s.rng.uniform(.3, .65), s.rng.uniform(1.4, 3.4), s.rng.choice(["#c8e6f2", "#9fd0e6", "#e6f4f8"]), "ice")

    # a wave that froze as it broke: one curling sheet, tallest in the middle
    prof = [(0, 3.4), (1.2, 2.3), (3.0, 1.5), (4.9, .9), (6.4, -.2), (7.1, -1.7), (6.8, -3.1), (5.9, -3.9), (5.1, -3.7)]
    secs, m = [], 15
    for k in range(m):
        t = k / (m - 1)
        cx, cy = lerp(-30, -9, t), 17 + 7.5 * math.sin(t * math.pi * .8)
        amp = .35 + .95 * math.sin(math.pi * min(1, t * 1.05)) ** .8 + s.rng.uniform(-.05, .05)
        base = s.h(cx, cy) - .6
        out = Vector((.25, -1, 0)).normalized()
        front = [Vector((cx, cy, base)) - out * (y * amp) + Vector((0, 0, z * amp)) for z, y in prof]
        back = [q - out * (.9 * amp) * (1 - i / 9) + Vector((0, 0, .34 * amp * (i > 3))) for i, q in enumerate(front)]
        secs.append(front + back[::-1])
    n = len(secs[0])
    vs = [q for sec in secs for q in sec]
    fs = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(m - 1) for i in range(n)]
    s.add(vs, fs, lambda p, q: mix("#6fb2d2", "#dff3fa", smooth(1, 9, p.z)), None, "ice", .1)
    for sec in secs[2:-2]:
        for _ in range(3):
            q = sec[8].lerp(sec[7], s.rng.random())
            s.cyl(T(q.x + s.rng.uniform(-.6, .6), q.y, q.z + .1, rx=180), .13, 0, s.rng.uniform(.6, 1.8), 5, "#dff3fa", "ice")

    # Nidhogg, gnawing at the root -------------------------------------------------
    bone = "#d9d6c6"
    s.root([(38, 18, 27), (30, 15, 20), (24, 12, 11), (20.5, 8, 4), (18, 3.5, 1.0), (15.5, 0, -.8)], 3.3, .8, "#54483f", 10)
    s.root([(26, 13, 13.5), (28, 6, 7), (27, 0, 2.2), (25, -4, -.5)], 1.5, .4, "#54483f")
    s.root([(23, 11, 9), (17, 14, 5), (12, 17, 1.2)], 1.2, .3, "#54483f")
    sp = catmull([(33, -16, 1), (28, -18, 3.2), (22, -17.5, 3.4), (16.5, -14, 4.8), (14, -8.6, 7.4), (15.2, -3.6, 8.2), (17.4, -1.0, 6.4)], 7)
    s.tube(sp, [.08, .3, .5, .55, .5, .45], 6, bone)
    for i, p in enumerate(sp[2:-1]):
        s.cyl(T(p.x, p.y, p.z + .3, rx=s.rng.uniform(-10, 10)), .17, 0, .95, 4, bone)
    for i in range(9, 31, 2):                                       # ribs
        p = sp[i]
        d = (sp[i + 1] - sp[i - 1]).normalized()
        nn = Vector((-d.y, d.x, 0)).normalized()
        w = 2.4 * math.sin((i - 7) / 26 * math.pi) + .6
        for k in (-1, 1):
            a = [p, p + nn * k * w + Vector((0, 0, -.1)), p + nn * k * w * 1.12 + Vector((0, 0, -w * .9)), p + nn * k * w * .55 + Vector((0, 0, -w * 1.6))]
            s.tube(catmull(a, 3), [.17, .13, .04], 5, bone)
    hp = sp[-1]
    hd = Vector((.55, 1, -.75)).normalized()
    M = Matrix.Translation(hp) @ hd.to_track_quat("X", "Z").to_matrix().to_4x4()
    s.ball(M @ T(.6, 0, .1, s=(1.35, .95, .75)), bone, 2, .06)
    s.box(M @ T(1.5, 0, -.12, ry=90), (.5, 1.1, 2.5), bone, taper=.45)
    s.box(M @ T(.9, 0, -.85, ry=104), (.24, .95, 2.7), bone, taper=.4)
    for k in (-1, 1):
        s.ball(M @ T(1.15, k * .62, .3, s=(.3, .2, .24)), "#6ff0ff", 1, 0, "glow")
        s.tube([(-.2, k * .55, .5), (-1.5, k * 1.15, 1.2), (-2.7, k * 1.05, 2.3)], [.26, .17, .02], 5, bone, M=M)
        for j in range(5):
            s.cyl(M @ T(1.9 + j * .42, k * (.42 - j * .04), -.2, rx=180), .09, 0, .45, 4, "#f1efe4")
    for k, o in ((-1, 14), (1, 18)):                                # wing bones
        p = sp[o]
        tip = p + Vector((-6 if k < 0 else 5, -6, 8))
        s.tube([p, p + Vector((k * 2.5, -3, 4)), tip], [.28, .2, .1], 5, bone)
        for q in range(3):
            s.tube([tip, tip + Vector((k * (1 + q * 2.2), -5 + q * 1.8, -4 - q * .8))], [.1, .02], 4, bone)

    # the first logbook, kept in ice ---------------------------------------------------
    z = s.h(-14, 9)
    s.cyl(T(-14, 7, z - .2), 2.5, 2.1, .8, 8, "#9fb6c4")
    L = T(-14, 7, z + .6, rz=-28)
    s.box(L @ T(0, .1, .62, rx=62), (1.7, .28, 1.25), "#7a3b2a")
    s.box(L @ T(0, -.06, .72, rx=62), (1.58, .2, 1.13), "#f0ead8")
    s.box(L @ T(0, -.02, .7, rx=62), (.06, .32, 1.25), "#5a2a1e")
    for k in (-1, 1):
        for q in range(4):
            s.box(L @ T(k * .4, -.22 + q * .2, .93 + q * .105, rx=62), (.55, .03, .05), "#5b6a78")
    s.box(L, (1.2, .9, .62), "#8aa3b4")
    s.crystal(L @ T(0, 0, -.1), 2.0, 4.6, "#cdeaf6", "glass", 7, .3)
    for i in range(9):
        a = TAU * i / 9 + .2
        s.crystal(T(-14 + 2.6 * math.cos(a), 7 + 2.6 * math.sin(a), z - .2, rz=math.degrees(a)) @ T(ry=s.rng.uniform(14, 34)), s.rng.uniform(.2, .4), s.rng.uniform(1.0, 2.2), "#bfe2f0", "ice")
    for a in (-2.35, .1):
        x, y = -14 + 4.3 * math.cos(a), 7 + 4.3 * math.sin(a)
        s.brazier(x, y, 1.6, .9, "#43505e", fc="#8fe6ff")
    s.relic("dimata", (-14, 7, z + 2.0), (-10.2, -1.2, z + 3.2))

    # Audhumla licks a man out of the salt ice, as she did at the start of everything
    s.folk("cow", 9.6, -15.4, -62, "graze", "n_cow", s=1.9)
    IB = s.at(12.3, -14.2, -.3, 20)
    s.crystal(IB, 1.7, 3.7, "#cdeaf6", "glass", 7, .5)
    man = lambda M: (s.ball(M @ T(0, 0, 2.62, s=(.24, .24, .3)), "#c9a184", 2), s.lathe(M @ T(0, 0, .5), [(.2, 0), (.26, .7), (.36, 1.55), (.12, 1.85)], 9, "#a98468"),
                     [s.tube([(k * .34, 0, 2.0), (k * .5, -.1, 1.5), (k * .42, -.22, 1.1)], [.1, .09, .07], 6, "#c9a184", M=M) for k in (-1, 1)])
    man(IB)
    for i in range(6):
        a = TAU * i / 6
        s.crystal(IB @ T(1.7 * math.cos(a), 1.7 * math.sin(a), -.1, ry=20, rz=math.degrees(a)), .3, s.rng.uniform(.7, 1.5), "#bfe2f0", "ice")
    s.blocks.append((12.3, -14.2, 2.0))
    # a camp on the way in: the only warm light in Niflheim
    s.tent(s.at(-7.4, -23.0, 0, 28), "#c9b98f", "#a5301f")
    s.campfire(-4.9, -20.6, k=1.1, pot=True)
    s.log(-6.4, -19.2, 1.9, .24, 30, "#6d5a4c")
    s.folk("wayfarer", -5.8, -21.7, -40, "warm", "n_camp")
    s.woodpile(s.at(-9.8, -20.4, 0, 118), 1.8, 4, "#7d6552")
    sl = s.at(-3.2, -24.0, 0, 70)               # a sled
    for k in (-1, 1):
        s.tube(catmull([(-1.2, k * .42, .1), (.8, k * .42, .06), (1.3, k * .42, .3), (1.25, k * .42, .62)], 3), .045, 5, "#6d5a4c", M=sl)
        for x in (-.9, 0, .8):
            s.box(sl @ T(x, k * .42, .08), (.07, .07, .34), "#6d5a4c", "matte+")
    for i in range(5):
        s.box(sl @ T(0, (i - 2) * .22, .4), (2.2, .2, .05), wobble(s.rng, "#8a705a", .2))
    s.sack(sl @ T(-.4, 0, .45), "#b9a987", 1.0)
    s.crate(sl @ T(.4, 0, .45, rz=10), .6, "#7d6552")
    s.block_on(sl, 1.2, .5)
    # Skadi hunts here, with a wolf that has decided to like her
    s.folk("skadi", 3.4, -14.6, 160, "idle", "n_skadi")
    s.folk("wolf", 4.8, -15.4, 150, "idle")
    s.folk("wolf", -20, -6, 0, "idle", path=[(-20, -6), (-23, 2), (-20, 9), (-17, 0)], speed=1.7)
    s.folk("wolf", -21.5, -7, 0, "idle", path=[(-21.5, -7), (-24.5, 1), (-21.8, 8), (-18.4, -1)], speed=1.65)
    s.folk("deer", 24, -14, 20, "graze", path=[(24, -14), (26, -10), (22, -8), (21, -12)], speed=.9)
    # a snowman in a helmet
    M = s.at(1.9, -21.4, -.1, 150)
    for z_, r in ((.48, .62), (1.25, .45), (1.85, .32)):
        s.ball(M @ T(0, 0, z_, s=(r, r, r * .92)), "#f4f8fa", 2, .04)
    s.lathe(M @ T(0, 0, 1.98), [(.34, 0), (.33, .1), (.2, .28), (.02, .36)], 12, "#8f979f", "gold")
    s.cyl(M @ T(0, .3, 1.86, rx=-90), .06, 0, .34, 6, "#e0742c", "matte+")
    for k in (-1, 1):
        s.ball(M @ T(k * .11, .29, 1.96, s=.035), "#1d2027", 1, 0, "matte+")
        s.cyl(M @ T(k * .3, 0, 2.1, ry=k * 62), .07, 0, .4, 6, "#e8dfc8", "matte+")
        s.tube([(k * .4, 0, 1.35), (k * .85, .1, 1.6), (k * 1.02, .12, 1.85)], [.04, .03, .015], 5, "#5a4a3e", "matte+", M=M)
    s.blocks.append((1.9, -21.4, .75))
    for i in range(9):                          # poles that mark the path when it snows
        t = (i + .5) / 9
        P = catmull([Vector((*q, 0)) for q in path], 8)
        p = P[int(t * (len(P) - 1))]
        d = (P[min(len(P) - 1, int(t * (len(P) - 1)) + 1)] - P[max(0, int(t * (len(P) - 1)) - 1)]).normalized()
        k = 1 if i % 2 else -1
        x, y = p.x - d.y * 1.9 * k, p.y + d.x * 1.9 * k
        if i % 3 == 1:
            s.lantern(x, y, 2.2, "#5a6470", "#ffd48a")
        else:
            s.tube([(x, y, s.h(x, y) - .3), (x, y, s.h(x, y) + 1.9)], .05, 5, "#5a4a3e")
            s.add([(x, y, s.h(x, y) + 1.85), (x + .5, y, s.h(x, y) + 1.7), (x, y, s.h(x, y) + 1.5)], [(0, 1, 2), (2, 1, 0)], "#a5301f", None, "leaf")
            s.blocks.append((x, y, .35))
    s.signpost(-1.0, -26.2, [("huarkalmiR", 78, "#7d6552"), ("bok", 118, "#8a705a")])
    s.flock("crow", 14, 4, 13, 9, 12)

    clear = lambda x, y: seg_dist(x, y, path)[0] > 2.4 and math.hypot(x - 3, y - 2) > 8 and seg_dist(x, y, [(16, -20), (16, 0), (30, 14)])[0] > 4

    def spire(x, y):
        k = s.rng.uniform(.8, 1.9)
        for i in range(4):
            h = s.rng.uniform(2.2, 6.4) * k * (1 if i == 0 else .55)
            s.crystal(s.at(x + s.rng.uniform(-1, 1) * k * (i > 0), y + s.rng.uniform(-1, 1) * k * (i > 0), -.7, s.rng.uniform(0, 360), rx=s.rng.uniform(-16, 16), ry=s.rng.uniform(-16, 16)),
                      h * .13, h, s.rng.choice(["#a6d6ea", "#d2ecf5", "#86bcd9"]), "ice")

    s.scatter(21, spire, ok=lambda x, y: clear(x, y) and math.hypot(x, y) > 13)
    s.scatter(26, lambda x, y: s.pine(x, y, s.rng.uniform(3.4, 7), "#4b6b74", "#4a4550", snow="#f2f7f9"), ok=lambda x, y: clear(x, y) and math.hypot(x, y) > 11)
    s.scatter(9, lambda x, y: s.dead_tree(x, y, s.rng.uniform(4, 7), "#5a6470"), ok=clear)
    s.scatter(26, lambda x, y: s.rock(x, y, s.rng.uniform(.4, 1.6), "#8ba3b3"), ok=clear)

    def drift(x, y):
        k = s.rng.uniform(.8, 2.0)
        s.ball(s.at(x, y, -.12, 35 + s.rng.uniform(-20, 20), (k * 1.7, k * .8, k * .3)), "#f1f7fa", 2, .06)

    s.scatter(60, drift, ok=clear)
    s.scatter(70, lambda x, y: s.crystal(s.at(x, y, -.08, s.rng.uniform(0, 360), rx=s.rng.uniform(-28, 28), ry=s.rng.uniform(-28, 28)), s.rng.uniform(.05, .13), s.rng.uniform(.25, .7), s.rng.choice(["#cfe9f4", "#a9d5e8"]), "ice+"), ok=clear)
    s.scatter(60, lambda x, y: s.grass(x, y, s.rng.uniform(.4, .8), "#d9e4e6"), ok=clear)
    s.scatter(16, lambda x, y: s.bush(x, y, s.rng.uniform(.4, .7), "#a9c2cb", "#b0392a"), ok=clear)
    s.scatter(90, lambda x, y: s.pebble(x, y, "#a3b7c4"), ok=clear)
    s.longship(s.at(-15, -17, .1, 38, rx=20, ry=-7), 11, 2.6, "#64707a", ("#c9d4da", "#8aa3b4"), False)

    s.spawn(0, -28, 0)
    s.bifrost_gate(7, -13.5)
    s.cam = dict(eye=(-9, -44, 14), at=(2, 2, 4), lens=27, low="#d3e4ea", high="#5f86a8", sky=.85, sun=((.7, .2, .5), "#dff0ff", 2.8))
    return s
