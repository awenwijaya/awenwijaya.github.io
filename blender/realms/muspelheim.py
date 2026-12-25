"""Muspelheim: basalt, rivers of fire, and the sword Surtr will carry on the last day."""
from common import *
from props import wobble


def build():
    s = Stage("muspelheim", 37, 83)
    s.landing = [(0, -38), (0, -20)]
    WL = .35

    A = [(4, 30), (9, 19), (3, 12), (12, 5), (20, -4), (28, -9), (42, -14)]
    B = [(3, 12), (-8, 9), (-15, 1), (-24, -3), (-42, -6)]

    def height(x, y):
        z = 2.2 + 1.8 * fbm(x, y, .06)
        d = math.hypot((x + 2) * .9, y - 31)
        cone = max(0, 19 - d * 1.05) * (1 + .22 * noise.noise(Vector((x * .3, y * .3, 0))))
        if d < 5.2:
            cone = min(cone, 11.8)
        z = z + cone
        ea = min(seg_dist(x, y, A)[0], seg_dist(x, y, B)[0]) + 1.2 * fbm(x, y, .16)
        return lerp(-1.2, z, smooth(2.0, 3.7, ea) if d > 13 else 1)

    s.height = height
    s.flat(0, 1.5, 6.4, 2.6)
    s.flat(17, 13, 4.6, 3.0)

    path = [(0, -34), (2, -22), (-1, -12), (0, -4)]

    def ground(p, n):
        g = mix("#3a3136", "#51424a", .5 + fbm(p.x, p.y, .1) * 1.8)
        g = mix(g, "#6b4638", smooth(.12, .5, fbm(p.x + 50, p.y, .12)))
        g = mix("#7a5a4c", g, smooth(.8, 1.9, seg_dist(p.x, p.y, path)[0]))
        g = mix("#b0401c", g, smooth(.4, 1.5, p.z))
        return mix("#33292f", g, smooth(.55, .85, n.z))

    s.terrain(ground, .9, "#40343a", "#1e181d", 22, water=WL, water_col="#ff6a1a", water_m="lava")
    s.cyl(T(-2, 31, 12.3), 4.9, 4.9, .3, 14, "#ff8a2a", "lava")
    for a0 in (-1.9, -.9, -1.4):                                             # streams down the cone
        pts = []
        for i in range(13):
            r = 4.6 + i * 1.25
            a = a0 + .22 * math.sin(i * .7 + a0 * 3)
            x, y = -2 + r * math.cos(a), 31 + r * math.sin(a)
            pts.append(Vector((x, y, s.h(x, y) + .12)))
        vs = []
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, 12)] - pts[max(i - 1, 0)]).normalized()
            nn = Vector((-d.y, d.x, 0)) * (.7 - .02 * i)
            for k in (-1, 1):
                q = p + nn * k
                vs.append((q.x, q.y, max(p.z, s.h(q.x, q.y) + .12)))
        s.add(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[::-1] for i in range(12)], "#ff7a1f", None, "lava")
    for i in range(7):
        s.ball(T(-2 + s.rng.uniform(-1, 1) + i * .9, 31, 18 + i * 3.4, s=(3 + i * 1.0, 3 + i * .9, 2.2 + i * .5)), "#4b3d42", 2, .25, "cloud")

    # basalt columns
    def basalt(x, y, k=1.0, n=13):
        for i in range(n):
            q, r = divmod(i, 4)
            xx, yy = x + (q + .5 * (r % 2)) * 1.05 * k, y + r * .92 * k
            h = s.rng.uniform(1.4, 6.5) * k * (1 - .35 * abs(q - 1.5) / 2)
            s.cyl(T(xx, yy, s.h(xx, yy) - .6, rz=30), .6 * k, .57 * k, h, 6, mix("#4a4047", "#5f525a", s.rng.random()), var=.1)

    dry = lambda x, y: s.h(x, y) > 1.6 and seg_dist(x, y, path)[0] > 3.2 and math.hypot(x + 2, y - 31) > 17
    s.scatter(15, lambda x, y: basalt(x, y, s.rng.uniform(.7, 1.35)), ok=lambda x, y: dry(x, y) and dry(x + 3, y + 3) and math.hypot(x, y - 1) > 11)

    # Surtr's sword ---------------------------------------------------------------
    z = s.h(17, 13)
    S = T(17, 13, z - 1.6, rx=6, ry=9, rz=-24)
    st = "#6d5a5c"
    s.slab(S, [(-.25, 0), (.25, 0), (1.15, 2.4), (1.25, 13), (-1.25, 13), (-1.15, 2.4)], .34, st, "gold", .04)
    s.slab(S, [(-.22, 1.4), (.22, 1.4), (.3, 12.8), (-.3, 12.8)], .46, "#ffb24a", "glow", .03)
    for k in (-1, 1):
        s.tube([(k * 1.17, 0, 2.6), (k * 1.27, 0, 12.9)], .1, 4, "#ff6a1a", "glow", M=S)
    s.slab(S, [(-3.3, 13.5), (-2.8, 12.9), (2.8, 12.9), (3.3, 13.5), (2.6, 14.1), (-2.6, 14.1)], .9, "#3a2f35", "gold")
    s.tube([(0, 0, 14), (0, 0, 17.6)], [.44, .36], 8, "#5a2a1e", M=S)
    s.ball(S @ T(0, 0, 18.2, s=(.95, .6, .85)), "#3a2f35", 1, 0, "gold")
    s.runes(S @ T(0, -.28, 7.4), "surtR", .95, "#fff0c0", "glow", vertical=True)
    for i in range(12):
        a = TAU * i / 12
        x, y = 17 + 2.2 * math.cos(a), 13 + 2.2 * math.sin(a)
        s.rock(x, y, s.rng.uniform(.5, 1.1), "#51424a")

    # a crossing to the sword: slabs of basalt on basalt legs
    s.bridge((5.4, 3.4, s.h(5.4, 3.4) + .05), (11.9, 11.7, s.h(11.9, 11.7) + .05), 2.4, .9, "#5f525a", stone=True)
    s.cobbles([(1.5, -4.2), (4.2, 1.0), (5.4, 3.4)], 1.0, "#6d5f66")
    s.cobbles(path, 1.3, "#6d5f66", chance=.8)
    # horns of obsidian over the way in
    for k in (-1, 1):
        P = catmull([(k * 4.4, -23.5, s.h(k * 4.4, -23.5) - .6), (k * 5.0, -23.4, 4.6), (k * 3.6, -23.4, 8.4), (k * .9, -23.4, 10.2)], 5)
        s.tube(P, [1.15, .95, .6, .05], 7, "#2a2230", "gold", var=.1)
        for i in (4, 8, 11):
            s.tube([P[i] + Vector((-k * .3, -.55, 0)), P[i] + Vector((0, -.75, .1)), P[i] + Vector((k * .4, -.5, .2))], .07, 4, "#ff7a2a", "glow")
        s.blocks.append((k * 4.5, -23.5, 1.4))

    def shard(x, y):
        for i in range(s.rng.randint(3, 6)):
            h = s.rng.uniform(.8, 3.2)
            s.crystal(s.at(x + s.rng.uniform(-.7, .7), y + s.rng.uniform(-.7, .7), -.3, s.rng.uniform(0, 360), rx=s.rng.uniform(-24, 24), ry=s.rng.uniform(-24, 24)), h * .16, h, s.rng.choice(["#2b2233", "#3a2a3c", "#231c28"]), "ice")

    # the sons of Muspell, waiting
    s.folk("sentinel", -3.4, -8.2, 170, "guard", "u_watch", s=1.0)
    s.folk("sentinel", 12.6, 14.6, 150, "guard", "u_sword", s=1.05)
    s.folk("sentinel", 18.8, 9.0, 60, "guard", s=1.0)
    s.folk("wayfarer", 1.6, -17.6, 150, "talk", "u_lost")
    s.folk("wolf", -10, -14, 0, "idle", path=[(-10, -14), (-13, -9), (-9, -6), (-6, -11)], speed=1.5, s=1.15)
    # weapons for the last day, chains, bones
    for x, y, r in ((-7.4, -3.4, 70), (6.8, -8.4, -30)):
        s.weapon_rack(s.at(x, y, 0, r), ("#5a1c10", "#2e2529"))
    s.anvil(s.at(-8.6, 1.6, 0, 30), 1.7, "#3a2f35")
    s.box(s.at(-8.6, 1.6, 1.36, 30), (1.1, .16, .07), "#ff8a35", "glow")
    for x, y in ((9.4, -14.6), (-15, -20), (22, -16)):
        s.bones(x, y, 8, "#cdbda6")
        s.skull(s.at(x + .5, y + .4, 0, s.rng.uniform(0, 360)), 1.6, "#cdbda6")
    for i in range(6):                              # vents
        a = s.rng.uniform(0, TAU)
        x, y = [(-14, -12), (12, -18), (-20, -14), (24, 2), (-6, -22), (9, -3)][i]
        s.lathe(s.at(x, y, -.15), [(1.15, 0), (.8, .35), (.46, .62), (.34, .55), (.3, .2)], 10, "#40343a", var=.14)
        s.cyl(s.at(x, y, .2), .33, .33, .05, 9, "#ff7a2a", "glow")
        s.meta["smoke"].append([x, y, s.h(x, y) + .5, .9])
        s.blocks.append((x, y, 1.1))
    # crust that cooled on the rivers
    for q, w in ((A, 1.3), (B, 1.3)):
        P = catmull([Vector((*p, 0)) for p in q], 9)
        for p in P[4:]:
            if s.rng.random() < .75 and math.hypot(p.x, p.y) < 35:
                x, y, n_ = p.x + s.rng.uniform(-w, w), p.y + s.rng.uniform(-w, w), s.rng.randint(5, 7)
                s.cyl(T(x, y, WL - .02, rz=s.rng.uniform(0, 360), s=(1, s.rng.uniform(.6, 1), 1)), s.rng.uniform(.35, .85), .3, .1, n_, "#3a2b2f", var=.12)
    s.flock("crow", 4, 6, 13, 9, 16)

    # five beacons, lit one from the next, up to the watchman's bell --------------------
    z = s.h(0, 1.5)
    s.cyl(T(0, 1.5, z - .2), 5.6, 5.2, .5, 11, "#5f525a")
    s.cyl(T(0, 1.5, z + .25), 4.3, 4.1, .35, 11, "#6d5f66")
    pts = []
    for i in range(5):
        a = math.radians(205 - i * 57.5)
        x, y = 3.4 * math.cos(a), 1.5 + 3.4 * math.sin(a)
        h = 1.5 + i * .42
        s.box(T(x, y, z + .55, rz=math.degrees(a)), (.8, .8, h), "#453a42", taper=.72)
        s.lathe(T(x, y, z + .5 + h), [(.25, 0), (.66, .22), (.8, .62), (.66, .58)], 8, "#2a2328", "gold")
        s.flame((x, y, z + .5 + h + .65), 1.0 + i * .16)
        s.runes(T(x, y, z + .55 + h * .52, rz=math.degrees(a) - 90 + 180) @ T(0, -.37, 0), "fuþor"[i], .62, "#ff9a3a", "glow")
        pts.append((x, y))
    M = T(0, 2.3, z + .6, rz=0)
    for k in (-1, 1):
        s.box(M @ T(k * 1.0, 0, 0), (.22, .22, 3.0), "#3a2a26")
    s.box(M @ T(0, 0, 2.95), (2.7, .28, .24), "#3a2a26")
    s.lathe(M @ T(0, 0, 1.55), [(.72, 0), (.6, .2), (.45, .75), (.3, 1.05), (.1, 1.2)], 10, "#e0a83a", "gold")
    s.ball(M @ T(0, 0, 1.45, s=.15), "#3a2f35", 1, 0, "gold")
    # a sheaf of request tallies, one notch each
    for i in range(6):
        s.box(M @ T(-.5 + i * .2, -1.15, .02, rx=-8 + i * 2, rz=s.rng.uniform(-8, 8)), (.13, .06, 1.0 + (i % 3) * .14), "#d8b98a")
    s.box(M @ T(0, -1.15, 0), (1.5, .5, .4), "#5a3a2c")
    s.relic("ticketing", (0, 1.8, z + 2.0), (-.6, -7.6, z + 3.5))

    s.scatter(44, lambda x, y: s.rock(x, y, s.rng.uniform(.3, 1.6), s.rng.choice(["#453a42", "#5a4a50"])), ok=dry)
    s.scatter(12, lambda x, y: s.dead_tree(x, y, s.rng.uniform(3.5, 6.5), "#2a2024"), ok=dry)
    s.scatter(24, shard, ok=dry)
    s.scatter(200, lambda x, y: s.pebble(x, y, s.rng.choice(["#5a4a50", "#3a2f35", "#7a5a4c"])), ok=lambda x, y: s.h(x, y) > 1.3)
    s.scatter(70, lambda x, y: s.grass(x, y, s.rng.uniform(.4, .8), s.rng.choice(["#8a4a2e", "#6b3a2c", "#a8622f"])), ok=dry)

    def ember_crack(x, y):
        a = s.rng.uniform(0, TAU)
        p = Vector((x, y, 0))
        L = []
        for i in range(5):
            L.append((p.x, p.y, s.h(p.x, p.y) + .07))
            a += s.rng.uniform(-.7, .7)
            p += Vector((math.cos(a), math.sin(a), 0)) * .7
        for q, r in zip(L, L[1:]):
            s.tube([q, r], .06, 3, "#ff7a2a", "glow")

    s.scatter(34, ember_crack, ok=dry)
    # ribs of some fire-thing, half sunk
    for i in range(6):
        x, y = -19 + i * 1.7, -16 + i * .8
        zz = s.h(x, y)
        w = 2.2 + 1.2 * math.sin(i / 5 * math.pi)
        for k in (-1, 1):
            P = [(x - k * w * .36, y + k * w * .9, zz - .4), (x - k * w * .42, y + k * w * .95, zz + w), (x - k * w * .12, y + k * w * .28, zz + w * 1.75)]
            s.tube(catmull(P, 4), [.28, .2, .04], 5, "#c9b9a4")
    for x, y in ((3.4, -20), (-3.6, -15), (3.2, -9)):
        s.brazier(x, y, 1.8, 1.0, "#2a2328")

    s.spawn(0, -28, 0)
    s.bifrost_gate(-3, -18.5, "#4b4244")
    s.cam = dict(eye=(-13, -44, 15), at=(2, 3, 4), lens=27, low="#e2703a", high="#3a2030", sky=.6, sun=((-.4, -.5, .6), "#ffb27a", 1.9), exp=.15)
    return s
