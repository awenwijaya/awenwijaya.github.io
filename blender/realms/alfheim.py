"""Alfheim: the light-elves' glade, giant blossoms and a stone that reads marks with light."""
from common import *


def petal_flower(s, M, R, n, c0, c1, droop=.25, layers=2, m="leaf"):
    for L in range(layers):
        k = 1 - L * .32
        for i in range(n):
            a = TAU * (i + L * .5) / n
            A = M @ T(rz=math.degrees(a))
            up = .35 + L * .55
            pts = [(0, 0, 0), (R * .4 * k, R * .24 * k, R * .24 * up), (R * .86 * k, R * .25 * k, R * .4 * up),
                   (R * 1.1 * k, 0, R * (.36 * up - droop * (1 - L * .5)) + R * .1), (R * .86 * k, -R * .25 * k, R * .4 * up),
                   (R * .4 * k, -R * .24 * k, R * .24 * up), (R * .6 * k, 0, R * .2 * up)]
            fs = [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6)]
            for f in fs:
                c = mix(c0, c1, 0 if 0 in f else (1 if 3 in f else .6))
                s.add([pts[q] for q in f], [(0, 1, 2)[::-1], (0, 1, 2)], c, A, m, .06)


def shroom(s, x, y, h, c="#8fe3e0"):
    M = s.at(x, y, -.1, s.rng.uniform(0, 360), rx=s.rng.uniform(-9, 9))
    s.tube([(0, 0, 0), (h * .05, 0, h * .5), (0, 0, h)], [h * .09, h * .06, h * .05], 6, "#efe6f0", M=M)
    r = h * .42
    s.lathe(M @ T(0, 0, h * .88), [(r, 0), (r * .92, h * .12), (r * .55, h * .28), (r * .1, h * .34)], 9, mix(c, "#ffffff", .15), var=.06)
    s.cyl(M @ T(0, 0, h * .86), r * .5, r * .94, h * .025, 9, c, "glow")


