"""Helheim: over Gjallarbru, through Helgrind. What stopped being done by hand is buried here."""
from common import *
from props import wobble


def build():
    s = Stage("helheim", 37, 97)
    s.landing = [(0, -37), (0, -19)]
    WL = -.35
    R = [(-44, -6), (-24, -9), (-8, -12), (8, -10), (24, -13), (44, -9)]

    def height(x, y):
        z = 1.7 + 1.6 * fbm(x, y, .06) + 4.6 * smooth(16, 36, y) * (.5 + abs(fbm(x, y + 60, .07)) * 1.8)
        return lerp(-3.0, z, smooth(2.6, 5.4, seg_dist(x, y, R)[0] + 1.3 * fbm(x, y, .13)))

    s.height = height
    s.flat(0, 1.5, 4, 2.1)
    s.flat(14, 11, 6, 2.7)
    s.flat(-3, 23, 8.5, 4.6)

    path = [(0, -34), (0, -17), (0, -5), (0, 3), (-1, 12), (-3, 18)]
    path2 = [(0, 5), (7, 8), (12, 10)]

    def ground(p, n):
        g = mix("#566158", "#6a6f62", .5 + fbm(p.x, p.y, .09) * 1.8)
        g = mix(g, "#4c4a5a", smooth(.05, .45, fbm(p.x + 20, p.y, .11)))
        g = mix("#8d887b", g, smooth(.8, 1.8, min(seg_dist(p.x, p.y, path)[0], seg_dist(p.x, p.y, path2)[0])))
        g = mix("#3b4048", g, smooth(-1.0, .5, p.z))
        return mix("#474b55", g, smooth(.55, .85, n.z))

    s.terrain(ground, .92, "#474a55", "#20222c", 24, water=WL, water_col="#4a7f78")

    def flora(x, y):
        g = mix("#6f8268", "#8a8a6a", .5 + fbm(x, y, .09) * 1.8)
        g = mix(g, "#6d6a86", smooth(.05, .45, fbm(x + 20, y, .11)))
        d = min(seg_dist(x, y, path)[0], seg_dist(x, y, path2)[0])
        return g, smooth(1.0, 2.0, d) * smooth(.2, .9, s.h(x, y)) * (.55 + .6 * fbm(x + 3, y, .14)) * smooth(5.5, 7.5, math.hypot((x + 3) * .9, (y - 24) * .55)) * smooth(4.6, 5.6, math.hypot(x - 15.4, y - 14.4))

    s.flora = flora

    # Gjallarbru: thatched with shining gold ------------------------------------------
    by0, by1 = -17.4, -5.0
    n = 15
    prev = None
    for i in range(n):
        t = i / (n - 1)
        y = lerp(by0, by1, t)
        zz = 1.55 + 1.5 * math.sin(math.pi * t)
        s.box(T(0, y, zz, rz=s.rng.uniform(-1.5, 1.5)), (4.4, .86, .2), "#5a4a40", var=.14)
        if i % 2 == 0:
            for k in (-1, 1):
                s.box(T(k * 2.15, y, zz + .1), (.24, .24, 2.8), "#3f342f")
            if i in (4, 6, 8, 10):
                for k in (-1, 1):
                    s.box(T(k * 2.0, y, -3), (.42, .42, 3 + zz), "#3f342f")
        if prev:
            py, pz = prev
            for k in (-1, 1):
                a = [Vector((k * 3.0, py, pz + 2.75)), Vector((k * 3.0, y, zz + 2.75)), Vector((0, y, zz + 4.75)), Vector((0, py, pz + 4.75))]
                s.add([tuple(v) for v in a], [(0, 1, 2, 3) if k > 0 else (3, 2, 1, 0)], s.rng.choice(["#d9a53a", "#c99430", "#e8bb54"]), None, "gold", .1)
                s.add([tuple(v - Vector((0, 0, .14))) for v in a], [(3, 2, 1, 0) if k > 0 else (0, 1, 2, 3)], "#6b4f2a")
                s.tube([(k * 2.15, py, pz + 1.05), (k * 2.15, y, zz + 1.05)], .07, 4, "#3f342f")
        prev = (y, zz)
    for yy, zz in ((by0, 1.55), (by1, 1.55)):
        for k in (-1, 1):
            a, b = Vector((k * 3.1, yy, zz + 2.6)), Vector((0, yy, zz + 4.85))
            t = b + (b - a).normalized() * 1.4
            s.tube([a, b, t, t + Vector((-k * .4, 0, .5))], [.13, .14, .1, .03], 4, "#3f342f")
        s.ball(T(0, yy, zz + 3.6, s=(.2, .2, .28)), "#7dffce", 1, 0, "glow")
        s.meta["flames"].append([0, yy, zz + 3.6, .5])

    # Helgrind ---------------------------------------------------------------------------
    z = s.h(0, 1.5)
    ir = "#3a3d49"
    for k in (-1, 1):
        s.box(T(k * 3.7, 1.5, z - .4), (1.9, 1.9, 8.2), "#5b5f6b", taper=.76, var=.1)
        s.box(T(k * 3.7, 1.5, z + 7.7), (1.9, 1.9, .5), "#474b55")
        s.cyl(T(k * 3.7, 1.5, z + 8.2), .75, 0, 2.4, 4, "#474b55")
        s.ball(T(k * 3.7, .55, z + 4.6, s=(.5, .36, .62)), "#d9d4c4", 2, .04)
        for q in (-1, 1):
            s.ball(T(k * 3.7 + q * .19, .24, z + 4.68, s=(.12, .08, .13)), "#7dffce", 1, 0, "glow")
        G = T(k * 2.75, 1.5, z, rz=k * -58)
        for i in range(6):
            x = -k * (i * .48 + .1)
            hh = 5.2 + 1.2 * math.sin(i / 5 * math.pi * .5)
            s.box(G @ T(x, 0, .1), (.11, .11, hh), ir, "gold")
            s.cyl(G @ T(x, 0, hh + .05), .15, 0, .6, 4, ir, "gold")
        for h in (.7, 2.9, 4.7):
            s.box(G @ T(-k * 1.3, 0, h), (2.75, .1, .14), ir, "gold")
        for i in range(13):
            x = k * (5.2 + i * 1.15)
            y = 1.5 - i * i * .04
            hz = s.h(x, y)
            s.box(T(x, y, hz - .4), (.17, .17, 3.4 + .4 * (i % 2)), ir, "gold")
            s.cyl(T(x, y, hz + 2.95 + .4 * (i % 2)), .2, 0, .6, 4, ir, "gold")
            if i:
                x0, y0 = k * (5.2 + (i - 1) * 1.15), 1.5 - (i - 1) ** 2 * .04
                for h in (.6, 2.3):
                    s.tube([(x0, y0, s.h(x0, y0) + h), (x, y, hz + h)], .06, 4, ir, "gold")
    s.tube(catmull([(-3.7, 1.5, z + 7.4), (-2, 1.5, z + 9.1), (0, 1.5, z + 9.7), (2, 1.5, z + 9.1), (3.7, 1.5, z + 7.4)], 4), .24, 6, ir, "gold")
    s.runes(T(0, 1.2, z + 8.2), "hilkrint", .8, "#b9f5dc", "glow")

    # the barrow where paperwork rests -------------------------------------------------
    z = s.h(14, 11)
    s.ball(T(15.4, 14.4, z - .6, s=(5.4, 4.6, 3.9)), lambda p, n: mix("#4c5a4c", "#6a7a60", n.z), 3, .1)
    D = T(14.1, 10.2, z, rz=-14)
    for k in (-1, 1):
        s.box(D @ T(k * 1.45, 0, -.2), (.85, 1.0, 3.1), "#7c808a", taper=.86, var=.12)
    s.box(D @ T(0, 0, 2.8), (4.4, 1.2, .75), "#8a8e98", var=.1)
    s.box(D @ T(0, .45, 0), (2.1, .2, 2.8), "#14161c")
    s.runes(D @ T(0, -.62, 3.16), "brif", .55, "#a5301f")
    s.box(D @ T(0, -1.9, 0), (2.4, 1.3, .8), "#7c808a", taper=.94)
    for i in range(9):
        s.box(D @ T(-.45 + s.rng.uniform(-.06, .06), -1.9 + s.rng.uniform(-.05, .05), .8 + i * .1, rz=s.rng.uniform(-9, 9)), (.95, .72, .09), mix("#efe9d6", "#cfc6ac", s.rng.random()))
    s.cyl(D @ T(-.45, -1.95, 1.72), .15, .13, .06, 8, "#a5301f")
    for i, (dx, dz) in enumerate(((.5, 0), (.75, .02), (1.0, 0))):
        s.cyl(D @ T(dx, -1.75, .8), .08, .08, .5 - i * .12, 6, "#e6dfc8")
        s.flame(D @ Vector((dx, -1.75, 1.42 - i * .12)), .42, "#7dffce")
    for i in range(16):                                                      # sheets blowing about
        x, y = 14 + s.rng.uniform(-5, 5), 8 + s.rng.uniform(-5, 2)
        s.box(s.at(x, y, .04, s.rng.uniform(0, 360), rx=s.rng.uniform(-14, 14)), (.5, .7, .015), "#e6dfc8")
    s.relic("mtwin", (14, 9, z + 1.6), (9.2, 2.6, z + 3.2))

    # graves: each marks a paper habit
    names = [(9.0, 13.2, "leave"), (7.6, 9.8, "reimburse"), (18.6, 5.6, "attendance"), (20.8, 9.2, "approval")]
    for i, (x, y, key) in enumerate(names):
        M = s.at(x, y, -.25, s.rng.uniform(-25, 10), rx=s.rng.uniform(-7, 7))
        s.slab(M, [(-.6, 0), (.6, 0), (.62, 1.3), (.35, 1.75), (-.35, 1.75), (-.62, 1.3)], .3, "#8a8e98", var=.1)
        s.box(M @ T(0, -.17, .95), (.62, .04, .07), "#a5301f")
        s.box(M @ T(0, -.17, .75), (.42, .04, .07), "#a5301f")
        s.meta["labels"].append({"key": key, "pos": [x, y, s.h(x, y) + 1.9]})

    def grave(x, y):
        M = s.at(x, y, -.25, s.rng.uniform(-30, 30), rx=s.rng.uniform(-12, 12), ry=s.rng.uniform(-8, 8))
        k = s.rng.uniform(.7, 1.2)
        if s.rng.random() < .6:
            s.slab(M, [(-.5 * k, 0), (.5 * k, 0), (.5 * k, 1.1 * k), (0, 1.6 * k), (-.5 * k, 1.1 * k)], .26, "#737782", var=.12)
        else:
            s.box(M, (.8 * k, .5 * k, 2.4 * k), "#737782", taper=.6, var=.12)

    clear = lambda x, y: s.h(x, y) > .7 and min(seg_dist(x, y, path)[0], seg_dist(x, y, path2)[0]) > 2.1 and abs(y - 1.5) > 1.2
    s.scatter(34, grave, ok=lambda x, y: clear(x, y) and y > 3)

    # Eljudnir, Hel's hall ------------------------------------------------------------------
    s.longhouse(-3, 24, 90, 15, 7, 3.4, "#3a3d49", "#4a4550", "#7dffce", RH=6.4, trim="#24252e")
    z = s.h(-3, 23)
    for k in (-1, 1):
        s.brazier(-3 + k * 3.2, 14.6, 2.1, 1.2, "#2b2d36", fc="#7dffce")
        s.brazier(k * 2.9, -19.2, 1.8, 1.0, "#2b2d36", fc="#7dffce")
    # Garm, chained at the gate
    M = T(-7.4, -1.6, s.h(-7.4, -1.6), rz=-38, s=1.25)
    fur = "#2f3038"
    s.ball(M @ T(0, 0, 1.15, ry=-24, s=(1.35, .62, .75)), fur, 2, .1)
    s.ball(M @ T(1.35, 0, 2.05, s=(.62, .48, .52)), fur, 2, .06)
    s.cyl(M @ T(1.7, 0, 1.95, ry=98), .3, .17, .8, 6, fur)
    for k in (-1, 1):
        s.cyl(M @ T(1.2, k * .28, 2.4, rx=-k * 12), .17, 0, .55, 4, fur)
        s.ball(M @ T(1.78, k * .24, 2.22, s=.08), "#ff5a4a", 1, 0, "glow")
        s.tube([(.85, k * .36, 1.3), (1.0, k * .38, 0)], [.26, .14], 5, fur, M=M)
        s.tube([(-.9, k * .42, .8), (-.4, k * .46, .5), (-.55, k * .46, 0)], [.34, .22, .13], 5, fur, M=M)
    s.tube([(-1.2, 0, .8), (-2.0, .3, .5), (-2.6, .5, .9)], [.2, .15, .03], 5, fur, M=M)
    s.lathe(M @ T(.92, 0, 1.62, ry=38), [(.52, 0), (.6, .05), (.6, .2), (.52, .25)], 9, "#8a5a34", "gold")

    # Modgud asks who crosses, and why the bridge rings under them
    s.folk("modgud", 2.7, -20.4, 160, "guard", "h_modgud")
    for i, (x, y) in enumerate(((-2.4, 7.4), (4.8, 15.4), (-10.6, 9.6), (9.8, 5.2), (-6.4, 14.2), (19.6, 3.6))):
        w = s.rng.uniform(1.5, 3)
        s.folk("shade", x, y, s.rng.uniform(0, 360), "float", ["h_shade", None, "h_shade2", None, None, None][i], path=[(x, y), (x + w, y + 1), (x + w * .4, y + 2.6), (x - 1, y + 1.4)] if i % 2 else None, speed=.5, block=False)
    s.folk("shade", 12.2, 6.4, 130, "float", "h_clerk", block=False)

    def candles(x, y, n=6):
        for _ in range(n):
            s.candle(s.at(x + s.rng.uniform(-.45, .45), y + s.rng.uniform(-.45, .45), -.02), s.rng.uniform(.12, .42), "#c8ffe6" if s.rng.random() < .7 else "#ffd98a")
        s.meta["flames"].append([x, y, s.h(x, y) + .5, .22])

    for x, y in ((9.0, 12.2), (7.6, 8.8), (18.4, 4.6), (20.2, 8.2), (-2.2, 4.2), (2.2, 4.4), (-1.6, 9.8), (1.6, 11.6), (-4.6, 16.2), (-.6, 16.8), (11.9, 7.2), (16.2, 8.2)):
        candles(x, y, s.rng.randint(4, 8))
    for i, (x, y) in enumerate(((-2.0, -24.4), (2.0, -27.6), (-1.7, 6.6), (1.7, 9.2), (-3.0, 13.0), (5.6, 5.6), (10.2, 11.2))):
        s.lantern(x, y, 2.4, "#3f342f", "#a8ffdc", 1.05)
    for x, y in ((-3.1, -17.6), (3.1, -5.2), (12.6, 7.6), (-5.0, 3.0)):
        for i in range(4):
            s.skull(s.at(x + s.rng.uniform(-.4, .4), y + s.rng.uniform(-.4, .4), .0, s.rng.uniform(0, 360)), s.rng.uniform(.9, 1.2))
        s.bones(x, y, 5)
    # a burning ship, drifting down Gjoll
    BX, BY = -13.5, -11.4
    s.longship(T(BX, BY, -.55, rz=8, rx=-3), 11, 2.5, "#3a2f2c", ("#6b2a1e", "#2b2d36"), False)
    s.lathe(T(BX, BY, .2), [(1.0, 0), (.9, .5), (.2, .7)], 8, "#4a3a30")
    for i in range(7):
        s.flame((BX + (i - 3) * .7, BY + .1 * (i - 3) + s.rng.uniform(-.3, .3), .45), s.rng.uniform(1.2, 2.2), "#ffb24a")
    s.meta["smoke"].append([BX, BY, 1.4, 1.7])
    s.rowboat(s.at(6.6, -16.4, .05, 60, rx=12), "#4a3f3a", 3.4)
    # urns and grave goods by the barrow
    for x, y, c in ((11.6, 9.8, "#6d5a52"), (11.2, 10.5, "#5b6a66"), (16.9, 9.2, "#6d5a52"), (17.6, 8.8, "#4f4a58")):
        s.pot(s.at(x, y, 0, s.rng.uniform(0, 90)), c, s.rng.uniform(1.1, 1.6))
        s.blocks.append((x, y, .45))
    s.stone_wall([(4.2, 6.4), (4.6, 9.4), (3.8, 12.4)], .7, "#6a6f79")
    s.stone_wall([(-4.6, 5.4), (-5.2, 8.4), (-5.8, 11.8)], .7, "#6a6f79")
    s.cobbles(path, 1.2, "#8f8b84", chance=.75)
    s.cobbles(path2, 1.0, "#8f8b84", chance=.75)
    s.signpost(1.9, -29.6, [("hilkrint", 92, "#4a3f3a"), ("aftr", -80, "#5a4a40")])
    s.flock("crow", 4, 4, 11, 14, 12)
    s.flock("crow", -3, 24, 17, 9, 9)

    s.scatter(20, lambda x, y: s.dead_tree(x, y, s.rng.uniform(4.5, 9), "#4a474e"), ok=clear)
    s.scatter(24, lambda x, y: s.rock(x, y, s.rng.uniform(.3, 1.3), "#646873"), ok=lambda x, y: s.h(x, y) > -.8 and seg_dist(x, y, path)[0] > 3)
    s.scatter(26, lambda x, y: s.bush(x, y, s.rng.uniform(.35, .7), s.rng.choice(["#55624f", "#4d4f60"]), s.rng.choice([None, "#8a2a2a"])), ok=clear)
    s.scatter(60, lambda x, y: s.flower(x, y, ("#dfe8e0", "#b9c9e0", "#cfe8d8")), ok=clear)
    s.scatter(110, lambda x, y: s.pebble(x, y, "#7d818b"), ok=lambda x, y: s.h(x, y) > -.2)
    s.scatter(24, lambda x, y: s.mushrooms(x, y, "#8fdcc0", 1.1, True), ok=clear)
    s.scatter(22, lambda x, y: s.reeds(x, y, 1.0, c="#6d7a62"), ok=lambda x, y: -.75 < s.h(x, y) < -.1)
    s.scatter(70, lambda x, y: s.grass(x, y, s.rng.uniform(.4, .9), s.rng.choice(["#6f7a62", "#838570", "#5d6470"])), ok=clear)

    s.spawn(0, -27, 0)
    s.bifrost_gate(-5.5, -20, "#5d6864")
    s.cam = dict(eye=(-13, -43, 14), at=(2, 2, 3.5), lens=27, low="#a9bdb0", high="#4a5568", sky=.75, sun=((-.6, .1, .5), "#cfe8dc", 1.9), exp=.45)
    return s
