"""Jotunheim: a mountain that sits up and looks at you, Skrymir's glove, Mimir's well."""
from common import *
from props import wobble


def build():
    s = Stage("jotunheim", 40, 53)
    s.landing = [(0, -40), (0, -22)]
    SN = "#eef2f4"

    def height(x, y):
        z = 1.6 + 1.8 * fbm(x, y, .05)
        ridge = smooth(12, 40, y + .25 * abs(x)) * 16 * (.55 + abs(noise.noise(Vector((x * .07, y * .07, 4)))) * 1.6)
        side = smooth(24, 40, abs(x)) * 9 * (.6 + abs(noise.noise(Vector((x * .09, y * .09, 8)))) * 1.4)
        for fx, fy, a in prints:                # a giant walked here after the thaw
            c, d = math.cos(a), math.sin(a)
            u, v = (x - fx) * c + (y - fy) * d, -(x - fx) * d + (y - fy) * c
            z -= .5 * smooth(1, .72, math.hypot(u / 1.1, v / 2.3)) + .35 * smooth(1, .7, math.hypot(u / .8, (v + 2.0) / .8))
        return z + max(ridge, side)

    prints = [(4.6, -29, .12), (7.8, -23.5, .16), (5.2, -17.6, .0), (9.4, -12.6, -.1), (-5.6, -13.4, .1), (-3.6, 2.4, .05)]
    s.height = height
    s.flat(-17, -4, 8.5, 1.6)
    s.flat(15, 3, 6.8, 2.0)
    s.flat(0, 16, 9.5, 3.4)
    s.flat(3, -16, 4, 1.7)

    path = [(0, -36), (1, -22), (-1, -8), (-2, 4), (0, 10)]

    def ground(p, n):
        g = mix("#7d8a62", "#98946a", .5 + fbm(p.x, p.y, .08) * 1.7)
        g = mix("#a29275", g, smooth(1.2, 2.6, seg_dist(p.x, p.y, path)[0]))
        g = mix("#6f7681", g, smooth(.62, .88, n.z))
        return mix(g, SN, smooth(5.5, 8.5, p.z + 3 * noise.noise(p * .25)) * smooth(.35, .7, n.z))

    s.terrain(ground, .92, "#69707b", "#363b46", 26)
    for fx, fy, a in prints[:3]:            # rain gathers in the deep ones
        s.cyl(T(fx, fy, s.h(fx, fy) + .13, rz=math.degrees(a), s=(.8, 1.75, 1)), 1, 1, .05, 16, "#7fa3b5", "water")

    def flora(x, y):
        g = mix("#8c9a68", "#aaa46c", .5 + fbm(x, y, .08) * 1.7)
        z = s.h(x, y)
        slope = abs(s.h(x + .5, y) - z) + abs(s.h(x, y + .5) - z)
        inside = min(math.hypot(x - q[0], y - q[1]) for q in prints)
        return g, smooth(1.6, 2.8, seg_dist(x, y, path)[0]) * smooth(6.5, 4, z) * smooth(.7, .4, slope) * (.6 + .5 * fbm(x + 5, y, .14)) * smooth(1.6, 2.6, inside)

    s.flora = flora

    # the seated jotunn ------------------------------------------------------
    z = s.h(0, 18)
    st = lambda p, n: mix(mix("#747d8a", "#59616e", .5 + noise.noise(p * .45)), SN, smooth(.55, .9, n.z) * .85)
    J = T(0, 21, z - .5)

    def blob(x, y, zz, sx, sy, sz, sub=3, r=.2, rx=0, ry=0, rz=0, c=st):
        s.ball(J @ T(x, y, zz, rx, ry, rz, (sx, sy, sz)), c, sub, r, "matte", .06, 1.6)

    blob(0, 1, 7.5, 6.0, 4.6, 6.6)                               # torso
    blob(0, 0, 11.4, 7.0, 4.2, 3.4, 3, .18)                      # shoulders
    blob(0, -1.4, 3.0, 5.4, 4.2, 3.2)                            # lap
    for k in (-1, 1):
        blob(k * 3.3, -5.2, 2.7, 2.1, 4.4, 2.0, 2, .16)          # thighs
        blob(k * 3.6, -9.2, 1.4, 1.7, 1.9, 2.4, 2, .16)          # shins
        blob(k * 3.7, -10.8, .5, 1.6, 2.2, .9, 2, .14)           # feet
        blob(k * 6.6, -.8, 8.4, 1.9, 2.1, 3.6, 2, .18, ry=k * -10)
        blob(k * 5.4, -4.0, 5.2, 1.5, 3.4, 1.5, 2, .16, rz=k * 16)
        blob(k * 4.2, -6.9, 5.0, 1.5, 1.6, 1.2, 2, .2)           # hands on knees
    blob(0, -1.6, 15.6, 2.7, 2.5, 3.0, 3, .12)                   # head
    blob(0, -3.4, 16.9, 2.5, 1.0, .62, 2, .12)                   # brow
    s.slab(J @ T(0, -4.3, 0), [(-.5, 14.9), (.5, 14.9), (.28, 16.7), (-.28, 16.7)], 1.2, "#6a7380")
    for k in (-1, 1):
        s.ball(J @ T(k * 1.02, -3.85, 16.15, s=(.36, .22, .2)), "#ffd98a", 1, 0, "glow")
        s.tube([(k * 2.2, -1.4, 17.6), (k * 3.9, -1.6, 18.4), (k * 4.4, -2.2, 20.2)], [.62, .42, .05], 6, "#c9c3b2", M=J)
    for i in range(15):                                          # beard of ice and roots
        u = i / 14 * 2 - 1
        L = 5.2 * (1 - .45 * abs(u)) * s.rng.uniform(.85, 1.1)
        s.tube([(u * 2.1, -3.2 - (1 - u * u) * .7, 14.7), (u * 2.0, -4.6, 14.2 - L * .45), (u * 1.2, -4.5, 14.2 - L)],
               [.5, .42, .05], 5, mix("#dfe8ec", "#aebcc6", s.rng.random()), M=J)
    for i in range(16):
        a = s.rng.uniform(.3, 2.8)
        X = 6.4 * math.cos(a)
        pz = z - .5 + 12.4 + 1.6 * math.sin(a)
        M = T(X, 21 + s.rng.uniform(-1, 2.2), pz)
        s.cyl(M, .34 * 1.2, 0, s.rng.uniform(1.2, 2.2), 6, "#3a5a45", "leaf")

    # Skrymir's glove: one glove, five rooms --------------------------------
    z = s.h(-17, -4)
    G = T(-19, -1.5, z, rz=-122, s=1.12)
    le = lambda p, n: mix("#9a6a42", "#7a4f30", .5 + noise.noise(p * .6))
    s.ball(G @ T(0, 0, 1.6, s=(4.3, 3.7, 2.1)), le, 3, .07, freq=1.2)
    fx = [(-2.9, 6.2, -14), (-1.05, 7.2, -4), (.95, 7.0, 5), (2.8, 5.8, 15)]
    for i, (x, L, a) in enumerate(fx):
        A = G @ T(x, 2.2, 1.35, rz=-a)
        s.tube([(0, 0, .1), (0, L * .3, .25), (0, L * .62, .1), (0, L * .74, -.05), (0, L * .8, -.1)], [1.2, 1.18, 1.05, .8, .35], 9, le, M=A)
        s.tube([(-.95, L * .2, .72), (0, L * .2, 1.42), (.95, L * .2, .72)], .06, 4, "#e6d3ac", M=A)
        # each finger is a lodging with its own door and colour
        cc = ["#a5301f", "#2f7a78", "#d0a03e", "#4b5f9e"][i]
        D = A @ T(0, L * .8 + .02, -1.2)
        s.box(D @ T(0, .1, 0), (.95, .2, 1.35), cc)
        s.box(D @ T(0, .24, .1), (.5, .05, .8), "#ffd48a", "glow")
        s.box(D @ T(0, .3, 1.4), (1.35, .7, .12), cc)
    th = G @ T(3.6, -.6, 1.2, rz=-58)
    s.tube([(0, 0, .1), (0, 1.8, .2), (0, 3.4, 0), (0, 4.0, -.1)], [1.25, 1.2, .95, .4], 9, le, M=th)
    D = th @ T(0, 4.05, -1.1)
    s.box(D @ T(0, .05, 0), (.95, .2, 1.3), "#7d4b7a")
    s.box(D @ T(0, .2, .1), (.5, .05, .8), "#ffd48a", "glow")
    s.box(D @ T(0, .26, 1.35), (1.35, .7, .12), "#7d4b7a")
    s.tube([(0, -2.4, 1.6), (0, -3.6, 1.7), (0, -5.6, 1.8)], [3.0, 2.8, 3.3], 12, le, M=G, flat=.62, caps=False)
    s.tube([(0, -5.2, 1.78), (0, -6.0, 1.85)], [3.5, 3.6], 12, "#e9dfcc", M=G, flat=.62)
    for k in range(3):
        s.tube([(-1.5 + k * 1.5, -.8, 3.62 - abs(k - 1) * .22), (-1.5 + k * 1.5, 1.4, 3.35 - abs(k - 1) * .3)], .09, 4, "#e6d3ac", M=G)
    f = G @ Vector((.4, 6.2, 1.0))
    e = G @ Vector((1.2, 20.5, 8.0))
    s.relic("storefront", tuple(f), tuple(e), reach=10)

    # Mimir's well -----------------------------------------------------------
    z = s.h(15, 3)
    for i in range(14):
        a = TAU * i / 14
        for r in range(2):
            s.box(T(15 + 2.75 * math.cos(a + r * .2), 3 + 2.75 * math.sin(a + r * .2), z - .15 + r * .55, rz=math.degrees(a + r * .2) + 90 + s.rng.uniform(-4, 4)),
                  (1.22, .72, .56), "#8a909a", var=.12)
    s.cyl(T(15, 3, z + .55), 2.5, 2.5, .05, 14, "#57c6dc", "glow")
    s.ball(T(15, 3, z + 1.15, rx=-8, rz=-22, s=(.92, .95, 1.15)), "#9aa3a6", 3, .07)          # his head
    M = T(15, 3, z + 1.15, rz=-22)
    s.ball(M @ T(0, -.72, .34, s=(.8, .32, .18)), "#848d92", 1, .1)
    s.slab(M @ T(0, -.98, 0), [(-.14, -.1), (.14, -.1), (.08, .4), (-.08, .4)], .32, "#848d92")
    for k in (-1, 1):
        s.ball(M @ T(k * .33, -.86, .18, s=(.12, .08, .08)), "#8df0ff", 1, 0, "glow")
        for j in range(4):
            s.tube([(k * (.1 + j * .16), -.86, -.3), (k * (.14 + j * .22), -1.1, -.75)], [.13, .05], 4, "#e9edee", M=M)
        s.tube([(k * .8, .1, .5), (k * 1.05, .2, -.1), (k * 1.0, .1, -.6)], [.2, .16, .08], 4, "#e9edee", M=M)
    s.root([(39, 12, 22), (30, 9, 17), (22, 8, 10), (17.6, 6.6, 5.2), (16.4, 5.1, 1.6)], 2.4, .45)
    s.root([(24, 9, 11.5), (20, 11.5, 6), (18.5, 13, 2)], 1.0, .3)
    s.root([(20, 7.4, 8), (21.5, 3, 5), (20.4, .4, 1.5)], .7, .22)
    s.lathe(T(12.2, .8, z), [(.18, 0), (.08, .2), (.32, .5), (.4, .85), (.34, .85)], 8, "#d0a03e", "gold")
    s.runes(T(15, 3, z + .72, rz=-28) @ T(0, -3.14, 0), "mimiR", .5, "#a5301f")
    s.relic("inem", (15, 3, z + 1.3), (11.2, -4.0, z + 3.0))

    # things the giants left lying about -------------------------------------
    z = s.h(3, -16)
    A = T(15, -17, s.h(15, -17) - .4, rx=8, ry=-24, rz=-150)                 # an axe as tall as a hall
    s.tube([(0, 0, 0), (0, 0, 9.5)], .34, 7, "#5a4130", M=A)
    ax = [(0, 7.0), (1.3, 7.1), (3.3, 5.6), (3.9, 7.7), (3.4, 9.9), (1.2, 8.6), (0, 8.7)]
    s.slab(A, ax[::1], .34, "#a9b1b8", "gold", .03)
    s.tube([(0, 0, 6.7), (0, 0, 9.0)], .46, 7, "#3c4046", M=A)
    C = s.at(-6.5, -19, -.5, 30, rx=68)                                       # a dropped drinking cup
    s.lathe(C, [(1.2, 0), (1.5, .5), (1.6, 2.6), (1.8, 3.1), (1.6, 3.1), (1.4, 2.7)], 11, "#6b4a34", var=.09)
    s.lathe(C, [(1.62, 2.2), (1.7, 2.25), (1.72, 2.6), (1.64, 2.6)], 11, "#d0a03e", "gold")

    # the giants' camp: a cauldron you could moor a ship in
    cx, cy = 11.4, -8.4
    z = s.h(cx, cy)
    for i in range(11):
        a = TAU * i / 11
        s.rock(cx + 2.7 * math.cos(a), cy + 2.7 * math.sin(a), .75, "#747b86")
    for i in range(5):
        a = TAU * i / 5 + .2
        s.tube([(cx + 2.3 * math.cos(a), cy + 2.3 * math.sin(a), z + .15), (cx, cy, z + 1.2)], .3, 7, "#4a3528")
    for i in range(6):
        a = TAU * i / 6
        s.flame((cx + .8 * math.cos(a), cy + .8 * math.sin(a), z + .7), 2.1)
    for i in range(3):
        a = TAU * i / 3 + .5
        s.tube([(cx + 3.6 * math.cos(a), cy + 3.6 * math.sin(a), z - .3), (cx - .25 * math.cos(a), cy - .25 * math.sin(a), z + 8)], .2, 7, "#5a4130")
    s.lathe(T(cx, cy, z + 2.3), [(.6, 0), (1.7, .5), (2.05, 1.5), (1.75, 2.5), (2.0, 2.7), (1.75, 2.75)], 16, "#33363d", var=.06)
    s.cyl(T(cx, cy, z + 4.7), 1.75, 1.75, .06, 16, "#b0793f")
    for i in range(7):
        a, r = i * 2.4, .55 * math.sqrt(i)
        s.ball(T(cx + r * math.cos(a), cy + r * math.sin(a), z + 4.8, s=.34), ["#c98f4a", "#d8693a", "#8fae5a"][i % 3], 1, .15)
    for a in (0, 180):
        s.chain((cx + 1.95 * math.cos(math.radians(a)), cy, z + 4.8), (cx, cy, z + 7.7), 0, .2)
    s.meta["smoke"].append([cx, cy, z + 5, 2.0])
    s.blocks += [(cx, cy, 3.1)]
    for a, L in ((200, 5.4), (285, 4.8)):
        s.log(cx + 5.6 * math.cos(math.radians(a)), cy + 5.6 * math.sin(math.radians(a)), L, .62, a + 90, "#6b4c36")
    # people passing through, very small
    s.folk("wayfarer", -9.4, -11.4, 160, "talk", "j_thor")
    s.folk("merchant", -8.0, -12.4, 60, "idle")
    s.folk("skadi", 10.4, -2.6, -20, "idle", "j_skadi")
    s.campfire(-9.2, -13.8, pot=True)
    s.tent(s.at(-12.6, -14.6, 0, 20), "#d9ceb2", "#2f5a73")
    s.meta["labels"].append({"key": "j_giant", "pos": [0, 16.0, s.h(0, 18) + 19.5], "r": 24})
    # sheep-sized goats, giant-sized everything else
    for x, y in ((-6.5, 3), (-9, 7), (8.5, 8.5), (22, -14)):
        s.folk("goat", x, y, s.rng.uniform(0, 360), "graze", path=[(x, y), (x + 2, y + 1), (x + 1, y + 3), (x - 1.4, y + 2)], speed=.8)

    def cairn(x, y, k=1.0, flag=None):
        zz = 0
        for i in range(6):
            r = k * (.62 - i * .085)
            s.ball(s.at(x + s.rng.uniform(-.05, .05), y + s.rng.uniform(-.05, .05), zz + r * .4, s.rng.uniform(0, 360), (r * 1.15, r, r * .55)), wobble(s.rng, "#8a909a", .2), 2, .16)
            zz += r * .85
        s.blocks.append((x, y, .85 * k))
        if flag:
            s.tube([(x, y, s.h(x, y) + zz), (x, y, s.h(x, y) + zz + 1.6)], .03, 5, "#4a3528")
            for i in range(3):
                h = s.h(x, y) + zz + 1.5 - i * .24
                s.add([(x, y, h), (x + .7, y + .1, h - .1), (x, y, h - .2)], [(0, 1, 2), (2, 1, 0)], flag[i % len(flag)], None, "leaf")

    for x, y, k in ((2.6, -25.4, 1.0), (-3.2, -20.2, .9), (3.4, -3.6, 1.1), (-4.6, 6.6, 1.0), (24, 4, 1.4), (-28, -12, 1.5)):
        cairn(x, y, k, ("#a5301f", "#e6e0d0", "#2f5a73"))
    for i in range(6):                      # a string of somebody's washing: mittens the size of doors
        x, y = 18.5 + i * 1.5, -24 + i * .9
        if i in (0, 5):
            s.tube([(x, y, s.h(x, y) - .3), (x, y, s.h(x, y) + 5.4)], .16, 6, "#5a4130")
            s.blocks.append((x, y, .5))
    s.tube([(18.5, -24, s.h(18.5, -24) + 5.2), (22.2, -21.7, s.h(22, -22) + 4.6), (26, -19.5, s.h(26, -19.5) + 5.2)], .04, 4, "#c9b98b")
    for i, c in enumerate(("#a5301f", "#d9ceb2", "#2f5a73")):
        M = T(19.8 + i * 1.7, -23.2 + i * 1.02, s.h(21, -22.5) + 3.0, rz=31)
        s.slab(M, [(-.5, 1.7), (.5, 1.7), (.55, .7), (.35, 0), (-.35, 0), (-.55, .7)], .16, c, "leaf")
        s.slab(M, [(.45, 1.0), (.95, .8), (.9, .45), (.5, .5)], .15, c, "leaf")
    s.signpost(1.9, -31.8, [("mimiR", 60, "#7a5a3e"), ("skrymiR", 128, "#8a6a48")])
    s.flock("crow", 0, 20, 22, 12, 12)
    s.flock("crow", 14, -10, 10, 5, 8)

    clear = lambda x, y: seg_dist(x, y, path)[0] > 2.6 and s.h(x, y) < 9 and math.hypot(x - 11.4, y + 8.4) > 7
    s.scatter(95, lambda x, y: s.pine(x, y, s.rng.uniform(1.8, 4.2), "#35564a", snow=SN if s.h(x, y) > 4 else "#a9b8a0"),
              ok=lambda x, y: clear(x, y) and (y > 6 or abs(x) > 19))
    s.scatter(30, lambda x, y: s.rock(x, y, s.rng.uniform(.5, 2.3), "#747b86"), ok=clear)
    s.scatter(110, lambda x, y: s.grass(x, y, s.rng.uniform(.5, .9), s.rng.choice(["#8f9a66", "#a7a272"])), ok=lambda x, y: clear(x, y) and s.h(x, y) < 5)
    green = lambda x, y: clear(x, y) and s.h(x, y) < 4.5
    s.scatter(90, lambda x, y: s.flower(x, y, ("#f4efe0", "#e0b64a", "#9a8fd0")), ok=green)
    s.scatter(40, lambda x, y: s.bush(x, y, s.rng.uniform(.35, .7), s.rng.choice(["#6d7f52", "#8a7a4a", "#94613f"]), s.rng.choice([None, "#b0392a"])), ok=green)
    s.scatter(150, lambda x, y: s.pebble(x, y, "#878d97"), ok=lambda x, y: s.h(x, y) < 6)
    s.scatter(34, lambda x, y: s.fern(x, y, s.rng.uniform(.7, 1.1), "#7d8f5a"), ok=green)
    s.bones(6.5, -5.4, 9)
    s.bones(14.5, -14.2, 7)
    for i in range(5):                                                        # menhirs along the giants' road
        for k in (-1, 1):
            x, y = k * (4.6 + s.rng.uniform(-.4, .4)), -30 + i * 6.5
            if math.hypot(x + 17, y + 4) < 9.5 or (x > 0 and i in (2, 3)):
                continue
            s.box(s.at(x, y, -.3, s.rng.uniform(-12, 12), rx=s.rng.uniform(-6, 6)), (1.3, .9, s.rng.uniform(2.6, 4.4)), "#7c838e", taper=.7, var=.1)

    s.spawn(0, -30, 0)
    s.bifrost_gate(3, -20.5)
    s.cam = dict(eye=(7, -47, 14), at=(-1, 2, 7), lens=27, low="#e3dccf", high="#7f9cc0", sky=.95, sun=((.6, -.5, .55), "#ffe0bd", 3.4))
    return s