def build():
    s = Stage("alfheim", 36, 41)
    s.landing = [(0, -38), (0, -20)]
    WL = -.1

    def height(x, y):
        z = 1.6 + 2.2 * fbm(x, y, .045) + 3.2 * smooth(20, 36, math.hypot(x, y - 2) * (1 if y > -8 else .5))
        d = math.hypot((x - 2) / 1.35, y - 3)
        return lerp(-1.9, z, smooth(5.6, 9.4, d + 2 * fbm(x, y, .1)))

    s.height = height
    s.flat(-16, 13, 5.2, 2.7)
    s.flat(17, 10, 6.2, 2.6)

    path = [(0, -32), (-2, -20), (-8, -9), (-14, 0), (-17, 7)]
    path2 = [(-2, -20), (8, -13), (15, -3), (17, 3)]

    def ground(p, n):
        g = mix("#7fb79a", "#a9c98e", .5 + fbm(p.x, p.y, .08) * 1.8)
        g = mix(g, "#c9b7d8", smooth(.05, .4, fbm(p.x + 30, p.y, .1)))
        d = min(seg_dist(p.x, p.y, path)[0], seg_dist(p.x, p.y, path2)[0])
        g = mix("#efe6e0", g, smooth(.6, 1.5, d))
        g = mix("#e8d9d6", g, smooth(.0, .8, p.z))
        g = mix("#6f9fae", g, smooth(-1.2, 0, p.z))
        return mix("#b9a9c4", g, smooth(.6, .85, n.z))

    s.terrain(ground, .86, "#a796b8", "#5c5680", 22, water=WL, water_col="#7fc4cf")

    def flora(x, y):
        g = mix("#86c4a2", "#b4d596", .5 + fbm(x, y, .08) * 1.8)
        g = mix(g, "#d6bfe6", smooth(.05, .4, fbm(x + 30, y, .1)))
        d = min(seg_dist(x, y, path)[0], seg_dist(x, y, path2)[0])
        return g, smooth(.9, 1.7, d) * smooth(.5, 1.2, s.h(x, y)) * (.65 + .5 * fbm(x, y + 50, .15))

    s.flora = flora

    # a white bridge over the pond, and lily pads
    s.bridge((-9.4, 1.6, s.h(-9.4, 1.6) + .08), (13.0, 3.6, s.h(13.0, 3.6) + .08), 2.2, 1.7, "#f1e8ec")
    for i in range(9):
        t = (i + .5) / 9
        p = Vector((lerp(-9.4, 13, t), lerp(1.6, 3.6, t), lerp(s.h(-9.4, 1.6), s.h(13, 3.6), t) + 1.7 * math.sin(math.pi * t)))
        for k in (-1, 1):
            s.ball(T(p.x - k * .09, p.y + k * 1.05, p.z + 1.02, s=(.1, .1, .13)), ["#ffe7a0", "#f3a9d4", "#8fe3e0"][i % 3], 1, 0, "glow")
    for i in range(22):
        a, r = s.rng.uniform(0, TAU), s.rng.uniform(1.5, 5.4)
        x, y = 2 + 1.3 * r * math.cos(a), 3 + r * math.sin(a)
        n, q = 9, s.rng.uniform(.4, .8)
        s.add([(0, 0, 0)] + [(q * math.cos(TAU * k / 10), q * math.sin(TAU * k / 10), .03) for k in range(n)],
              [(0, k + 1, k + 2) for k in range(n - 1)], "#5fa57f", T(x, y, WL + .04, rz=s.rng.uniform(0, 360)), "leaf")
        if i % 4 == 0:
            petal_flower(s, T(x, y, WL + .1), .5, 6, "#fff3f6", "#f3a9c4")

    # tall pale trees with blossom crowns
    def pale(x, y, h=None):
        s.tree(x, y, h or s.rng.uniform(6, 10.5), s.rng.choice(["#f0b9cd", "#e6a3c4", "#f6d6dc", "#cfb2e6"]), "#f1ebec", 6, spread=.4)

    clear = lambda x, y: s.h(x, y) > .7 and min(seg_dist(x, y, path)[0], seg_dist(x, y, path2)[0]) > 2
    s.scatter(27, pale, ok=lambda x, y: clear(x, y) and math.hypot(x, y) > 14 and not (abs(x) < 9 and y < -14), rmax=33)

    # flowers taller than houses
    def giant(x, y, h, c0, c1, R):
        z = s.h(x, y)
        a = s.rng.uniform(0, TAU)
        b = Vector((math.cos(a), math.sin(a), 0)) * h * .16
        P = catmull([Vector((x, y, z - .3)), Vector((x, y, z + h * .45)) + b, Vector((x, y, z + h * .85)) + b * .7, Vector((x, y, z + h)) - b * .3], 4)
        s.tube(P, [h * .032, h * .02], 6, "#6fa77d")
        for k in (4, 7):
            q = P[k]
            t = s.rng.uniform(0, 360)
            s.add([(0, 0, 0), (h * .12, h * .06, h * .07), (h * .3, 0, h * .03), (h * .12, -h * .06, h * .07)],
                  [(0, 1, 2, 3)[::-1], (0, 1, 2, 3)], "#7dbb86", T(*q, rz=t), "leaf")
        M = T(*P[-1], rz=math.degrees(a), ry=-24)
        petal_flower(s, M, R, 7, c0, c1)
        s.ball(M @ T(0, 0, R * .16, s=(R * .2, R * .2, R * .16)), "#ffe7a0", 1, 0, "glow")

    for x, y, h, R, c in ((-24, 4, 10, 2.7, 0), (-9, 21, 11, 3, 1), (8, 20, 9, 2.5, 2), (26, -2, 9, 2.6, 1), (22, -14, 7, 2.1, 0), (-22, -12, 7.5, 2.2, 2), (-26, 20, 8, 2.3, 1)):
        c0, c1 = [("#fff2f4", "#ee7fa6"), ("#fffaf0", "#b48be0"), ("#fff4e0", "#f2a05e")][c]
        giant(x, y, h, c0, c1, R)

    # Kalani: the open blossom on its mound, gift bouquets around it ---------
    z = s.h(-16, 13)
    M = T(-16, 13, z + .5, rz=10)
    s.cyl(T(-16, 13, z - .2), 2.6, 1.9, .9, 10, "#a9c98e")
    petal_flower(s, M @ T(0, 0, .2), 3.1, 9, "#fff6f2", "#ee8fae", .12, 3)
    s.ball(M @ T(0, 0, .85, s=(.62, .62, .5)), "#ffe7a0", 2, .1, "glow")
    for i in range(10):
        a = TAU * i / 10
        s.tube([(.3 * math.cos(a), .3 * math.sin(a), .9), (.75 * math.cos(a), .75 * math.sin(a), 1.75)], .03, 3, "#fff3c0", M=M)
        s.ball(M @ T(.78 * math.cos(a), .78 * math.sin(a), 1.8, s=.1), "#ffdf80", 1, 0, "glow")
    for i, (dx, dy) in enumerate(((3.9, -2.6), (4.6, -.6), (-3.2, -3.6), (1.2, -4.6))):
        B = T(-16 + dx, 13 + dy, s.h(-16 + dx, 13 + dy), rz=i * 50, rx=6)
        s.cyl(B, .22, .62, 1.15, 7, ["#f4efe6", "#d9b7c6", "#e8d6b0", "#cfe0d2"][i], var=.03)
        s.cyl(B @ T(0, 0, .4), .4, .42, .12, 7, "#a5301f")
        for k in range(9):
            a, r = k * 2.4, .2 * math.sqrt(k)
            s.ball(B @ T(r * math.cos(a), r * math.sin(a), 1.28 + .2 * (1 - r), s=.2),
                   ["#ee7fa6", "#fff2f4", "#d94f6e", "#f2c1a0"][(k + i) % 4], 1, .1, "leaf")
    s.relic("kalani", (-16, 13, z + 1.6), (-12, 5.6, z + 4.4))

    # The reading-stone: a prism whose beam sweeps a row of bar-cut menhirs --
    z = s.h(17, 10)
    bars = [.32, .16, .5, .16, .16, .34, .5, .16, .32, .16, .5, .32, .16, .16, .5]
    gaps = [.2, .34, .18, .2, .34, .2, .18, .34, .2, .2, .18, .34, .2, .2]
    tot = sum(bars) + sum(gaps)
    M = T(17, 12.2, z - .15, rz=-14)
    x = -tot / 2
    for i, w in enumerate(bars):
        hh = 3.6 if i in (0, 1, len(bars) - 1, len(bars) - 2) else 3.1
        s.box(M @ T(x + w / 2, 0, .5 if hh < 3.5 else .15), (w, .42, hh - (.35 if hh < 3.5 else 0)), "#3d3a5e", var=.05)
        x += w + (gaps[i] if i < len(gaps) else 0)
    s.box(M @ T(0, 0, 0), (tot + 1.1, 1.3, .35), "#efe6ea")
    s.box(M @ T(0, .3, .35), (tot + .7, .16, 3.6), "#f6eff2")
    s.box(M @ T(0, -.26, 1.95), (tot + .3, .03, .07), "#ff6b6b", "glow")
    P = M @ T(0, -4.4, 0)
    s.cyl(P, 1.0, .8, .5, 8, "#efe6ea")
    s.crystal(P @ T(0, 0, .55), .5, 2.3, "#bdeef0", "ice", 6, .35)
    s.crystal(P @ T(.5, .1, .4, ry=22), .24, 1.2, "#d7c2f2", "ice")
    s.crystal(P @ T(-.45, -.1, .4, ry=-24), .22, 1.0, "#f3c3d8", "ice")
    A, B1, B2 = P @ Vector((0, .3, 1.95)), M @ Vector((-tot / 2, -.3, 1.98)), M @ Vector((tot / 2, -.3, 1.98))
    s.add([A, B1, B2], [(0, 1, 2), (2, 1, 0)], "#ff8f8a", None, "beam", 0)
    s.relic("infoproduk", (17, 11, z + 2.0), (20.6, 3.9, z + 2.2))

    # arches of living wood
    for (x, y, rz, w, h) in ((-1.4, -22.5, 4, 5.4, 6), (-10.5, -5.6, 40, 4.6, 5), (12, -8.8, -46, 4.6, 5)):
        zz = s.h(x, y)
        M = T(x, y, zz, rz=rz)
        for k in (-1, 1):
            P = catmull([(k * w / 2, 0, -.5), (k * w * .52, .1, h * .5), (k * w * .3, 0, h * .9), (-k * w * .06, 0, h * 1.02), (-k * w * .16, 0, h * .86)], 5)
            s.tube(P, [.3, .2, .05], 6, "#f1ebec", M=M)
        for i in range(9):
            t = math.pi * (i + .5) / 9
            k = s.rng.uniform(.3, .5)
            c = s.rng.choice(["#f0b9cd", "#f6d6dc", "#cfb2e6"])
            s.crown(M @ T(w * .47 * math.cos(t), 0, h * (.45 + .55 * math.sin(t)), s=(k, k, k)), c, c, 1, .15)
        s.ball(M @ T(0, 0, h * .78, s=.17), "#ffe7a0", 1, 0, "glow")
        s.tube([(0, 0, h * .8), (0, 0, h * 1.0)], .02, 3, "#d8c9d0", M=M)

    # a filigree pavilion on the far shore
    px, py = 3.6, 14.6
    pz = s.h(px, py)
    PV = T(px, py, pz)
    for i, (r, h) in enumerate(((3.5, .2), (3.1, .4))):
        s.cyl(PV @ T(0, 0, -.3), r, r - .1, h + .3, 16, "#f6eff2")
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        c, d = math.cos(a), math.sin(a)
        s.tube(catmull([(2.7 * c, 2.7 * d, .3), (2.62 * c, 2.62 * d, 1.8), (2.75 * c, 2.75 * d, 3.1), (2.2 * c, 2.2 * d, 4.3), (.9 * c, .9 * d, 5.2), (0, 0, 5.7)], 3), [.13, .08, .1, .08, .05, .05], 6, "#f6eff2", M=PV)
        q = TAU * (i + 1) / 8 + TAU / 16
        for h, r in ((3.1, 2.75), (4.3, 2.2)):
            s.tube(catmull([(r * c, r * d, h), (r * .97 * math.cos((a + q) / 2), r * .97 * math.sin((a + q) / 2), h + .32), (r * math.cos(q), r * math.sin(q), h)], 3), .045, 5, "#e3c98a", "gold", M=PV)
        s.blocks.append((px + 2.7 * c, py + 2.7 * d, .4))
        petal_flower(s, PV @ T(2.75 * c, 2.75 * d, 3.2, rz=math.degrees(a)), .42, 6, "#fff6f2", ["#ee8fae", "#b48be0"][i % 2], layers=1)
    s.ball(PV @ T(0, 0, 4.2, s=(.34, .34, .46)), "#ffe7a0", 2, 0, "glow")
    s.tube([(0, 0, 4.6), (0, 0, 5.7)], .02, 3, "#e3c98a", "gold", M=PV)
    s.tube([(0, 0, 5.7), (0, 0, 6.9)], [.09, .01], 6, "#e3c98a", "gold", M=PV)

    # houses grown from mushrooms
    def home(x, y, h, cap, rz):
        M = s.at(x, y, -.2, rz)
        s.lathe(M, [(h * .36, 0), (h * .31, h * .2), (h * .27, h * .5), (h * .3, h * .62)], 14, lambda p, n: mix("#f3e8e2", "#dccbd2", .5 + noise.noise(p * 1.3)))
        s.lathe(M @ T(0, 0, h * .56), [(h * .3, 0), (h * .62, -h * .03), (h * .6, h * .08), (h * .44, h * .27), (h * .2, h * .4), (h * .03, h * .44)], 16, cap, var=.05)
        s.cyl(M @ T(0, 0, h * .535), h * .3, h * .57, h * .02, 16, "#ffe0ea")
        for i in range(9):
            a, u = i * 2.4, .2 + .5 * ((i * .37) % 1)
            s.ball(M @ T(h * .6 * u * math.cos(a), h * .6 * u * math.sin(a), h * (.99 - u * u * .42), s=(h * .06, h * .06, h * .02)), "#fff6f2", 1, 0, "matte+")
        s.slab(M @ T(0, -h * .335, .2, rx=-6), [(-h * .09, 0), (h * .09, 0), (h * .09, h * .2), (0, h * .27), (-h * .09, h * .2)], .12, "#8a6a8f")
        s.ball(M @ T(h * .05, -h * .37, .2 + h * .1, s=h * .014), "#e3c98a", 1, 0, "gold+")
        for a in (-52, 52, 180):
            W = M @ T(rz=a)
            s.cyl(W @ T(0, -h * .275, h * .4, rx=90), h * .055, h * .055, .1, 10, "#ffdf90", "glow")
            s.tube([(h * .06 * math.cos(q), -h * .29, h * .4 + h * .06 * math.sin(q)) for q in [TAU * k / 10 for k in range(11)]], .03, 4, "#8a6a8f", "matte+", caps=False, M=W)
        s.lantern(x + h * .5 * math.cos(math.radians(rz - 50)), y + h * .5 * math.sin(math.radians(rz - 50)), 1.7, "#d8c9d0", "#ffdf90", .8)
        s.meta["smoke"].append([x + .2, y, s.h(x, y) + h * .98, .5])
        for k in range(5):
            for q in range(5):
                a = TAU * q / 5
                s.blocks.append((x + h * .07 * k * math.cos(a), y + h * .07 * k * math.sin(a), .7))

    home(-23.4, -3.4, 5.4, "#e58aa8", 62)
    home(-27.4, 1.6, 4.2, "#b48be0", 80)
    home(24.6, 3.4, 5.0, "#8fcfd8", -70)
    home(9.6, -17.6, 3.6, "#f2b06e", -20)

    # lights strung from tree to tree
    lamp = ("#ffe7a0", "#f3a9d4", "#8fe3e0")
    for (x0, y0), (x1, y1), h0, h1 in (((-4.6, -21.6), (-7.6, -14.5), 4.2, 3.6), ((-7.6, -14.5), (-12.6, -7.4), 3.6, 4.0), ((2.6, -20.4), (8.2, -14.8), 4.2, 3.6), ((8.2, -14.8), (13.6, -7.6), 3.6, 4.0)):
        for x, y, h in ((x0, y0, h0), (x1, y1, h1)):
            s.tube([(x, y, s.h(x, y) - .2), (x, y, s.h(x, y) + h)], [.07, .045], 6, "#f1ebec")
            s.blocks.append((x, y, .4))
        s.festoon((x0, y0, s.h(x0, y0) + h0), (x1, y1, s.h(x1, y1) + h1), lamp, 9, .9)

    # those who live in the light
    s.folk("elf", -11.6, 9.6, 150, "idle", "l_elf")
    s.folk("elfa", 3.0, 13.6, 200, "dance", "l_dancer")
    s.folk("elfa", 4.9, 15.2, 40, "dance", s=.97)
    s.folk("elf", 12.4, 5.4, 160, "guard", "l_reader")
    s.folk("elfa", -6.6, -16.6, path=[(-5.2, -15.4), (-9.6, -8.2), (-13.6, -1.6), (-9.6, -8.2)], say="l_child", s=.8, speed=1.3)
    for x, y in ((-20, -14), (20, -6), (24, 20)):
        s.folk("deer", x, y, s.rng.uniform(0, 360), "graze", "l_deer" if x == 20 else None, path=[(x, y), (x + 3, y + 2), (x + 1, y + 5), (x - 3, y + 3)], speed=1.0)
    for x, y, z in ((-16, 13, 4), (17, 6, 3.6), (0, -16, 3.4), (3, 8, 3)):
        s.flock("butterfly", x, y, s.h(x, y) + z - 1.5, 11, 5)
    s.flock("dove", 0, 0, 14, 8, 16)
    for q in (path, path2):
        s.cobbles(q, 1.0, "#e9dde0", chance=.7)
    s.scatter(26, lambda x, y: s.bush(x, y, s.rng.uniform(.4, .8), s.rng.choice(["#8ac0a0", "#c5a5d8", "#a9cf96"]), s.rng.choice([None, "#ee7fa6", "#fff2f4"])), ok=clear)
    s.scatter(60, lambda x, y: s.fern(x, y, s.rng.uniform(.7, 1.3), s.rng.choice(["#7fbf9a", "#a5cf9c"])), ok=clear)
    s.scatter(26, lambda x, y: s.mushrooms(x, y, s.rng.choice(["#8fe3e0", "#f3a9d4", "#ffe08a"]), 1.3, True), ok=clear)
    s.scatter(70, lambda x, y: s.pebble(x, y, "#d9ccd6"), ok=lambda x, y: s.h(x, y) > 0)
    s.scatter(26, lambda x, y: s.reeds(x, y, .9, c="#8fc0a8"), ok=lambda x, y: -.5 < s.h(x, y) < .15)
    s.scatter(30, lambda x, y: shroom(s, x, y, s.rng.uniform(.6, 2.6), s.rng.choice(["#8fe3e0", "#f3a9d4", "#ffe08a"])), ok=clear)
    s.scatter(80, lambda x, y: s.grass(x, y, s.rng.uniform(.5, 1.0), s.rng.choice(["#9ccfa8", "#c6d99a", "#cbb6dc"])), ok=clear)
    s.scatter(230, lambda x, y: s.flower(x, y, ("#fff2f4", "#ee7fa6", "#b48be0", "#ffe08a")), ok=clear)
    s.scatter(12, lambda x, y: s.crystal(s.at(x, y, -.2, s.rng.uniform(0, 360), rx=s.rng.uniform(-20, 20)), s.rng.uniform(.2, .45), s.rng.uniform(1, 2.6), s.rng.choice(["#bdeef0", "#d7c2f2"])), ok=clear)

    s.spawn(0, -28, 0)
    s.bifrost_gate(4.5, -22, "#8a8698")
    s.cam = dict(eye=(-3, -44, 15), at=(0, 3, 3.5), lens=27, low="#ffe4dc", high="#a9b7e6", sky=1.0, sun=((.35, .55, .5), "#ffe3c4", 3.4))
    return s
