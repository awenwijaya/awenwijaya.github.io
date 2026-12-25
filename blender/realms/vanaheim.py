"""Vanaheim: terraced harvest land, Freyr's press, Njord's harbour."""
from common import *
from props import wobble


def build():
    s = Stage("vanaheim", 37, 37)
    s.landing = [(-5, -39), (-5, -21)]
    WL = .1

    def height(x, y):
        r = math.hypot(x + 6, y - 13)
        z = 1.7 + 1.1 * fbm(x, y, .05)
        for rad in (22, 17.5, 13.2, 9.2, 5.4):                       # stepped terraces
            z += 1.55 * smooth(rad + .55, rad - .55, r + 2.2 * fbm(x, y, .07))
        d, t = seg_dist(x, y, [(3, 8), (9, 2), (12, -7), (20, -14), (40, -22)])
        w = lerp(1.0, 13, t ** 1.6)
        return lerp(-2.4, z, smooth(w * .6, w * 1.25 + .5, d))

    s.height = height
    s.flat(-14, -9, 5.4, 2.0)
    s.flat(2, -21, 4.5, 1.8)
    s.flat(-6, 13, 3.6)
    s.flat(-22, 3, 4.4)

    path = [(-3, -33), (-4, -22), (-9, -12), (-13, -2), (-12, 4)]

    def ground(p, n):
        r = math.hypot(p.x + 6, p.y - 13) + 2.2 * fbm(p.x, p.y, .07)
        if r < 22:
            band = int(r / 4.3)
            g = ["#8aa845", "#e0b445", "#a9b84a", "#e6bf55", "#7f9f45", "#c9b64c"][band % 6]
        else:
            g = mix("#7fa04a", "#a7b655", .5 + fbm(p.x, p.y, .08) * 1.7)
        g = mix("#b08e5e", g, smooth(.8, 1.7, seg_dist(p.x, p.y, path)[0]))
        g = mix("#d3b886", g, smooth(.25, 1.1, p.z))
        g = mix("#5e8478", g, smooth(-1.1, .2, p.z))
        return mix("#a5794f", g, smooth(.55, .82, n.z))

    s.terrain(ground, .86, "#8a6b50", "#4c423e", 22, water=WL, water_col="#3f9b93")

    def flora(x, y):
        r = math.hypot(x + 6, y - 13) + 2.2 * fbm(x, y, .07)
        if r < 22:
            g = ["#8fa85a", "#d6b65c", "#a9b560", "#dabd66", "#86a158", "#c6b862"][int(r / 4.3) % 6]
        else:
            g = mix("#84a05c", "#a9b468", .5 + fbm(x, y, .08) * 1.7)
        return g, smooth(1.0, 1.8, seg_dist(x, y, path)[0]) * smooth(.8, 1.4, s.h(x, y)) * (.65 + .5 * fbm(x + 13, y, .15)) * smooth(4, 6, math.hypot(x + 22, y - 3)) * smooth(2.6, 3.6, math.hypot(x + 14, y + 9))

    s.flora = flora

    # wheat on the golden terraces
    def wheat(x, y):
        M = s.at(x, y, -.05, s.rng.uniform(0, 360), rx=s.rng.uniform(-9, 9))
        for k in range(5):
            a, b = s.rng.uniform(-.45, .45), s.rng.uniform(-.45, .45)
            h = s.rng.uniform(.8, 1.15)
            s.add([(a - .05, b, 0), (a + .05, b, 0), (a + .1, b, h * .7), (a, b, h), (a - .1, b, h * .7)],
                  [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], s.rng.choice(["#ecc45c", "#e0b24a", "#f2d174"]), M, "grass", .14)

    def rr(x, y):
        return math.hypot(x + 6, y - 13) + 2.2 * fbm(x, y, .07)

    stair = [(-9.5, -9.5), (-6, 11)]
    clear = lambda x, y: s.h(x, y) > .8 and seg_dist(x, y, path)[0] > 1.7 and seg_dist(x, y, stair)[0] > 2.2
    flatg = lambda x, y: abs(s.h(x + .7, y) - s.h(x - .7, y)) < .35 and abs(s.h(x, y + .7) - s.h(x, y - .7)) < .35
    s.scatter(430, wheat, ok=lambda x, y: clear(x, y) and int(rr(x, y) / 4.3) in (1, 3) and rr(x, y) < 22 and flatg(x, y), tries=60)
    s.scatter(20, lambda x, y: s.tree(x, y, s.rng.uniform(3.6, 5.2), "#7d9c3c", "#6b4a34", 5, "#e8662f"),
              ok=lambda x, y: clear(x, y) and int(rr(x, y) / 4.3) in (0, 2, 4) and flatg(x, y), tries=60)
    s.scatter(16, lambda x, y: s.tree(x, y, s.rng.uniform(4.5, 7), s.rng.choice(["#9caf45", "#7d9c3c", "#c9a83f"])),
              ok=lambda x, y: clear(x, y) and rr(x, y) > 24)

    # Gullinbursti, the boar with golden bristles, on the crown of the hill
    z = s.h(-6, 13)
    s.cyl(T(-6, 13, z - .2), 2.7, 2.4, 1.0, 9, "#c9b28c")
    B = T(-6, 13, z + .8, rz=-115, s=1.35)
    s.ball(B @ T(0, 0, 1.35, s=(1.55, .74, .92)), "#d79a35", 2, .06, "gold")
    s.ball(B @ T(1.35, 0, 1.2, ry=14, s=(.78, .5, .56)), "#d79a35", 2, .04, "gold")
    s.cyl(B @ T(1.85, 0, 1.08, ry=100), .28, .2, .42, 7, "#b57b26", "gold")
    for k in (-1, 1):
        s.tube([(1.9, k * .22, .9), (2.2, k * .38, 1.05), (2.2, k * .4, 1.35)], [.08, .07, .01], 4, "#fff3d6", M=B)
        s.cyl(B @ T(1.05, k * .34, 1.55, rx=-k * 20), .16, 0, .42, 4, "#b57b26", "gold")
        for x in (-.85, .8):
            s.tube([(x, k * .42, 1.0), (x + .05, k * .42, 0)], [.26, .13], 6, "#b57b26", "gold", M=B)
    for i in range(15):
        u = i / 14
        x = lerp(1.35, -1.4, u)
        zc = 1.35 + .88 * math.sqrt(max(0, 1 - (x / 1.6) ** 2)) + (.12 if x > .8 else 0)
        s.cyl(B @ T(x, 0, zc - .1, ry=-34), .11, 0, .75, 4, "#ffe08a", "gold")

    # Freyr's press: barrels of pressed fruit --------------------------------
    z = s.h(-14, -9)
    big = T(-14, -8.2, z, rz=20)
    s.barrel(big, 1.55, 2.7, "#8a5a34")
    s.cyl(big @ T(0, 0, 2.62), 1.2, 1.2, .06, 10, "#e8662f")
    for k in (-1, 1):
        s.box(big @ T(k * 1.95, 0, 0), (.3, .34, 5.1), "#5b3f2b")
    s.box(big @ T(0, 0, 4.75), (4.7, .4, .4), "#5b3f2b")
    s.cyl(big @ T(0, 0, 2.9), .2, .2, 2.4, 7, "#6b4a34")
    s.cyl(big @ T(0, 0, 2.7), 1.1, 1.1, .28, 10, "#6b4a34")
    s.tube([(-1.5, 0, 5.35), (1.5, 0, 5.35)], .09, 5, "#6b4a34", M=big)
    s.cyl(big @ T(0, -1.55, .55, rx=90), .1, .1, .5, 6, "#6b4a34")
    s.box(big @ T(0, -2.05, .02), (.8, .6, .38), "#8a5a34")
    for (dx, dy, c) in ((-3.1, -1.2, "#e8662f"), (-2.5, -2.5, "#c33a2a"), (2.6, -2.1, "#e9b23a"), (3.4, -.9, "#7fae3f")):
        M = T(-14 + dx, -8.2 + dy, z)
        s.lathe(M, [(.42, 0), (.66, .45), (.6, .45)], 9, "#a57a45")
        for i in range(11):
            a = i * 2.4
            r = .13 * math.sqrt(i)
            s.ball(M @ T(r * math.cos(a), r * math.sin(a), .55 + .16 * (1 - r * 2), s=.19), c, 1, 0, var=.1)
    for i in range(3):
        s.lathe(T(-15.6 + i * .55, -11.8 + i * .2, z), [(.1, 0), (.16, .12), (.19, .5), (.16, .5)], 7, "#d9a04a", "gold")
    s.relic("jus", (-14, -9, z + 1.9), (-8.4, -17.4, z + 3.7))

    # Njord's harbour: a ship heavy with goods --------------------------------
    s.longship(T(14.5, -14.5, -.3, rz=-30, rx=2), 15, 3.4, "#7a5636", ("#efe3c4", "#2f7a78"), True, sc=("#2f7a78", "#efe3c4", "#e0a83a"))
    for i in range(12):
        t = i / 11
        x, y = lerp(5.5, 11.6, t), lerp(-18.3, -15.6, t)
        s.box(T(x, y, .85, rz=24 + s.rng.uniform(-3, 3)), (.62, 2.0, .1), "#a07c54", var=.14)
        if i % 3 == 1:
            for k in (-1, 1):
                s.tube([(x - k * .42, y + k * .9, -2), (x - k * .42, y + k * .9, 1.4)], .11, 5, "#6b4a34")
    z = s.h(2, -21)
    for i, (dx, dy, q, sc) in enumerate(((0, 0, 8, 1.15), (1.25, .15, -6, 1.0), (.55, .1, 20, .9), (-1.1, .8, 30, .85), (-.2, 1.25, 0, 1.0), (2.2, -.9, 45, .7))):
        s.crate(T(3.2 + dx, -20.5 + dy, z + (1.0 if i == 2 else 0), rz=q), sc, "#a57a4a")
    s.barrel(T(1.1, -21.8, z), .45, 1.1)
    s.barrel(T(.2, -21.3, z), .45, 1.1, "#8a5a34")
    # merchant's scales
    M = T(2.4, -22.8, z, rz=20)
    s.box(M, (1.7, .9, .8), "#8a5a34")
    s.tube([(0, 0, .8), (0, 0, 2.2)], .06, 5, "#e0a83a", "gold", M=M)
    s.tube([(-.85, 0, 1.95), (0, 0, 2.15), (.85, 0, 2.25)], .045, 5, "#e0a83a", "gold", M=M)
    for k, h in ((-1, 1.95), (1, 2.25)):
        s.lathe(M @ T(k * .85, 0, h - .75), [(.08, 0), (.32, .12), (.28, .12)], 8, "#e0a83a", "gold")
        for q in (-.26, .26):
            s.tube([(k * .85 + q, 0, h - .63), (k * .85, 0, h)], .012, 3, "#6b4a34", M=M)
    s.relic("baiko", (2.8, -21.4, z + 1.3), (-1.8, -25.4, z + 2.9))

    # the way up through the terraces
    s.climb(stair[0], stair[1], 2.4, "#c9b28c", "#a5794f")
    s.climb((-12, -3), (-12.4, 3), 2.2, "#c9b28c")
    for q in (path, stair):
        s.cobbles(q, 1.0, "#c2a981", chance=.5)
    # market on the road down to the harbour
    s.stall(s.at(-8.4, -22.6, 0, 96), "#2f7a78", "#efe3c4")
    s.stall(s.at(-1.0, -17.2, 0, -22), "#c9762a", "#efe3c4", ("#e9b23a", "#6b3a7a", "#7fae3f", "#c33a2a"))
    s.stall(s.at(5.6, -23.6, 0, 200), "#a5301f", "#efe3c4", ("#a9b0b3", "#8d9498", "#e8662f"))
    s.folk("merchant", -9.4, -22.6, -84, "talk", "v_merchant")
    s.folk("weaver", -1.4, -16.2, 160, "idle", "v_weaver")
    s.folk("fisher", 10.8, -16.9, -60, "fish", "v_fisher", z=.95)
    s.cart(s.at(-11.6, -15.6, 0, 64), "#e8662f")
    s.folk("horse", -9.4, -12.4, 60, "graze", s=1.0)
    s.sack(s.at(-6.8, -20.8))
    s.sack(s.at(-6.4, -21.4), "#b7a274")
    for x, y, f in ((-7.2, -24.6, "#e8662f"), (-2.6, -18.6, "#6b3a7a"), (.8, -18.4, "#e9b23a")):
        s.basket(s.at(x, y), fill=f)
    s.pot(s.at(-.2, -19.2), "#2f7a78", 1.3)
    s.pot(s.at(.3, -19.6), k=1.1)
    s.fish_rack(s.at(7.2, -25.2, 0, 20))
    s.rowboat(T(6.2, -14.2, .0, rz=52), "#a5794f")
    s.rowboat(T(19.6, -21, -.05, rz=-20), "#8a5a34")
    s.rope_coil(T(10.2, -15.4, .96))
    # vines on the lower slope, beehives above the press
    for i in range(4):
        s.trellis((-26.5 + i * 1.1, -12.8 + i * 2.1), (-19.4 + i * .6, -13.6 + i * 2.1))
    for i in range(3):
        s.skep(-19.6 + i * 1.3, -4.4 + i * .5)
    # harvest
    s.folk("harvester", -15.2, -1.0, 40, "reap", "v_harvester")
    s.folk("harvester", -18.2, 12.4, 150, "reap", s=.97)
    s.folk("farmer", -9.0, 3.2, 120, "rake", "v_farmer")
    s.folk("boar", -3.2, 9.6, 120, "graze", "v_boar", path=[(-3.2, 9.6), (-2.6, 12.6), (-4.4, 16), (-8.8, 15.4), (-9.0, 11.6)], speed=.9)
    # a watermill on the stream
    X, Y = 6.4, -.6
    s.longhouse(X, Y, 128, 5.4, 3.6, 2.1, "#b08a3f", "#8a6242", "#a5301f", RH=2.4, smoke=.6)
    W = T(9.1, 1.2, .75, rz=38)
    for y in (-.45, .45):
        s.tube([(1.75 * math.cos(a), y, 1.75 * math.sin(a)) for a in [TAU * i / 20 for i in range(21)]], .1, 5, "#6b4a34", caps=False, M=W)
    for i in range(12):
        a = TAU * i / 12
        s.box(W @ T(1.5 * math.cos(a), 0, 1.5 * math.sin(a), ry=-math.degrees(a)) @ T(0, 0, -.03), (.75, 1.0, .06), wobble(s.rng, "#8a6242", .2))
        if i % 2 == 0:
            for y in (-.45, .45):
                s.tube([(0, y, 0), (1.7 * math.cos(a), y, 1.7 * math.sin(a))], .06, 4, "#6b4a34", M=W)
    s.tube([(0, -1.8, 0), (0, .8, 0)], .16, 8, "#5b3f2b", M=W)
    s.signpost(-1.9, -25.2, [("niurþr", -20, "#a5794f"), ("fraiR", 120, "#8a6242")])
    s.lantern(-7.2, -26.4, 2.3)
    s.lantern(1.6, -15.2, 2.3)
    s.flock("gull", 14, -16, 11, 10, 13)
    s.flock("butterfly", -14, 4, 5.5, 14, 7)
    s.flock("butterfly", -2, -14, 3.2, 8, 5)

    s.longhouse(-22, 3, 62, 9.5, 4.6, 2, "#b08a3f", "#8a6242", "#2f7a78", RH=3.2)
    for x, y in ((-7, -18), (-16.5, .5), (8.2, -20.6)):
        s.brazier(x, y, 1.6, .9)
    s.fence([(-24, -14), (-20, -18), (-14, -19), (-10, -17)])
    for x, y in ((-28, -3), (16, 8), (19, 11)):
        s.hay(x, y, s.rng.uniform(.8, 1.05), "#dcb04a")
    s.scatter(80, lambda x, y: s.grass(x, y, s.rng.uniform(.45, .85), s.rng.choice(["#a7b84e", "#86a548", "#d4bb55"])), ok=lambda x, y: clear(x, y) and rr(x, y) > 22)
    s.scatter(170, lambda x, y: s.flower(x, y), ok=lambda x, y: clear(x, y) and rr(x, y) > 21)
    s.scatter(34, lambda x, y: s.bush(x, y, s.rng.uniform(.4, .8), s.rng.choice(["#7d9c3c", "#94ab48"]), s.rng.choice([None, "#e8662f", "#c33a2a"])), ok=lambda x, y: clear(x, y) and rr(x, y) > 22)
    s.scatter(40, lambda x, y: s.reeds(x, y), ok=lambda x, y: -.3 < s.h(x, y) < .4)
    s.scatter(110, lambda x, y: s.pebble(x, y, "#b39a7c"), ok=lambda x, y: s.h(x, y) > .1)
    s.scatter(14, lambda x, y: s.rock(x, y, s.rng.uniform(.3, .9), "#a08a72"), ok=lambda x, y: s.h(x, y) > -.4)

    s.spawn(-5, -29, 0)
    s.bifrost_gate(-12, -21.5, "#77756a")
    s.cam = dict(eye=(17, -45, 18), at=(-2, 1, 2.5), lens=27, low="#ffe2ae", high="#8ec0b4", sky=.95, sun=((.5, -.6, .55), "#ffd592", 3.8))
    return s

