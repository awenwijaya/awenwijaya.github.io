"""Midgard: a winter harbour in a fjord, with the world serpent breaking the water round it."""
from common import *


def build():
    s = Stage("midgard", 37, 11)
    s.landing = [(-1.5, -36), (-1.5, -18)]
    WL = 0.0

    def height(x, y):
        z = 2.0 + 1.6 * fbm(x, y, .05) + smooth(8, 34, y) * 5.5 * (.6 + fbm(x + 40, y, .06))
        # the fjord bites in from the west and south-west
        d, t = seg_dist(x, y, [(-40, -20), (-20, -10), (-13, 2), (-17, 14)])
        w = lerp(15, 4.5, t)
        z = lerp(-2.6, z, smooth(w * .55, w * 1.15, d + 1.5 * fbm(x, y, .12)))
        r = math.hypot(x, y) / s.rim(math.atan2(y, x)) + .1 * fbm(x + 13, y, .11)
        return lerp(z, min(z, -2.4), smooth(.87, .985, r))       # the land runs out into the sea

    s.height = height
    s.flat(6, 5, 8.5, 2.7)
    s.flat(17, -6, 6.5, 2.5)
    s.flat(1, 17, 6.5, 4.2)
    s.flat(19, 15, 8, 5.0)
    s.flat(-6, -13, 5.2, 2.0)
    s.flat(12, -20, 5.5, 2.1)
    s.flat(-8.5, -18, 3.4, 2.0)         # the gate to the next realm

    path = [(0, -31), (-2, -20), (1, -9), (0, 1), (-2, 9), (1, 12)]
    path2 = [(0, 1), (8, -1), (14, -3)]
    path3 = [(3, 11), (11, 12), (15, 13)]

    dockway = [(1, -8), (-3, -6.5), (-7.5, -5.6)]

    def ground(p, n):
        g = mix("#6f7350", "#565f45", .5 + fbm(p.x, p.y, .09) * 1.6)
        g = mix(g, "#8b8258", smooth(.1, .5, fbm(p.x + 70, p.y, .13)))
        d = min(seg_dist(p.x, p.y, path)[0], seg_dist(p.x, p.y, path2)[0], seg_dist(p.x, p.y, path3)[0], seg_dist(p.x, p.y, dockway)[0])
        g = mix("#6e5b45", g, smooth(.7, 1.7, d))
        if math.hypot((p.x - 12) / 1.1, p.y + 20) < 5:
            g = mix("#6b4f36", "#86643f", float(int(p.x * 1.4) % 2))
        g = mix("#5f5c55", g, smooth(.35, 1.0, p.z))
        g = mix("#3a4a4a", g, smooth(-1.2, .1, p.z))
        return mix("#5d6163", g, smooth(.62, .85, n.z))

    s.terrain(ground, .86, "#6d6a62", "#3f4346", 22, water=WL, water_col="#3f8796", falls=False)

    def flora(x, y):
        z = s.h(x, y)
        d = min(seg_dist(x, y, q)[0] for q in (path, path2, path3, dockway))
        g = mix("#8d8a5c", "#6d7050", .5 + fbm(x, y, .09) * 1.6)
        g = mix(g, "#a3905c", smooth(.05, .45, fbm(x + 70, y, .13)))
        k = smooth(.75, 1.5, d) * smooth(.5, 1.2, z) * max(0, .16 + .9 * fbm(x + 9, y + 30, .16))
        if math.hypot((x - 12) / 1.1, y + 20) < 5.2 or math.hypot(x - 2, y + 2.4) < 2.4:
            k = 0
        for fx, fy, r in ((6, 6, 4), (17, -6, 3), (1, 17.5, 3)):
            k *= smooth(r, r + 2, math.hypot(x - fx, y - fy))
        return g, k

    s.flora = flora

    # farmstead
    s.longhouse(6, 6, 24, 13, 5.4, roof="#5b5140", wall="#5d4632")
    s.longhouse(17, -6, -38, 9, 4.4, 1.9, "#4f463a", "#66503a", "#2f4a5c", RH=3)
    s.longhouse(1, 17.5, 78, 9.5, 4.4, 1.9, "#554c3c", "#5b4634", "#8a6a2e", RH=3)
    for x, y, r in ((12.5, .5, 30), (13.6, 1.2, 0), (12.9, 1.9, 50)):
        s.barrel(s.at(x, y, 0, r), .42, 1.05)
    s.crate(s.at(1.6, -.2, 0, 12))
    s.crate(s.at(2.5, -.6, 0, -20), .75)
    s.fence([(7.6, -14.2), (18, -14.5), (18.6, -25), (7, -26), (5.6, -18)])
    s.fence([(10, 19), (13, 24), (20, 25), (26, 21)])
    for i in range(8):                      # barley, in rows
        for j in range(15):
            s.grass(7.7 + i * 1.22, -24.4 + j * .62, 1.05, s.rng.choice(["#a88f55", "#94793f", "#b9a066"]), 4)
    # drying rack and shields
    A = s.at(-1.5, 3.6, 0, 15)
    for k in (-1.4, 1.4):
        s.tube([(k, 0, 0), (k, 0, 1.7)], .07, 5, "#5b4532", M=A)
    s.tube([(-1.7, 0, 1.6), (1.7, 0, 1.6)], .05, 5, "#5b4532", M=A)
    for i, c in enumerate(("#a5301f", "#2f5a73", "#d9b04a")):
        s.shield(A @ T(-1 + i, -.1, 1.05, rx=84), .45, c, "#e4e0d2")

    # dock and ship
    d0 = Vector((-7.2, -5.5, .75))
    d1 = Vector((-15.5, -8.5, .75))
    n = 13
    dirv = (d1 - d0).normalized()
    ang = math.degrees(math.atan2(dirv.y, dirv.x))
    for i in range(n):
        p = d0.lerp(d1, i / (n - 1))
        s.box(T(p.x, p.y, .72, rz=ang + s.rng.uniform(-3, 3)), (.62, 2.0, .1), "#87694a", var=.14)
        if i % 3 == 0:
            for k in (-1, 1):
                q = p + Vector((-dirv.y, dirv.x, 0)) * k
                s.tube([(q.x, q.y, -2.6), (q.x, q.y, 1.25)], .12, 5, "#5b4532")
    s.longship(T(-15.6, -4.2, -.35, rx=2, rz=ang + 184), 14, 3)
    s.longship(T(-13, -47, -.35, rx=-2, rz=24), 15, 3.2, sail=("#b9b4a4", "#5f6a70"))
    s.longship(T(-58, -14, -.35, rx=2, rz=66), 15, 3.2, sail=("#a9a596", "#7d2a1e"))
    s.box(T(d0.x + 1.1, d0.y + .4, .3, rz=ang), (2.4, 2.0, .42), "#87694a", var=.1)
    for q, kk in ((.3, 1), (.8, -1)):
        p = d0.lerp(d1, q) + Vector((-dirv.y, dirv.x, 0)) * kk
        s.lantern(p.x, p.y, 2.4, dz=1.2 - s.h(p.x, p.y), rz=ang + 90 * kk + 180)
    s.rope_coil(T(-13.6, -8.5, .84))
    s.crate(T(-14.6, -7.4, .82, rz=20), .7)
    s.basket(T(-11.2, -7.7, .82), fill="#a9b0b3")

    # the first, easy find: Awen's own runestone beside the path ("auin")
    s.runestone(-6, -13, 4.4, "auin", rz=6, s=.74)
    z = s.h(-6, -13)
    for i in range(7):
        a = i / 7 * TAU
        s.rock(-6 + 2.4 * math.cos(a), -13 + 2.4 * math.sin(a), .3, "#8b8f8c")
    s.relic("awen", (-6, -13, z + 2.2), (-4.6, -20.2, z + 2.8))

    # thing-stead: the assembly ring
    z = s.h(19, 15)
    for i in range(10):
        a = TAU * i / 10 + .2
        M = T(19 + 5.6 * math.cos(a), 15 + 5.6 * math.sin(a), z - .2, rz=math.degrees(a) + 90, rx=s.rng.uniform(-5, 5))
        s.box(M, (1.05, .5, s.rng.uniform(1.6, 2.7)), "#8e9290", taper=(.7, .8), var=.1)
    s.cyl(T(19, 15, z - .1), 1.5, 1.35, .55, 9, "#7f8381")
    # the letter-horn on its stand
    H = T(19, 15, z + .45, rz=200)
    for k in (-.45, .45):
        s.tube([(k, 0, 0), (k * .8, 0, .85)], .06, 5, "#5b4532", M=H)
    horn = catmull([(-1.0, 0, 1.55), (-.55, 0, 1.0), (.1, 0, .82), (.75, 0, 1.0), (1.15, 0, 1.5)], 5)
    s.tube(horn, [.05, .12, .17, .23, .34], 8, lambda p, n: "#e2d6b4", M=H)
    s.tube([horn[-2], horn[-1]], [.36, .38], 8, "#d0a03e", "gold", M=H)
    s.tube([horn[8], horn[10]], [.21, .22], 8, "#d0a03e", "gold", M=H)
    s.box(H @ T(.1, -.3, 0, rx=-24), (.8, .03, .5), "#ece5cf")
    s.cyl(H @ T(.1, -.42, .1, rx=66), .09, .08, .05, 8, "#a5301f")
    s.relic("sirada", (19, 15, z + 1.3), (14.2, 11.6, z + 2.6))

    for x, y in ((3.2, -8), (-2.6, 7.5), (13, 9.5)):
        s.brazier(x, y, 1.6, .9)

    # the harbour gate, and fires along the street
    s.gate(-.2, -17.4, 6)
    s.palisade([(2.6, -17.1), (5.2, -16.3), (6.6, -14.9)])
    s.palisade([(-3.0, -17.8), (-3.9, -18.0)])
    for x, y in ((-2.6, -24.4), (2.4, -11.4), (-2.9, -5.2), (10.7, 5.6), (17.6, -1.2), (6.2, 16.4), (-5.8, 13.2), (12.4, 14.6), (-9.0, -7.9)):
        q = s.at(x, y).translation
        s.tube([q - Vector((0, 0, .3)), q + Vector((0, 0, 2.1))], [.075, .055], 6, "#4a3728")
        s.fire_basket(q + Vector((0, 0, 2.05)), .8)
        s.blocks.append((x, y, .35))

    # the way in
    for q in (path, path2, path3, dockway):
        s.cobbles(q, 1.15, "#a99f88")
    s.signpost(.6, -22.4, [("fiurþr", 160, "#8a6a48"), ("þik", 58, "#7a5a3e"), ("bur", 84, "#8a6a48")])
    s.stone_wall([(-4.6, -17.6), (-4.3, -15.4)])
    s.stone_wall([(3.4, -24.5), (3.0, -21), (3.6, -17.5)])

    # village green: well, market, everyday clutter
    s.well(2, -2.4)
    s.stall(s.at(9.6, -5.6, 0, 62), "#a5301f", "#e9e2d0")
    s.stall(s.at(5.2, -7.4, 0, 14), "#2f5a73", "#e6d9b8", ("#a9b0b3", "#c98f4a", "#e9b23a"))
    s.cart(s.at(11.6, -9.6, 0, 158), "hay")
    s.hay(21.6, -12.2, .9)
    s.hay(23.6, -10.2, .75)
    s.woodpile(s.at(9.4, 2.0, 0, 24), 2.2, 5)
    s.stump(7.4, .2, .38)
    s.log(5.9, -.5, 1.0, .2, 40)
    s.slab(s.at(7.4, .2, .42, 20, rx=16), [(-.05, 0), (.05, 0), (.05, .8), (-.05, .8)], .05, "#7a5a3e")
    for x, y, r in ((13.4, -1.4, 0), (14.2, -1.0, 40)):
        s.barrel(s.at(x, y, 0, r), .38, .95)
    s.basket(s.at(8.2, -3.6), fill="#c33a2a")
    s.basket(s.at(11.4, -4.6), fill="#7fae3f")
    s.sack(s.at(4.0, -8.9))
    s.sack(s.at(4.5, -9.3), "#b7a274", .9)
    s.pot(s.at(3.4, -.8), k=1.2)
    s.table(s.at(-2.6, -.6, 0, 74), 2.6, feast=True)
    s.bench(s.at(-3.5, -.4, 0, 74))
    s.bench(s.at(-1.7, -.8, 0, 74))
    s.fish_rack(s.at(-6.4, -1.4, 0, 60))
    s.fish_rack(s.at(-7.2, 1.6, 0, 74), 7, 2.2)
    s.rowboat(T(-10.4, -11.0, -.12, rz=28))
    s.rowboat(s.at(-6.2, -8.4, .1, 100, rx=10), "#8a5a3a", 3.4, False)
    s.skep(12.2, -11.6)
    s.skep(13.6, -11.9)
    s.skep(15.0, -11.7)
    s.weapon_rack(s.at(12.6, 7.6, 0, -62))
    s.campfire(6.6, 13.2, pot=True)
    s.log(5.0, 12.4, 1.8, .22, 60)
    s.log(8.2, 12.6, 1.8, .22, 110)
    # sheepfold behind the red-doored hall
    s.fence([(20.4, -1.5), (27.6, -2.5), (29.4, 4.4), (23, 6.2), (20, 3.4)])
    # thing-stead banners, and stones set in the shape of a ship
    for a, c in ((35, "#a5301f"), (125, "#2f5a73"), (305, "#2f5a73")):
        s.banner(19 + 7.4 * math.cos(math.radians(a)), 15 + 7.4 * math.sin(math.radians(a)), 4.4, c=c, rune="t", rz=a)
    for i in range(14):
        a = TAU * i / 14
        x, y = -11 + 5.0 * math.cos(a), 25 + 2.1 * math.sin(a) * (1 - .25 * abs(math.cos(a)))
        s.box(s.at(x, y, -.2, math.degrees(a)), (.6, .34, 1.0 + 1.1 * abs(math.cos(a)) ** 4), "#8e9290", taper=(.7, .7), var=.1)
    s.stone_wall([(8.5, 20.4), (6.6, 23.4), (7.5, 27)])

    # who lives here
    s.folk("fisher", -14.2, -9.2, 75, "fish", "m_fisher", z=.82)
    s.folk("weaver", .4, -4.2, 150, "idle", "m_weaver")
    s.folk("farmer", 14.4, -17.2, 100, "rake", "m_farmer")
    s.folk("merchant", 9.9, -4.5, 152, "talk", "m_merchant")
    s.folk("harvester", 1.2, -16.4, path=[(1.0, -15.5), (-1.4, -21), (-.2, -12), (1.2, -7)], act="idle", say="m_child", s=.72, speed=1.7)
    for x, y in ((22.5, .5), (25.5, 2.5), (24, -1)):
        s.folk("sheep", x, y, s.rng.uniform(0, 360), "graze", path=[(x, y), (x + 1.8, y + 1), (x + .4, y + 2.2), (x - 1, y + .8)], speed=.55)
    s.folk("sheep", -4.5, 12, 40, "graze", path=[(-4.5, 12), (-7, 14), (-6, 17), (-3.8, 15)], speed=.55)
    s.flock("gull", -16, -8, 9, 9, 12)
    s.flock("gull", 4, 4, 17, 5, 22)

    dry = lambda x, y: s.h(x, y) > .9 and min(seg_dist(x, y, path)[0], seg_dist(x, y, path2)[0], seg_dist(x, y, path3)[0]) > 1.8
    north = lambda x, y: dry(x, y) and (y > 10 or x > 22)
    s.scatter(74, lambda x, y: s.pine(x, y, s.rng.uniform(5, 11), s.rng.choice(["#2f4a38", "#3a5440", "#29433a"]), snow="#e8f0f4"), ok=north)
    s.scatter(9, lambda x, y: s.dead_tree(x, y, s.rng.uniform(5, 8), "#4a3f38"), ok=lambda x, y: dry(x, y) and y < 8, rmax=30)
    s.scatter(9, lambda x, y: s.pine(x, y, s.rng.uniform(3, 6), "#33503c", snow="#e8f0f4"), ok=lambda x, y: dry(x, y) and y < 8 and abs(x) > 8, rmax=31)
    open_ = lambda x, y: dry(x, y) and not (5 < x < 20 and -27 < y < -13)
    s.scatter(30, lambda x, y: s.bush(x, y, s.rng.uniform(.4, .8), s.rng.choice(["#5a5a3e", "#6b6144", "#4c5540"]), s.rng.choice([None, None, "#8f2a1c"])), ok=open_, rmax=34)
    s.scatter(20, lambda x, y: s.flower(x, y, ("#7a5a72", "#8a6a7a")), ok=open_, rmax=33)
    s.scatter(46, lambda x, y: s.fern(x, y, s.rng.uniform(.7, 1.2)), ok=north, rmax=34)
    s.scatter(16, lambda x, y: s.mushrooms(x, y), ok=north, rmax=34)
    s.scatter(9, lambda x, y: s.stump(x, y, s.rng.uniform(.25, .42)), ok=north, rmax=32)
    s.scatter(6, lambda x, y: s.log(x, y, s.rng.uniform(1.6, 2.8), .24, s.rng.uniform(0, 180)), ok=north, rmax=32)
    s.scatter(26, lambda x, y: s.rock(x, y, s.rng.uniform(.3, 1.1), "#5f6467"), ok=lambda x, y: s.h(x, y) > -.3)
    s.scatter(70, lambda x, y: s.rock(x, y, s.rng.uniform(.6, 2.1), s.rng.choice(["#4e5356", "#5b5f60", "#474b50"]), squash=.8), rmin=30, rmax=38, ok=lambda x, y: -2.2 < s.h(x, y) < .7 and seg_dist(x, y, s.landing)[0] > 4.5)
    s.scatter(150, lambda x, y: s.pebble(x, y), ok=lambda x, y: -.1 < s.h(x, y) < 1.0)
    s.scatter(90, lambda x, y: s.pebble(x, y, "#9a9684"), ok=dry)
    s.scatter(34, lambda x, y: s.reeds(x, y), ok=lambda x, y: -.35 < s.h(x, y) < .25 and x < 4)

    # Jormungandr, coiled in the mist round the island's edge
    P = []
    N = 150
    for i in range(N + 1):
        a = math.radians(250) + math.radians(338) * i / N
        zz = -5.5 + 14.5 * math.sin(i / N * math.pi * 9.0 + .4)
        r = 56 + 2.5 * math.sin(i * .21)
        P.append(Vector((r * math.cos(a), r * math.sin(a), zz)))
    end = P[-1]
    P += [end + Vector((-1, 5, 5)), end + Vector((0, 9, 12)), end + Vector((3.5, 12, 17)), end + Vector((8, 13.5, 17))]
    rad = [lerp(.3, 3.1, min(1, i / 34)) for i in range(len(P) - 4)] + [2.9, 2.6, 2.3, 2.0]
    s.tube(P, rad, 9, lambda p, n: mix("#c9c49a", mix("#285a55", "#3f7d64", .5 + noise.noise(p * .5)), smooth(-.5, -.1, n.z)),
           "matte^", .12, flat=.92)
    for i in range(6, len(P) - 4, 3):
        d = (P[i + 1] - P[i]).normalized()
        q = P[i] + Vector((0, 0, rad[i] * .86))
        s.add([tuple(q - d * .8), tuple(q + d * .8), tuple(q - d * .5 + Vector((0, 0, rad[i] * .55)))], [(0, 1, 2), (2, 1, 0)], "#b8502f")
    hd = P[-1]
    M = T(*hd, rz=28, ry=8)
    s.ball(M @ T(1.6, 0, .4, s=(3.1, 1.75, 1.3)), "#32695d", 2, .1)
    s.ball(M @ T(2.2, 0, -.9, ry=12, s=(2.6, 1.4, .6)), "#c9c49a", 2, .1)
    for k in (-1, 1):
        s.ball(M @ T(2.6, k * 1.15, 1.0, s=.3), "#ffcf5a", 1, 0, "glow")
        s.tube([(.2, k * 1.0, 1.2), (-1.6, k * 1.7, 2.3), (-3.4, k * 1.6, 2.5)], [.42, .26, .04], 6, "#d8cfa8", M=M)
        for j in range(4):
            s.cyl(M @ T(4.2 - j * .55, k * (.55 + j * .16), -.35, rx=180), .13, 0, .7, 4, "#f0ead6")

    s.spawn(-1.5, -26, 0)
    s.bifrost_gate(-8.5, -18)
    s.cam = dict(eye=(-9, -47, 17), at=(1, 2, 2), lens=27, low="#e9dcc0", high="#7fb0c4", sky=.9, sun=((-.55, -.5, .62), "#ffe2b0", 3.6))
    return s
