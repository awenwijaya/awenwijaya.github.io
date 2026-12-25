"""Asgard: Valhalla under a roof of shields, Bifrost, and the high seat Hlidskjalf."""
from common import *
from props import wobble


def build():
    s = Stage("asgard", 37, 23, .05)
    s.landing = [(0, -36), (0, -18)]

    def height(x, y):
        z = 1.2 + .7 * fbm(x, y, .06)
        r = math.hypot(x, (y - 11) * 1.15)
        for k, (rad, up) in enumerate(((23, 1.5), (18.5, 1.5))):        # two broad terraces
            z += up * smooth(rad + .9, rad - .9, r)
        # crag that carries the high seat
        d = math.hypot(x - 23, y - 9)
        z += 9.5 * smooth(8.2, 4.4, d + 1.4 * fbm(x, y, .2))
        return z

    s.height = height
    s.flat(0, 13, 14.5, 4.4)
    s.flat(23, 9, 3.4, 11.4)
    s.flat(-20, 4, 3.4, 2.9)
    s.flat(0, -30, 5, 1.2)

    way = [(0, -36), (0, -20), (0, -6), (0, 3)]

    def ground(p, n):
        g = mix("#8fae6b", "#b9c27e", .5 + fbm(p.x, p.y, .08) * 1.7)
        g = mix("#e4dcc8", g, smooth(2.1, 2.6, seg_dist(p.x, p.y, way)[0]))
        if math.hypot(p.x, p.y - 13) < 14:
            g = mix("#ded6c4", "#efe8d8", float((int(p.x * .5 + 50) + int(p.y * .5 + 50)) % 2))
        return mix("#c3bbab", g, smooth(.6, .88, n.z))

    s.terrain(ground, .86, "#b7ad9c", "#7d7a80", 24)

    def flora(x, y):
        g = mix("#9dbd6c", "#c6cc7e", .5 + fbm(x, y, .08) * 1.7)
        k = smooth(2.5, 3.2, seg_dist(x, y, way)[0]) * smooth(14, 15, math.hypot(x, y - 13)) * (.55 + .5 * fbm(x + 40, y, .15))
        return g, k * smooth(9.4, 10.4, math.hypot(x - 23, y - 9)) * smooth(2.4, 3.4, math.hypot(x + 9.5, y + 15))

    s.flora = flora
    s.climb((0, -13), (0, 0), 4.6, "#efe8d8", "#e0a83a")
    s.climb((-24, -8), (-14, 2), 2.4, "#e4dcc8")
    s.climb((24, -12), (13, 0), 2.4, "#e4dcc8")
    for i in range(24):                     # the way is paved
        for k in (-1, 0, 1):
            y = -33.5 + i * 1.42
            if not (-11.4 < y < -3.4):
                s.box(s.at(k * 1.36 + s.rng.uniform(-.04, .04), y, -.07, s.rng.uniform(-2, 2)), (1.3, 1.34, .12), wobble(s.rng, "#ded5c0", .14), "matte+", var=.05)


    # Valhalla ------------------------------------------------------------
    z = s.h(0, 13)
    stone, gold, dark = "#e9e1d0", "#e0a83a", "#5a3a2c"
    for i, (w, l) in enumerate(((17.5, 25), (16.3, 23.8), (15.1, 22.6))):
        s.box(T(0, 14, z + i * .4), (w, l, .42), mix(stone, "#ffffff", i * .1))
    H = z + 1.2
    W, L, wall = 5.6, 20, 5.6
    s.box(T(0, 14, H), (W * 2, L, wall), "#d8c9ab", var=.03)
    ridge = 12.6
    for side in (-1, 1):
        for i in range(8):
            y = 14 - L / 2 - .2 + i * (L + .4) / 7
            s.cyl(T(side * 7.0, y, H), .56, .46, wall - .2, 9, stone)
            s.cyl(T(side * 7.0, y, H), .8, .64, .4, 9, gold, "gold")
            s.cyl(T(side * 7.0, y, H + wall - .55), .5, .8, .5, 9, gold, "gold")
        s.box(T(side * 7.0, 14, H + wall - .1), (1.4, L + 2, .5), stone)
        # rafters are spears, the roof is shields
        rise = Vector((-side * 8.3, 0, ridge - wall))
        slope = math.degrees(math.atan2(ridge - wall, 8.3))
        base = Vector((side * 8.3, 0, H + wall - .1))
        q = [base + Vector((0, 14 - L / 2 - 1.4, 0)), base + Vector((0, 14 + L / 2 + 1.4, 0)),
             base + rise + Vector((0, 14 + L / 2 + 1.4, 0)), base + rise + Vector((0, 14 - L / 2 - 1.4, 0))]
        s.add([tuple(v) for v in q], [(0, 1, 2, 3) if side > 0 else (3, 2, 1, 0)], "#7c4a30", var=0)
        s.add([tuple(v - Vector((0, 0, .25))) for v in q], [(3, 2, 1, 0) if side > 0 else (0, 1, 2, 3)], dark, var=0)
        rows, cols = 7, 13
        for r in range(rows):
            for c in range(cols + (r % 2)):
                t = (r + .5) / rows
                y = 14 - L / 2 - .7 + (c + (0 if r % 2 else .5)) * (L + 1.4) / cols
                p = base + rise * t
                M = T(p.x, y, p.z + .16, ry=side * slope + (6 * side)) @ T(rz=s.rng.uniform(0, 90))
                c1, c2 = s.rng.choice([(gold, "#c98a2a"), (gold, "#f0c765"), ("#c98a2a", gold), (gold, "#a5301f")])
                s.shield(M, .98, c1, c2, "gold", "#8f6420", "#f3d98a")
        for i in range(8):
            y = 14 - L / 2 - 1.2 + i * (L + 2.4) / 7
            a = base + Vector((side * .5, y, -.1)) + Vector((0, 0, 0))
            b = base + rise + Vector((-side * 1.2, y, .95))
            s.tube([a, b], .07, 4, dark)
            d = (b - a).normalized()
            s.tube([b, b + d * .5, b + d * 1.5], [.06, .24, .01], 4, "#dfe3e4", "gold")
    for sy, face in ((14 - L / 2 - .2, -1), (14 + L / 2 + .2, 1)):
        poly = [(-7.6, H + wall), (7.6, H + wall), (0, H + ridge - .3)]
        s.slab(T(0, sy, 0), poly, .5, "#d8c9ab")
        s.slab(T(0, sy + face * .3, 0), [(-5, H + wall + .5), (5, H + wall + .5), (0, H + ridge - 1.7)], .14, "#a5301f")
        for k in range(-2, 3):
            s.box(T(k * 1.5, sy + face * .4, H + wall + .5), (.16, .1, 4.1 - abs(k) * 1.45), gold, "gold")
    fy = 14 - L / 2
    s.box(T(0, fy - .1, H), (3.4, .4, 4.5), dark)
    for k in (-1, 1):
        s.box(T(k * .82, fy - .34, H), (1.45, .16, 4.2), "#7c4a30")
        s.shield(T(k * .82, fy - .5, H + 2.3, rx=90), .56, gold, "#f0c765", "gold", "#8f6420")
        s.brazier(k * 4.3, fy - 3.9, 2.0, 1.3, "#b98a34", dz=0)
        # the wolf and the eagle that watch the door
        s.box(T(k * 5.2, -1.6, s.h(k * 5.2, -1.6) - .2), (1.8, 1.8, 2.2), stone, taper=.86)
    s.runes(T(0, fy - .36, H + 5.1), "ualhal", 1.0, gold, "gold")
    wz = s.h(-5.2, -1.6) + 2
    W1 = T(-5.2, -1.6, wz, rz=-90)
    s.ball(W1 @ T(-.2, 0, .75, ry=-28, s=(.95, .42, .5)), gold, 2, .05, "gold")
    s.ball(W1 @ T(.6, 0, 1.5, s=(.45, .34, .36)), gold, 1, 0, "gold")
    s.cyl(W1 @ T(.85, 0, 1.45, ry=90), .2, .1, .5, 6, gold, "gold")
    for k in (-1, 1):
        s.cyl(W1 @ T(.5, k * .18, 1.75), .1, 0, .35, 4, gold, "gold")
        s.tube([(.45, k * .22, .9), (.55, k * .24, 0)], [.17, .1], 5, gold, "gold", M=W1)
        s.tube([(-.7, k * .3, .5), (-.4, k * .32, 0)], [.26, .12], 5, gold, "gold", M=W1)
    E1 = T(5.2, -1.6, wz, rz=-90)
    s.ball(E1 @ T(0, 0, .95, ry=-62, s=(.85, .42, .42)), gold, 2, .04, "gold")
    s.ball(E1 @ T(.28, 0, 1.85, s=.3), gold, 1, 0, "gold")
    s.cyl(E1 @ T(.48, 0, 1.86, ry=112), .12, 0, .42, 5, "#f3d98a", "gold")
    for k in (-1, 1):
        s.add([(0, k * .3, 1.4), (-.1, k * 1.25, 2.5), (-.3, k * 1.6, 1.7), (-.35, k * 1.2, .8), (-.3, k * .4, .5)],
              [(0, 1, 2), (0, 2, 3), (0, 3, 4), (2, 1, 0), (3, 2, 0), (4, 3, 0)], gold, E1, "gold")

    # Glasir, the tree with golden leaves that stands before the doors
    for x, y, h in ((-12.5, -5.5, 8), (12, -8.5, 7), (-26, 15, 7.5), (-17, 23, 7), (17.5, 23, 8), (-24, -12, 6.5), (26, -10, 6)):
        s.tree(x, y, h, "#dfa234", "#ece3d2", 6)

    # Hlidskjalf: the seat from which every world can be seen ----------------
    z = s.h(23, 9)
    for i in range(3):
        s.cyl(T(23, 9, z + i * .45 - .2), 3.3 - i * .55, 3.1 - i * .55, .5, 9, mix(stone, "#ffffff", .1 * i))
    TH = T(23, 9, z + 1.1, rz=-58)
    s.box(TH, (2.5, 2.1, 1.25), stone)
    s.box(TH @ T(0, .85, 0), (2.7, .55, 5.6), stone, taper=(.62, .8))
    s.box(TH @ T(0, -.1, 1.25), (2.1, 1.5, .16), "#2f5a73")
    s.box(TH @ T(0, .55, 1.6), (1.5, .1, 2.7), "#2f5a73", taper=(.8, 1))
    for k in (-1, 1):
        s.box(TH @ T(k * 1.2, -.1, 1.25), (.42, 1.9, .75), stone)
        s.ball(TH @ T(k * 1.2, -1.05, 2.05, s=.34), gold, 1, 0, "gold")
        s.tube([(k * .9, .85, 5.4), (k * 1.5, .85, 6.2), (k * 1.25, .85, 7.1)], [.2, .16, .03], 5, gold, "gold", M=TH)
    s.shield(TH @ T(0, .52, 4.6, rx=90), .55, gold, "#f0c765", "gold", "#8f6420")
    s.spiral(23, 9, 196, 250, s.h(15, 7) + .1, z - .05)
    seat = TH @ Vector((0, -.1, 0))         # the throne is cut to his size
    s.folk("odin", seat.x, seat.y, 122, "throne", "a_odin", z=seat.z, block=False, s=2.75)
    for k in (-1, 1):                       # nobody walks through his shins
        p = TH @ Vector((k * .4, -1.5, 0))
        s.blocks.append((p.x, p.y, .6))
    s.relic("tracker", (23, 9, z + 4.1), (15.6, 4.0, z + 5.0))

    # The ravens' perch, one place empty: Huginn is out with the visitor ------------------------
    z = s.h(-20, 4)
    s.cyl(T(-20, 4, z - .1), 2.1, 1.9, .5, 8, stone)
    s.cyl(T(-20, 4, z + .3), .55, .42, 3.3, 8, stone)
    s.cyl(T(-20, 4, z + 3.5), .8, .7, .3, 8, gold, "gold")
    P = T(-20, 4, z + 3.7, rz=52)
    s.tube([(-1.75, 0, .9), (-1.2, 0, .55), (0, 0, .4), (1.2, 0, .55), (1.75, 0, .9)], [.05, .13, .16, .13, .05], 6, dark, M=P)
    B = P @ T(.85, 0, .6, rz=-90)                               # Muninn
    blk = "#1d222c"
    s.ball(B @ T(0, 0, .55, ry=-34, s=(.62, .3, .33)), blk, 2, .04)
    s.ball(B @ T(.44, 0, .98, s=.23), blk, 2)
    s.cyl(B @ T(.6, 0, .98, ry=98), .09, .01, .34, 5, "#3a3f47")
    s.slab(B @ T(-.75, 0, .1, rx=90, ry=0) @ T(rx=0), [(-.35, -.16), (.3, -.1), (.3, .1), (-.35, .16)], .06, blk)
    for k in (-1, 1):
        s.ball(B @ T(.6, k * .13, 1.04, s=.04), "#ffd27a", 1, 0, "glow")
        s.tube([(.02, k * .1, .3), (.05, k * .1, 0)], .035, 4, "#3a3f47", M=B)
    s.runes(T(-20, 4, z + 1.9, rz=52) @ T(0, -.52, 0), "hukin", .42, "#a5301f", vertical=True)
    s.relic("infashion", (-20, 4, z + 4.4), (-14.6, -.4, z + 4.9))

    # Bifrost: arrives at the southern gate -----------------------------------
    bands = ["#d9544a", "#e88f3f", "#f0cf58", "#7dc07a", "#4fa3bf", "#5a74c4", "#8f63b8"]
    n = 34
    for j, c in enumerate(bands):
        for i in range(n):
            def P2(t, w):
                y = -31.5 - 95 * t
                return Vector((26 * t * t * 1.4 + w, y, 1.3 + 30 * math.sin(t * 2.0) * .62))
            w0, w1 = -2.45 + j * .7, -2.45 + (j + 1) * .7
            a, b = i / n, (i + 1) / n
            q = [P2(a, w0), P2(a, w1), P2(b, w1), P2(b, w0)]
            s.add(q, [(0, 1, 2, 3), (3, 2, 1, 0)], c, None, "bifrost", .05)
    for k in (-1, 1):
        x = k * 4.1
        z = s.h(x, -30)
        s.box(T(x, -30, z - .3), (1.7, 1.7, 7.4), stone, taper=.8)
        s.box(T(x, -30, z + 7.0), (2.0, 2.0, .5), gold, "gold")
        s.brazier(x, -30, 1.0, 1.3, "#b98a34", dz=7.5)
        s.runes(T(x, -30.9, z + 3.6, rx=-4), "ask", 1.0, "#a5301f", vertical=True)

    # feast on the east lawn
    for i, (x, y) in enumerate(((11.6, 3.4), (11.6, 8.4), (11.6, 13.4))):
        s.table(s.at(x, y, 0, 90), 3.6, 1.0, feast=True)
        for k in (-1, 1):
            s.bench(s.at(x + k * 1.1, y, 0, 90), 3.2)
    s.barrel(s.at(13.6, 6.0), .5, 1.2, "#8a5a34")
    s.barrel(s.at(13.9, 11.0), .5, 1.2, "#8a5a34")
    s.campfire(13.2, 17.4, k=1.3)
    s.folk("drinker", 10.5, 4.2, -90, "drink", "a_drinker", block=False)
    s.folk("einherji", 12.7, 7.6, 90, "talk", block=False)
    s.folk("drinker", 10.5, 9.4, -90, "drink", block=False, s=.97)
    # training ground on the west lawn
    for x, y, r in ((-11.4, 4.4, 80), (-11.6, 14, 96)):
        s.weapon_rack(s.at(x, y, 0, r))
    for x, y in ((-13.4, 7.2), (-13.6, 11.2)):
        M = s.at(x, y, 0, -70)
        s.tube([(0, 0, -.2), (0, 0, 1.5)], .09, 6, "#5a3a2c", M=M)
        s.tube([(-.55, 0, 1.25), (.55, 0, 1.25)], .06, 5, "#5a3a2c", M=M)
        s.ball(M @ T(0, 0, 1.15, s=(.3, .22, .42)), "#d8b45c", 2, .2, var=.12)
        s.ball(M @ T(0, 0, 1.72, s=.18), "#d8b45c", 1, .1)
        s.shield(M @ T(-.5, -.12, 1.1, rx=90), .36, "#a5301f", "#e0a83a")
        s.blocks.append((x, y, .6))
    s.folk("einherji", -12.1, 7.8, 78, "hammer", block=False)
    s.folk("valkyrie", -10.8, 10.6, 60, "guard", "a_valkyrie")
    # guards of the bridge
    s.folk("valkyrie", -2.9, -27.4, 180, "guard", "a_gate")
    s.folk("einherji", 2.9, -27.4, 180, "guard")
    # banners up the way
    for i, y in enumerate((-24, -18.5, -13.6)):
        for k in (-1, 1):
            s.banner(k * 3.1, y, 5.2, 1.2, "#2f5a73" if i % 2 else "#a5301f", "#e0a83a", "ath"[i], rz=0 if k > 0 else 180)
    # Thor's chariot and the two goats that pull it
    C = s.at(10, -16.5, 0, 200)
    s.cart(C, None)
    s.shield(C @ T(-1.2, 0, 1.25, rx=0, ry=-90), .55, "#e0a83a", "#f0c765", "gold", "#8f6420")
    s.box(C @ T(.2, 0, .82), (.62, .44, .4), "#8a8d95", "gold")
    s.tube([(.2, 0, 1.2), (.2, 0, 1.75)], .06, 6, "#5a3a2c", M=C)
    s.folk("goat", 6.4, -17.0, 70, "graze", "a_goat", s=1.35)
    s.folk("goat", 6.0, -19.6, 110, "graze", s=1.3)
    # a pool that shows the sky
    s.lathe(s.at(-9.5, -15, -.1), [(2.5, 0), (2.5, .55), (2.15, .62), (2.05, .3)], 18, stone)
    s.cyl(s.at(-9.5, -15, .02), 2.1, 2.1, .36, 18, "#6fb6cf", "water")
    s.lathe(s.at(-9.5, -15, 0), [(.5, 0), (.3, .3), (.2, 1.5), (.75, 1.8), (.7, 1.8)], 12, stone)
    s.cyl(s.at(-9.5, -15, 1.7), .62, .62, .06, 12, "#6fb6cf", "water")
    for i in range(8):
        a = TAU * i / 8
        s.tube([s.at(-9.5, -15, 1.76) @ Vector((.7 * math.cos(a), .7 * math.sin(a), 0)), s.at(-9.5, -15, 1.5) @ Vector((1.15 * math.cos(a), 1.15 * math.sin(a), 0)), s.at(-9.5, -15, .35) @ Vector((1.4 * math.cos(a), 1.4 * math.sin(a), 0))], [.05, .045, .06], 4, "#d9eff6", "water")
    s.blocks.append((-9.5, -15, 2.8))
    # Idunn's orchard: the apples that keep the gods young
    for x, y in ((-27.5, 8.5), (-24, 11.4), (-29, 13.4)):
        s.tree(x, y, 4.3, "#8db04c", "#d9cfbd", 5, "#f0b52e")
    s.fence([(-31, 6), (-27.4, 5.2), (-24.6, 7.4)], c="#d9cfbd")
    for x, y in ((-25.4, 9.0), (-26.4, 10.4)):
        s.basket(s.at(x, y), "#b98a4a", "#f0b52e", .45)
    s.folk("harvester", -24.4, 8.2, -120, "talk", "a_idun")
    s.signpost(3.6, -21.6, [("ualhal", 88, "#ece3d2"), ("liþskialf", 40, "#d9cfbd")], 2.5)
    for a in range(0, 360, 60):             # lights round the crag's foot
        x, y = 23 + 9.6 * math.cos(math.radians(a + 20)), 9 + 9.6 * math.sin(math.radians(a + 20))
        if math.hypot(x, y) < 34 and a != 180:
            s.lantern(x, y, 2.5, "#d9cfbd", "#ffe08a")
    s.flock("dove", 0, 8, 19, 11, 15)
    s.flock("dove", -20, 4, 9, 5, 6)

    ok = lambda x, y: seg_dist(x, y, way)[0] > 3 and math.hypot(x - 23, y - 9) > 9.5 and abs(s.h(x, y) - s.h(x + .8, y)) < .4
    s.scatter(12, lambda x, y: s.tree(x, y, s.rng.uniform(3.5, 5.5), "#9fb35c", "#d9cfbd"), ok=lambda x, y: ok(x, y) and math.hypot(x, y - 11) > 17)
    s.scatter(70, lambda x, y: s.grass(x, y, s.rng.uniform(.35, .7), s.rng.choice(["#aebf6a", "#d8c367"])), ok=ok)
    lawn = lambda x, y: ok(x, y) and math.hypot(x, y - 13) > 15
    s.scatter(130, lambda x, y: s.flower(x, y, ("#f4efe0", "#f0c765", "#e9a0a8", "#9fb7e0")), ok=lawn)
    s.scatter(26, lambda x, y: s.bush(x, y, s.rng.uniform(.4, .75), s.rng.choice(["#8fae5a", "#a3b860"]), s.rng.choice([None, "#f0c765"])), ok=lawn)
    s.scatter(70, lambda x, y: s.pebble(x, y, "#cfc7b6"), ok=lawn)
    s.scatter(18, lambda x, y: s.rock(x, y, s.rng.uniform(.3, .9), "#cfc7b6"), ok=ok)
    for i in range(26):
        a = TAU * i / 26 + s.rng.uniform(-.1, .1)
        r = s.rng.uniform(38, 56)
        s.cloud(T(r * math.cos(a), r * math.sin(a), s.rng.uniform(-13, -5), rz=s.rng.uniform(0, 180), s=s.rng.uniform(3, 6.5)))

    s.spawn(0, -26, 0)
    s.bifrost_gate(7, -14, "#8c8272")
    s.cam = dict(eye=(-13, -44, 15), at=(2, 3, 6.5), lens=26, low="#fff0d2", high="#6fa9cf", sky=1.0, sun=((-.6, -.55, .6), "#ffe6b8", 3.4))
    return s
