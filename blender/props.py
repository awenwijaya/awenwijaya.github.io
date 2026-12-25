"""Things people made, grew and left lying about. Mixed into Stage at the end of common.py.

Material keys ending in "+" are fine detail: they are left out of the little islands on the world tree.
"""
from common import *

WOOD, DARK, IRON, ROPE, STRAW, BONE = "#7a5a3e", "#4a3526", "#4b4e55", "#b39a6c", "#d8b45c", "#ddd6c2"


def wobble(rng, c, k=.12):
    return mix(c, "#000000" if rng.random() < .5 else "#ffffff", rng.uniform(0, k))


class Props:
    # ------------------------------------------------------------------ plants
    def flower(s, x, y, cs=("#e8662f", "#f2d15c", "#f4efe0", "#c33a6a")):
        c = s.rng.choice(cs)
        M = s.at(x, y, 0, s.rng.uniform(0, 360), s.rng.uniform(.6, 1.1))
        for _ in range(s.rng.randint(1, 3)):
            q = Vector((s.rng.uniform(-.18, .18), s.rng.uniform(-.18, .18), s.rng.uniform(.3, .55)))
            s.tube([(q.x * .4, q.y * .4, 0), q], .012, 3, "#5f8038", "grass", M=M)
            H = M @ T(*q, rx=s.rng.uniform(-25, 25), ry=s.rng.uniform(-25, 25))
            for i in range(5):
                a = TAU * i / 5
                s.add([(0, 0, 0), (.1 * math.cos(a - .42), .1 * math.sin(a - .42), .035), (.13 * math.cos(a), .13 * math.sin(a), .02), (.1 * math.cos(a + .42), .1 * math.sin(a + .42), .035)],
                      [(0, 1, 2, 3), (3, 2, 1, 0)], c, H, "grass", .08)
            s.ball(H @ T(0, 0, .02, s=.035), "#f3cf5a", 1, 0, "grass")

    def fern(s, x, y, k=1.0, c="#5f8a4a"):
        M = s.at(x, y, -.02, s.rng.uniform(0, 360), k)
        for i in range(7):
            a = TAU * i / 7 + s.rng.uniform(-.2, .2)
            L = s.rng.uniform(.55, .85)
            R = M @ T(rz=math.degrees(a))
            P = [(L * t, 0, .5 * L * math.sin(t * 2.3)) for t in (0, .3, .6, 1)]
            for (x0, _, z0), (x1, _, z1), w0, w1 in zip(P, P[1:], (.03, .13, .1), (.13, .1, 0)):
                s.add([(x0, -w0, z0 - .02), (x0, 0, z0), (x1, 0, z1), (x1, -w1, z1 - .02)], [(0, 1, 2, 3), (3, 2, 1, 0)], c, R, "grass", .12)
                s.add([(x0, 0, z0), (x0, w0, z0 - .02), (x1, w1, z1 - .02), (x1, 0, z1)], [(0, 1, 2, 3), (3, 2, 1, 0)], c, R, "grass", .12)

    def bush(s, x, y, r=.7, c="#55793a", berry=None):
        s.blocks.append((x, y, r * .7))
        top, low = mix(c, "#ffffff", .13), mix(c, "#101a10", .45)
        for i in range(5):
            a, d = TAU * i / 4, 0 if i == 4 else r * .55
            k = r * s.rng.uniform(.5, .72) * (1.2 if i == 4 else 1)
            B = s.at(x + d * math.cos(a), y + d * math.sin(a), k * .5, a * 40, (k, k, k * .85))
            s.crown(B, lambda p, n: mix(low, top, smooth(-.6, .9, n.z)), c, 2 if i == 4 else 1, .22)
            if berry:
                for _ in range(4):
                    v = Vector((s.rng.uniform(-1, 1), s.rng.uniform(-1, 1), s.rng.uniform(-.1, .9))).normalized()
                    s.ball(B @ T(*(v * 1.0), s=.11), berry, 1, 0, "matte+")

    def reeds(s, x, y, k=1.0, z=None, c="#8a9a50"):
        for _ in range(8):
            a, b, h = s.rng.uniform(-.35, .35), s.rng.uniform(-.35, .35), s.rng.uniform(.9, 1.7) * k
            M = T(x + a, y + b, s.h(x + a, y + b) - .05 if z is None else z, rx=s.rng.uniform(-9, 9), ry=s.rng.uniform(-9, 9), rz=s.rng.uniform(0, 360))
            s.add([(-.025, 0, 0), (.025, 0, 0), (.02, .02, h * .7), (0, .05, h), (-.02, .02, h * .7)], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], c, M, "grass", .15)
            if s.rng.random() < .35:
                s.cyl(M @ T(0, .02, h * .82), .04, .035, .2, 5, "#6b4326", "grass")

    def mushrooms(s, x, y, c="#c0432e", k=1.0, glow=False):
        for _ in range(s.rng.randint(2, 4)):
            h = s.rng.uniform(.14, .34) * k
            M = s.at(x + s.rng.uniform(-.3, .3) * k, y + s.rng.uniform(-.3, .3) * k, -.02, 0, rx=s.rng.uniform(-10, 10))
            s.cyl(M, h * .2, h * .14, h, 6, "#e9dfcc", "matte+")
            s.lathe(M @ T(0, 0, h * .85), [(h * .52, 0), (h * .46, h * .2), (h * .24, h * .38), (h * .04, h * .42)], 9, c, "matte+")
            if glow:
                s.cyl(M @ T(0, 0, h * .82), h * .3, h * .5, h * .04, 9, mix(c, "#ffffff", .35), "glow+")

    def stump(s, x, y, r=.4, c=WOOD):
        M = s.at(x, y, -.1, s.rng.uniform(0, 360))
        s.lathe(M, [(r * 1.45, 0), (r * 1.1, .16), (r, .5), (r * .98, .52)], 10, mix(c, "#000000", .25), var=.12)
        s.cyl(M @ T(0, 0, .52), r * .9, r * .88, .03, 10, mix(c, "#f0d9a8", .55))
        s.blocks.append((x, y, r + .15))

    def log(s, x, y, L=2.4, r=.22, rz=0, c=WOOD, dz=None):
        M = s.at(x, y, r * .8 if dz is None else dz, rz, ry=90)
        s.cyl(M @ T(0, 0, -L / 2), r, r * .92, L, 9, lambda p, n: mix(c, "#000000", .3 + .2 * noise.noise(p * 3)))
        for k in (-L / 2 - .01, L / 2):
            s.cyl(M @ T(0, 0, k), r * .86, r * .86, .02, 9, mix(c, "#f0d9a8", .55), "matte+")
        s.cyl(M @ T(r * .5, 0, L * .2, ry=60), r * .3, r * .2, r * 1.4, 5, mix(c, "#000000", .3), "matte+")

    def pebble(s, x, y, c="#8b8f8c", r=None):
        r = r or s.rng.uniform(.05, .16)
        s.ball(s.at(x, y, r * .2, s.rng.uniform(0, 360), (r * 1.2, r, r * .6)), wobble(s.rng, c), 1, .25, "matte+")

    def cobbles(s, path, w=1.1, c="#a59c8a", every=.62, chance=.75):
        """Worn flat stones along a path."""
        P = catmull([(x, y, 0) for x, y in path], 8)
        for a, b in zip(P, P[1:]):
            d = b - a
            L = d.length
            if L < 1e-4:
                continue
            nn = Vector((-d.y, d.x, 0)) / L
            for i in range(max(1, int(L / every))):
                for _ in range(max(1, int(w * 2.1))):
                    if s.rng.random() > chance:
                        continue
                    q = a.lerp(b, (i + s.rng.random()) / max(1, int(L / every))) + nn * s.rng.uniform(-w, w)
                    r = s.rng.uniform(.14, .33)
                    n = s.rng.randint(5, 7)
                    s.cyl(s.at(q.x, q.y, -.05, s.rng.uniform(0, 360), (1, s.rng.uniform(.65, 1), 1), rx=s.rng.uniform(-4, 4), ry=s.rng.uniform(-4, 4)), r, r * .84, s.rng.uniform(.08, .12), n, wobble(s.rng, c, .2), "matte+", .06)

    # ------------------------------------------------------------ carrying things
    def basket(s, M, c="#a57a45", fill=None, r=.4):
        s.lathe(M, [(r * .72, 0), (r, r * .8), (r * 1.08, r * .84), (r * .98, r * .9), (r * .85, r * .6)], 12, c, "matte+", .12)
        for z in (.25, .55):
            s.lathe(M, [(r * (.75 + z * .28), r * z), (r * (.8 + z * .28), r * (z + .06)), (r * (.75 + z * .28), r * (z + .12))], 12, mix(c, "#000000", .25), "matte+")
        if fill:
            for i in range(12):
                a, q = i * 2.4, r * .25 * math.sqrt(i)
                s.ball(M @ T(q * math.cos(a), q * math.sin(a), r * (.86 + .3 * (1 - q / r)), s=r * .3), wobble(s.rng, fill, .2), 1, .04, "matte+", .1)

    def sack(s, M, c="#c9b58a", k=1.0):
        s.lathe(M @ T(0, 0, 0, s=k), [(.26, 0), (.34, .12), (.33, .34), (.2, .52), (.1, .58), (.15, .68), (.06, .7)], 9, c, "matte+", .08)
        s.lathe(M @ T(0, 0, .55 * k, s=k), [(.11, 0), (.13, .03), (.11, .06)], 8, ROPE, "matte+")

    def pot(s, M, c="#a0613e", k=1.0):
        s.lathe(M @ T(0, 0, 0, s=k), [(.12, 0), (.24, .14), (.26, .3), (.15, .48), (.17, .56), (.13, .55)], 11, c, "matte+", .05)
        s.lathe(M @ T(0, 0, .28 * k, s=k), [(.262, 0), (.27, .03), (.262, .06)], 11, mix(c, "#f1e3c4", .55), "matte+")

    def mug(s, M, k=1.0):
        s.cyl(M, .07 * k, .075 * k, .16 * k, 8, WOOD, "matte+")
        s.cyl(M @ T(0, 0, .15 * k), .062 * k, .062 * k, .03 * k, 8, "#f1e6c6", "matte+")
        s.tube([(.07 * k, 0, .13 * k), (.13 * k, 0, .1 * k), (.07 * k, 0, .04 * k)], .012 * k, 4, DARK, "matte+", M=M)

    def bread(s, M):
        s.ball(M @ T(0, 0, .06, s=(.2, .12, .09)), "#c98f4a", 1, .1, "matte+")

    def rope_coil(s, M, r=.3):
        for i in range(3):
            s.tube([((r - i * .02) * math.cos(a), (r - i * .02) * math.sin(a), .04 + i * .06) for a in [TAU * k / 10 for k in range(11)]], .035, 4, wobble(s.rng, ROPE), "matte+", caps=False, M=M)

    def chain(s, a, b, sag=.6, k=.12, c=IRON, m="gold"):
        a, b = Vector(a), Vector(b)
        n = max(4, int((b - a).length / (k * 1.7)))
        for i in range(n):
            t = (i + .5) / n
            p = a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
            s.ball(T(*p, rz=math.degrees(math.atan2(b.y - a.y, b.x - a.x)), rx=90 * (i % 2), s=(k, k * .6, k * .3)), c, 1, 0, m)

    # ------------------------------------------------------------------ furniture
    def table(s, M, L=2.6, W=.9, H=.78, c=WOOD, feast=False):
        for i in range(4):
            s.box(M @ T(0, (i - 1.5) * W / 4, H - .08), (L, W / 4 - .02, .08), wobble(s.rng, c), var=.05)
        for k in (-1, 1):
            for q in (-1, 1):
                s.tube([(k * L * .4, q * W * .42, 0), (k * L * .36, -q * W * .3, H - .08)], .045, 4, mix(c, "#000000", .3), M=M)
        s.block_on(M, L * .5, W * .55)
        if feast:
            for i in range(int(L * 2.2)):
                x, y = (i + .5) / int(L * 2.2) * L - L / 2, s.rng.uniform(-.28, .28)
                q = i % 4
                if q == 0:
                    s.mug(M @ T(x, y, H))
                elif q == 1:
                    s.cyl(M @ T(x, y, H), .16, .19, .03, 10, "#8d6b48", "matte+")
                    s.ball(M @ T(x, y, H + .08, s=(.13, .09, .08)), "#8a4a2c", 1, .15, "matte+")
                elif q == 2:
                    s.bread(M @ T(x, y, H, rz=s.rng.uniform(0, 180)))
                else:
                    s.pot(M @ T(x, y, H), k=.5)

    def bench(s, M, L=2.4, c=WOOD):
        s.box(M @ T(0, 0, .4), (L, .34, .08), c)
        for k in (-1, 1):
            s.box(M @ T(k * L * .38, 0, 0), (.1, .3, .42), mix(c, "#000000", .3))
        s.block_on(M, L * .5, .2)

    def block_on(s, M, hx, hy, pad=.25):
        """Mark a rectangle under M as not walkable."""
        n, m = max(1, int(hx / .4)), max(1, int(hy / .4))
        for i in range(-n, n + 1):
            for j in range(-m, m + 1):
                p = M @ Vector((hx * i / n, hy * j / m, 0))
                s.blocks.append((p.x, p.y, pad + .1))

    def stall(s, M, c1="#a5301f", c2="#e9e2d0", fill=("#e8662f", "#c33a2a", "#e9b23a", "#7fae3f"), L=2.8):
        for x in (-1, 1):
            for y in (-1, 1):
                s.tube([(x * L / 2, y * .8, 0), (x * L / 2, y * .8, 2.35 + .35 * (y > 0))], .06, 6, DARK, M=M)
        s.box(M @ T(0, -.35, .82), (L, .9, .07), WOOD)
        s.box(M @ T(0, -.72, .1), (L, .06, .74), mix(WOOD, "#000000", .15), var=.1)
        s.block_on(M, L * .5, .95)
        n = 9
        for i in range(n):
            x0, x1 = -L * .56 + L * 1.12 * i / n, -L * .56 + L * 1.12 * (i + 1) / n
            c = c1 if i % 2 else c2
            q = [(x0, -1.15, 2.2), (x1, -1.15, 2.2), (x1, 0, 2.42), (x0, 0, 2.42)]
            r = [(x0, 0, 2.42), (x1, 0, 2.42), (x1, 1.0, 2.78), (x0, 1.0, 2.78)]
            for z in (q, r):
                s.add(z, [(0, 1, 2, 3)], c, M, "leaf", .04)
                s.add([(a, b, h - .03) for a, b, h in z], [(3, 2, 1, 0)], mix(c, "#000000", .25), M, "leaf")
            xm = (x0 + x1) / 2
            s.add([(x0, -1.15, 2.2), (xm, -1.17, 1.98), (x1, -1.15, 2.2)], [(0, 1, 2), (2, 1, 0)], c, M, "leaf")
        for i, f in enumerate(fill):
            x = (i - (len(fill) - 1) / 2) * L / len(fill)
            s.box(M @ T(x, -.35, .89, rx=12), (L / len(fill) - .08, .62, .16), mix(WOOD, "#ffffff", .1), "matte+")
            for k in range(14):
                s.ball(M @ T(x + s.rng.uniform(-.22, .22), -.35 + s.rng.uniform(-.24, .24), 1.08 + s.rng.uniform(-.02, .05), s=s.rng.uniform(.06, .085)), wobble(s.rng, f, .2), 1, .05, "matte+")

    def cart(s, M, load="hay"):
        c = WOOD
        s.box(M @ T(0, 0, .72), (2.2, 1.15, .09), c)
        for y in (-1, 1):
            for z in (.88, 1.1):
                s.box(M @ T(0, y * .56, z), (2.25, .06, .12), wobble(s.rng, c))
            for x in (-1, 0, 1):
                s.box(M @ T(x * 1.0, y * .6, .74), (.08, .08, .56), DARK)
            W = M @ T(-.1, y * .76, .62, rx=90)
            s.tube([(.6 * math.cos(a), .6 * math.sin(a), 0) for a in [TAU * i / 16 for i in range(17)]], .06, 5, DARK, caps=False, M=W)
            s.cyl(W @ T(0, 0, -.1), .1, .1, .2, 8, IRON)
            for i in range(8):
                a = TAU * i / 8
                s.tube([(0, 0, 0), (.58 * math.cos(a), .58 * math.sin(a), 0)], .03, 4, c, "matte+", M=W)
            s.tube([(1.0, y * .42, .74), (2.9, y * .34, .42)], .05, 5, DARK, M=M)
        s.block_on(M, 1.3, .85)
        if load == "hay":
            s.ball(M @ T(0, 0, 1.05, s=(1.05, .58, .55)), STRAW, 2, .3, "matte", .14, 2.4)
        elif load:
            for i in range(9):
                s.ball(M @ T(s.rng.uniform(-.85, .85), s.rng.uniform(-.38, .38), .95, s=.2), wobble(s.rng, load, .2), 1, .12)

    def well(s, x, y, c="#8d918e"):
        M = s.at(x, y, -.1, 20)
        for r in range(4):
            for i in range(11):
                a = TAU * (i + .5 * (r % 2)) / 11
                s.box(M @ T(.86 * math.cos(a), .86 * math.sin(a), r * .23, rz=math.degrees(a) + 90 + s.rng.uniform(-4, 4)), (.5, .3, .22), wobble(s.rng, c, .16), var=.08)
        s.cyl(M @ T(0, 0, .55), .72, .72, .02, 14, "#23424c")
        for k in (-1, 1):
            s.box(M @ T(k * .95, 0, 0), (.13, .13, 2.3), DARK)
        s.tube([(-1.15, 0, 1.75), (1.15, 0, 1.75)], .07, 7, WOOD, M=M)
        s.tube([(1.15, 0, 1.75), (1.3, 0, 1.75), (1.3, 0, 1.45), (1.5, 0, 1.45)], .03, 4, IRON, "matte+", M=M)
        for i in range(5):
            s.tube([((i - 2) * .07 + .075 * 0, .08 * math.cos(a), 1.75 + .08 * math.sin(a)) for a in [TAU * k / 8 for k in range(9)]], .02, 3, ROPE, "matte+", caps=False, M=M)
        s.tube([(0, -.08, 1.72), (0, -.08, 1.12)], .015, 3, ROPE, "matte+", M=M)
        s.lathe(M @ T(0, -.08, .86), [(.12, 0), (.16, .26), (.13, .25)], 9, WOOD, "matte+")
        for k in (-1, 1):
            q = [(-1.35, k * .85, 2.05), (1.35, k * .85, 2.05), (1.35, 0, 2.75), (-1.35, 0, 2.75)]
            s.add(q, [(0, 1, 2, 3) if k < 0 else (3, 2, 1, 0)], "#7b7f45", M, "thatch", .1)
            s.add([(a, b, z - .1) for a, b, z in q], [(3, 2, 1, 0) if k < 0 else (0, 1, 2, 3)], DARK, M)
        s.blocks.append((x, y, 1.35))

    def hay(s, x, y, k=1.0, c=STRAW):
        M = s.at(x, y, -.1, s.rng.uniform(0, 360), k)
        s.lathe(M, [(1.25, 0), (1.48, .5), (1.4, 1.1), (1.0, 1.9), (.4, 2.6), (.08, 2.9)], 13, c, "thatch", .14)
        s.tube([(0, 0, 2.7), (0, 0, 3.3)], .05, 5, DARK, M=M)
        for i in range(12):
            a = TAU * i / 12
            s.add([(1.3 * math.cos(a), 1.3 * math.sin(a), .25), (1.42 * math.cos(a + .2), 1.42 * math.sin(a + .2), .25), (1.75 * math.cos(a + .1), 1.75 * math.sin(a + .1), .02)], [(0, 1, 2), (2, 1, 0)], c, M, "matte+", .15)
        s.blocks.append((x, y, 1.6 * k))

    def skep(s, x, y, c="#c99b4a"):
        """Straw beehive on a stool."""
        M = s.at(x, y, 0, s.rng.uniform(0, 360))
        s.box(M @ T(0, 0, .42), (.8, .7, .07), WOOD)
        for a in (-1, 1):
            for b in (-1, 1):
                s.box(M @ T(a * .3, b * .26, 0), (.07, .07, .44), DARK, "matte+")
        for i in range(6):
            r = .32 * math.cos(i / 6 * 1.35)
            s.lathe(M @ T(0, 0, .49 + i * .085), [(r, 0), (r + .03, .043), (r - .02, .086)], 12, wobble(s.rng, c), "matte", .06)
        s.cyl(M @ T(0, 0, .97), .11, .03, .07, 10, c)
        s.cyl(M @ T(0, -.3, .55, rx=90), .05, .05, .05, 6, "#2a1c12", "matte+")
        s.blocks.append((x, y, .6))
        s.meta["flocks"].append({"kind": "bees", "pos": [x, y, s.h(x, y) + .8], "n": 7, "r": .9})

    def signpost(s, x, y, arms, h=2.3):
        """arms: (runes, heading in degrees, colour)"""
        M = s.at(x, y, -.1, 0, rx=2, ry=-2)
        s.tube([(0, 0, 0), (0, 0, h)], [.09, .07], 7, DARK, M=M)
        s.blocks.append((x, y, .45))
        for i, (t, a, c) in enumerate(arms):
            L = .34 * len(t) * .62 + .34
            B = M @ T(0, 0, h - .32 - i * .36, rz=a)
            s.slab(B @ T(.1 + L / 2, -.07, 0), [(-L / 2, -.13), (L / 2, -.13), (L / 2 + .18, 0), (L / 2, .13), (-L / 2, .13)], .06, c)
            s.runes(B @ T(.1 + L / 2, -.105, 0), t, .19, "#f0e6cf", "matte+", w=.13)
            s.runes(B @ T(.1 + L / 2, -.035, 0, rz=180), t, .19, "#f0e6cf", "matte+", w=.13)

    def lantern(s, x, y, h=2.2, c=DARK, fc="#ffcf7a", k=.9, dz=0, rz=None):
        """A lantern on a crook."""
        M = s.at(x, y, dz - .05, s.rng.uniform(0, 360) if rz is None else rz)
        s.tube([(0, 0, 0), (0, 0, h * .8), (.08, 0, h), (.34, 0, h * 1.02), (.46, 0, h * .95)], [.07, .05, .045, .035, .02], 6, c, M=M)
        s.blocks.append((x, y, .42))
        s.lamp(M @ T(.46, 0, h * .95), fc, k)

    def lamp(s, M, fc="#ffcf7a", k=.9, drop=.14):
        s.tube([(0, 0, 0), (0, 0, -drop)], .012, 3, IRON, "matte+", M=M)
        L = M @ T(0, 0, -drop - .36, s=k)
        s.cyl(L @ T(0, 0, .3), .16, .03, .12, 6, IRON, "matte+")
        s.cyl(L @ T(0, 0, -.02), .14, .14, .04, 6, IRON, "matte+")
        for i in range(6):
            a = TAU * i / 6
            s.tube([(.13 * math.cos(a), .13 * math.sin(a), 0), (.13 * math.cos(a), .13 * math.sin(a), .31)], .012, 3, IRON, "matte+", M=L)
        s.ball(L @ T(0, 0, .15, s=(.085, .085, .12)), fc, 1, 0, "glow")

    def banner(s, x, y, h=4.2, w=1.1, c="#a5301f", c2="#e0a83a", rune="t", rz=0, dz=0):
        M = s.at(x, y, dz - .2, rz)
        s.tube([(0, 0, 0), (0, 0, h)], [.07, .05], 6, DARK, M=M)
        s.blocks.append((x, y, .42))
        s.tube([(-.1, 0, h - .25), (w + .1, 0, h - .25)], .035, 5, DARK, M=M)
        s.ball(M @ T(0, 0, h + .05, s=(.09, .09, .14)), c2, 1, 0, "gold")
        H, n = h * .5, 6
        for i in range(n):
            z0, z1 = h - .3 - H * i / n, h - .3 - H * (i + 1) / n
            y0, y1 = .05 * math.sin(i * 1.4), .05 * math.sin((i + 1) * 1.4)
            for a, b, cc in ((.05, .16, c2), (.16, w - .16, c), (w - .16, w - .05, c2)):
                q = [(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)]
                s.add(q, [(0, 1, 2, 3), (3, 2, 1, 0)], cc, M, "leaf", .04)
        z = h - .3 - H
        s.add([(.05, .03, z), (w * .5, .03, z), (w * .27, .03, z - .36)], [(0, 1, 2), (2, 1, 0)], c, M, "leaf")
        s.add([(w * .5, .03, z), (w - .05, .03, z), (w * .73, .03, z - .36)], [(0, 1, 2), (2, 1, 0)], c, M, "leaf")
        s.runes(M @ T(w / 2, -.06, h - .3 - H * .48), rune, w * .8, c2, "leaf", w=.13)
        s.runes(M @ T(w / 2, .1, h - .3 - H * .48, rz=180), rune, w * .8, c2, "leaf", w=.13)

    def fire_basket(s, p, k=1.0, c="#2e2f31"):
        """An iron cresset with a fire in it, at a point in the air."""
        p = Vector(p)
        for i in range(6):
            a = TAU * i / 6
            s.tube([p + Vector((.08 * math.cos(a), .08 * math.sin(a), 0)) * k, p + Vector((.3 * math.cos(a), .3 * math.sin(a), .28)) * k, p + Vector((.27 * math.cos(a), .27 * math.sin(a), .55)) * k], .022 * k, 4, c, "gold+")
        s.tube([p + Vector((.31 * math.cos(TAU * i / 10), .31 * math.sin(TAU * i / 10), .3)) * k for i in range(11)], .02 * k, 4, c, "gold+", caps=False)
        for i in range(4):
            s.tube([p + Vector((.2 * math.cos(i * 1.7), .2 * math.sin(i * 1.7), .12)) * k, p + Vector((-.16 * math.cos(i * 1.7), -.16 * math.sin(i * 1.7), .34)) * k], .05 * k, 5, "#2a1d16", "wood+")
        s.ball(T(*(p + Vector((0, 0, .2 * k))), s=(.17 * k, .17 * k, .12 * k)), "#ff8a3a", 1, .2, "glow", 0)
        s.flame(p + Vector((0, 0, .3 * k)), 1.05 * k)

    def palisade(s, pts, h=2.6, c="#5c4632", every=.34):
        """Sharpened logs, side by side."""
        for a, b in zip(pts, pts[1:]):
            a, b = Vector((*a, 0)), Vector((*b, 0))
            n = max(1, round((b - a).length / every))
            for i in range(n):
                p = a.lerp(b, (i + .5) / n)
                H, r = h * s.rng.uniform(.88, 1.1), every * .5
                M = s.at(p.x, p.y, -.4, s.rng.uniform(0, 360), rx=s.rng.uniform(-2.5, 2.5), ry=s.rng.uniform(-2.5, 2.5))
                s.tube([(0, 0, 0), (0, 0, H), (0, 0, H + .42)], [r, r * .93, .02], 7, wobble(s.rng, c, .2), M=M)
                s.blocks.append((p.x, p.y, .5))
            for z in (.35, .72):
                s.tube([a.lerp(b, t) + Vector((0, 0, s.h(*a.lerp(b, t).xy) + h * z - .3)) for t in (0, .5, 1)], .06, 5, mix(c, "#000000", .3))

    def gate(s, x, y, rz, w=4.4, h=6.4, c="#5a432f"):
        """Two carved masts and a double lintel, a fire burning on each, as over a harbour street."""
        M = s.at(x, y, -.4, rz)
        for k in (-1, 1):
            X = k * w / 2
            s.box(M @ T(X, 0, 0), (.46, .46, h), c, taper=.82)
            s.box(M @ T(X, 0, 0), (.72, .72, 1.1), mix(c, "#000000", .2), taper=.9)
            for z in (1.7, 3.0, h - .5):
                s.box(M @ T(X, 0, z), (.54, .54, .16), "#7d5f3c")
            s.runes(M @ T(X, -.225, 2.35), "tur" if k > 0 else "auin", .3, "#8c2f1f", "matte+", vertical=True)
            s.tube([(X, .1, 1.0), (X + k * .5, .9, -.2)], .09, 6, c, M=M)
            s.tube([(X, 0, h - 1.9), (X - k * .9, 0, h - .75)], .08, 6, c, M=M)
            s.fire_basket(M @ Vector((X, 0, h + .02)), 1.25)
            p = M @ Vector((X, 0, 0))
            s.blocks.append((p.x, p.y, .7))
        for z, L in ((h - .8, w + 1.5), (h - 1.55, w + .5)):
            s.box(M @ T(0, 0, z), (L, .3, .26), mix(c, "#000000", .12))
        for k in (-1, 1):                       # beast heads on the lintel's ends
            X = k * (w / 2 + .75)
            s.tube([(X, 0, h - .67), (X + k * .42, 0, h - .5), (X + k * .6, 0, h - .05), (X + k * .34, 0, h + .22), (X + k * .72, 0, h + .3)], [.15, .15, .14, .15, .04], 6, c, M=M)
        for i in range(5):
            s.shield(M @ T((i - 2) * .82, -.2, h - 1.16, rx=90), .33, ["#7d2a1e", "#2f4a5c", "#b98a3a"][i % 3], "#cfc6b0")

    def bifrost_gate(s, x, y, c="#6a7075"):
        """Two carved stones under a serpent arch: walk between them to reach the next world. Call it after spawn();
        its face turns to whoever arrives. The light itself is made on the web (src/engine/gate.ts)."""
        sx, sy = s.meta["spawn"][:2]
        rz = math.degrees(math.atan2(sx - x, y - sy))
        top = max(s.h(x + r * math.cos(a), y + r * math.sin(a)) for r in (0, .8, 1.5) for a in (0, .8, 1.6, 2.4, 3.2, 4, 4.8, 5.6)) + .07
        M = T(x, y, top, rz=rz)
        low, bronze = mix(c, "#000000", .28), "#a87a34"
        s.cyl(M @ T(0, 0, -1.1), 2.3, 2.12, 1.1, 15, c, var=.08)
        s.cyl(M @ T(0, 0, -1.2), 2.75, 2.62, 1.06, 13, low, var=.1)
        for i in range(22):                                     # a ring of bronze let into the floor
            s.box(M @ T(rz=i * 360 / 22) @ T(1.86, 0, -.03), (.1, .36, .05), bronze, "gold", var=.1)
        for k in (-1, 1):
            P = M @ T(k * 1.66, 0, -.3, ry=k * 2.5)
            side = [(-.46, 0), (.5, 0), (.52, 1.9), (.44, 3.6), (.2, 4.75), (-.12, 4.95), (-.36, 4.3), (-.42, 2.2)]
            s.slab(P, [(k * px, pz) for px, pz in side][::k], .56, c, var=.09)
            s.slab(P @ T(k * .02, 0, 0), [(k * px * 1.22, pz * .17) for px, pz in side][::k], .8, low, var=.09)
            for f in (-1, 1):                                   # carved on both faces
                F = P @ T(0, f * .285, 0, rz=0 if f < 0 else 180)
                s.runes(F @ T(0, 0, 2.62), "bifrust", .34, "#8fe6da", "glow", vertical=True, w=.1)
                for q in (-.31, .31):
                    s.box(F @ T(q, 0, 1.0), (.035, .03, 3.0), bronze, "gold")
            s.tube([(k * 1.5, 0, 4.35), (k * 2.05, 0, 4.42), (k * 2.42, 0, 4.72), (k * 2.4, 0, 5.12), (k * 2.12, 0, 5.3), (k * 2.62, 0, 5.52)], [.15, .17, .16, .15, .17, .04], 7, bronze, "gold", M=M)
            s.ball(M @ T(k * 2.26, -.14, 5.3, s=.04), "#8fe6da", 1, 0, "glow")
            q = M @ Vector((k * 1.72, 0, 0))
            s.blocks.append((q.x, q.y, .62))
        arch = [(1.72 * math.cos(a), 0, 4.32 + .95 * math.sin(a)) for a in [math.pi * i / 12 for i in range(13)]]
        s.tube(arch, .15, 7, bronze, "gold", M=M)
        s.tube([(p[0] * .9, 0, p[2] - .2) for p in arch], .06, 5, mix(bronze, "#000000", .3), "gold", M=M)
        s.shield(M @ T(0, -.2, 5.27, rx=90), .4, "#24434c", "#cfc6b0")
        s.meta["gate"] = {"pos": [x, y, top], "yaw": rz}

    def weapon_rack(s, M, shields=("#a5301f", "#2f5a73")):
        for k in (-1, 1):
            s.box(M @ T(k * 1.0, 0, 0), (.1, .3, 1.35), DARK, taper=(1, .4))
        for z in (.5, 1.2):
            s.box(M @ T(0, 0, z), (2.2, .1, .08), WOOD)
        for i, x in enumerate((-.78, -.5, -.22)):       # spears
            s.tube([(x, -.22, 0), (x + .03, .02, 2.35)], .024, 5, WOOD, "matte+", M=M)
            s.slab(M @ T(x + .03, .03, 2.3), [(-.05, 0), (.05, 0), (.06, .14), (0, .42), (-.06, .14)], .03, "#b8bfc6", "gold+")
        for x in (.12, .42):                              # axes
            s.tube([(x, -.2, 0), (x, 0, 1.45)], .026, 5, WOOD, "matte+", M=M)
            s.slab(M @ T(x, 0, 1.16), [(0, .04), (.22, -.06), (.27, .1), (.24, .3), (0, .2)], .05, "#aab2ba", "gold+")
        for i, c in enumerate(shields):
            s.shield(M @ T(.78 - i * 1.5, -.26 - i * .06, .46, rx=78), .42, c, "#e6e0d0")
        s.block_on(M, 1.1, .3)

    def anvil(s, M, k=1.0, c=IRON):
        s.cyl(M, .3 * k, .26 * k, .5 * k, 9, DARK)
        s.box(M @ T(0, 0, .5 * k), (.34 * k, .26 * k, .14 * k), c, "gold", .8)
        s.box(M @ T(0, 0, .64 * k), (.66 * k, .28 * k, .17 * k), c, "gold")
        s.cyl(M @ T(.33 * k, 0, .74 * k, ry=90), .08 * k, .01, .34 * k, 8, c, "gold")
        s.block_on(M, .3, .2)

    def campfire(s, x, y, fc="#ffae45", k=1.0, pot=False):
        z = s.h(x, y)
        for i in range(9):
            a = TAU * i / 9
            s.rock(x + .62 * k * math.cos(a), y + .62 * k * math.sin(a), .17 * k, "#6f7073")
        for i in range(5):
            a = TAU * i / 5 + .3
            s.tube([(x + .42 * k * math.cos(a), y + .42 * k * math.sin(a), z + .04), (x, y, z + .42 * k)], .06 * k, 5, "#3a2a20")
        s.flame((x, y, z + .28 * k), 1.0 * k, fc)
        s.blocks.append((x, y, .85 * k))
        s.meta["smoke"].append([x, y, z + 1.0, .55])
        if pot:
            for i in range(3):
                a = TAU * i / 3
                s.tube([(x + .85 * math.cos(a), y + .85 * math.sin(a), z), (x - .06 * math.cos(a), y - .06 * math.sin(a), z + 1.85)], .04, 5, DARK)
            s.tube([(x, y, z + 1.75), (x, y, z + 1.2)], .015, 3, IRON, "matte+")
            s.lathe(T(x, y, z + .8), [(.14, 0), (.3, .1), (.33, .26), (.26, .42), (.3, .45), (.24, .44)], 11, "#2c2d31")
            s.cyl(T(x, y, z + 1.17), .25, .25, .03, 11, "#b0793f", "matte+")

    def tent(s, M, c="#d9ceb2", c2="#a5301f", L=3.0, W=2.3, H=2.1):
        """The A-frame tent from the Oseberg ship."""
        for e in (-1, 1):
            for k in (-1, 1):
                d = Vector((0, -k * W / 2, H)).normalized()
                a = Vector((e * L / 2, k * W / 2, -.1))
                t = a + d * (math.hypot(W / 2, H) + .62)
                s.tube([a, t, t + Vector((0, -k * .16, .2)), t + Vector((0, -k * .4, .12))], [.06, .05, .07, .02], 5, DARK, M=M)
        n = 8
        for k in (-1, 1):
            for i in range(n):
                x0, x1 = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n
                q = [(x0, k * W / 2, .05), (x1, k * W / 2, .05), (x1, 0, H), (x0, 0, H)]
                cc = c2 if i % 4 == 1 else c
                s.add(q, [(0, 1, 2, 3) if k < 0 else (3, 2, 1, 0)], cc, M, "matte", .05)
                s.add([(a, b * .97, z - .03) for a, b, z in q], [(3, 2, 1, 0) if k < 0 else (0, 1, 2, 3)], mix(cc, "#000000", .35), M)
        s.add([(L / 2 - .05, -W / 2, .05), (L / 2 - .05, W / 2, .05), (L / 2 - .05, 0, H)], [(0, 1, 2), (2, 1, 0)], mix(c, "#000000", .12), M)
        s.tube([(-L / 2, 0, H), (L / 2, 0, H)], .05, 5, DARK, M=M)
        s.box(M @ T(.3, .45, .02), (1.8, .8, .14), "#8a6f55", "matte+")
        s.ball(M @ T(.4, .45, .2, s=(.9, .4, .1)), "#6b5a4a", 1, .2, "matte+")
        s.block_on(M, L * .5, W * .5)

    def rowboat(s, M, c="#7a5636", L=3.8, oars=True):
        rows, n = [], 9
        for i in range(n + 1):
            u = 2 * i / n - 1
            w, k = .68 * (1 - abs(u) ** 2.5), .08 + .5 * abs(u) ** 3
            rows.append([(u * L / 2, w, k + .5), (u * L / 2, w * .8, k + .2), (u * L / 2, 0, k), (u * L / 2, -w * .8, k + .2), (u * L / 2, -w, k + .5)])
        vs = [p for r in rows for p in r]
        out, inn = [], []
        for i in range(n):
            for j in range(4):
                a = i * 5 + j
                out.append((a + 5, a + 6, a + 1, a))
                inn.append((a, a + 1, a + 6, a + 5))
        s.add(vs, out, lambda p, q: c, M, var=.12)
        s.add([(x, y * .94, z + .015) for x, y, z in vs], inn, mix(c, "#000000", .3), M, var=.1)
        for x in (-.9, 0, .9):
            s.box(M @ T(x, 0, .36), (.24, 1.05, .05), mix(c, "#ffffff", .1), "matte+")
        if oars:
            for k in (-1, 1):
                s.tube([(-.2, k * .25, .46), (1.5, k * .62, .62)], .03, 5, WOOD, "matte+", M=M)
                s.box(M @ T(1.65, k * .66, .56, rz=k * 12), (.5, .16, .03), WOOD, "matte+")

    def fish_rack(s, M, n=8, L=2.6):
        for k in (-1, 1):
            for q in (-1, 1):
                s.tube([(k * L / 2, q * .5, 0), (k * L / 2, -q * .1, 1.9)], .05, 5, DARK, M=M)
        for y, z in ((0, 1.7), (-.18, 1.35), (.18, 1.35)):
            s.tube([(-L / 2 - .15, y, z), (L / 2 + .15, y, z)], .03, 5, WOOD, M=M)
            for i in range(n):
                x = (i + .5) / n * L - L / 2
                F = M @ T(x, y, z - .02, rz=s.rng.uniform(-30, 30))
                s.ball(F @ T(0, 0, -.23, s=(.035, .075, .2)), wobble(s.rng, "#a9b0b3", .2), 1, 0, "matte+")
                s.add([(0, 0, -.4), (0, -.09, -.54), (0, .09, -.54)], [(0, 1, 2), (2, 1, 0)], "#8d9498", F, "matte+")
        s.block_on(M, L * .5, .45)

    def woodpile(s, M, L=1.8, rows=4, c=WOOD):
        r = .13
        for j in range(rows):
            for i in range(int(L / (2 * r)) - (j % 2)):
                x = -L / 2 + r + i * 2 * r + (j % 2) * r
                cc = wobble(s.rng, c, .25)
                s.cyl(M @ T(x, .4, r + j * r * 1.72, rx=90), r * .95, r * .92, .8, 7, mix(cc, "#000000", .25), "matte+")
                s.cyl(M @ T(x, -.395, r + j * r * 1.72, rx=90), r * .8, r * .8, .012, 7, mix(cc, "#f0d9a8", .55), "matte+")
        s.block_on(M, L * .5, .4)

    def stone_wall(s, pts, h=.75, c="#8b8f8c"):
        P = catmull([(x, y, 0) for x, y in pts], 6)
        for a, b in zip(P, P[1:]):
            d = b - a
            for i in range(max(1, round(d.length / .42))):
                q = a.lerp(b, (i + .5) / max(1, round(d.length / .42)))
                s.blocks.append((q.x, q.y, .5))
                for r in range(3):
                    k = s.rng.uniform(.8, 1.2)
                    s.ball(s.at(q.x + s.rng.uniform(-.08, .08), q.y + s.rng.uniform(-.08, .08), h * (r + .4) / 3, math.degrees(math.atan2(d.y, d.x)) + s.rng.uniform(-14, 14), (.3 * k, .24 * (1.2 - r * .16), h * .21)), wobble(s.rng, c, .2), 1, .22)

    # --------------------------------------------------------------------- ways up and over
    def steps(s, a, b, w=2.2, c="#a7a294", base=None, m="matte", foot=.4):
        """Solid stone stairs from a to b (x, y, z), each riser small enough to walk."""
        a, b = Vector(a), Vector(b)
        n = max(2, math.ceil(abs(b.z - a.z) / .3))
        d = Vector((b.x - a.x, b.y - a.y, 0))
        rz = math.degrees(math.atan2(d.y, d.x))
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            p = a.lerp(b, (t0 + t1) / 2)
            z = lerp(a.z, b.z, t1)
            low = (min(s.h(p.x, p.y), z) if base is None else base) - foot
            s.box(T(p.x, p.y, low, rz=rz + s.rng.uniform(-1.2, 1.2)), (d.length / n + .06, w * s.rng.uniform(.96, 1.04), max(.12, z - low)), wobble(s.rng, c, .12), m, var=.05)

    def bridge(s, a, b, w=2.0, arch=.5, c=WOOD, rail=True, stone=False, posts=True):
        """Planks (or slabs) from a to b (x, y, z of the deck)."""
        a, b = Vector(a), Vector(b)
        d = Vector((b.x - a.x, b.y - a.y, 0))
        L = d.length
        d /= L
        nn = Vector((-d.y, d.x, 0))
        rz = math.degrees(math.atan2(d.y, d.x))
        step = .62 if stone else .34
        n = max(4, round(L / step))
        deck = lambda t: a.lerp(b, t) + Vector((0, 0, arch * math.sin(math.pi * t)))
        for i in range(n):
            t = (i + .5) / n
            p = deck(t)
            sl = math.degrees(math.atan(arch * math.pi * math.cos(math.pi * t) / L + (b.z - a.z) / L))
            s.box(T(p.x, p.y, p.z - (.3 if stone else .1), rz=rz + s.rng.uniform(-1.5, 1.5), ry=-sl), (L / n + (.03 if stone else -.03), w * s.rng.uniform(.95, 1.04), .3 if stone else .1), wobble(s.rng, c, .16), var=.06)
        for k in (-1, 1):
            side = [deck(i / 10) + nn * k * w * .42 - Vector((0, 0, .16)) for i in range(11)]
            s.tube(side, .1 if not stone else .16, 5, mix(c, "#000000", .3))
            if rail:
                m = max(2, round(L / 1.5))
                tops = []
                for i in range(m + 1):
                    p = deck(i / m) + nn * k * w * .48
                    if stone:
                        s.box(T(p.x, p.y, p.z - .3, rz=rz), (.34, .3, 1.0), mix(c, "#000000", .12), taper=.85)
                    else:
                        s.box(T(p.x, p.y, p.z - .3, rz=rz), (.12, .12, 1.25), mix(c, "#000000", .3))
                    tops.append(p + Vector((0, 0, .62 if stone else .86)))
                    s.blocks.append((p.x, p.y, .3))
                if stone:
                    for p, q in zip(tops, tops[1:]):
                        s.chain(p, q, .22, .1)
                else:
                    s.tube(tops, .045, 5, mix(c, "#000000", .2))
                    s.tube([p - Vector((0, 0, .4)) for p in tops], .03, 4, mix(c, "#000000", .2), "matte+")
            if posts and not stone:
                for i in range(1, max(2, round(L / 3))):
                    p = deck(i / max(2, round(L / 3))) + nn * k * w * .42
                    s.tube([(p.x, p.y, p.z - .1), (p.x, p.y, min(s.h(p.x, p.y), p.z) - .6)], .1, 6, mix(c, "#000000", .35))

    def climb(s, p0, p1, w=2.2, c="#a7a294", rail=None):
        """Stairs wherever the ground between p0 and p1 is too steep to walk, built out in front of each bank."""
        p0, p1 = Vector((*p0, 0)), Vector((*p1, 0))
        L = (p1 - p0).length
        d = (p1 - p0) / L
        z = lambda t: s.h(p0.x + d.x * t, p0.y + d.y * t)
        t, q = 0.0, .15
        while t < L:
            if abs(z(t + q) - z(t)) / q < .75:
                t += q
                continue
            sg = 1 if z(t + q) > z(t) else -1
            e = t
            while e < L + 2 and (z(e + q) - z(e)) * sg / q > .22:
                e += q
            lo, hi = (z(t), z(e)) if sg > 0 else (z(e), z(t))
            run = max(1.2, (hi - lo) / .3 * .42)
            top, foot = (e + .15, e + .15 - run) if sg > 0 else (t - .15, t - .15 + run)
            P = lambda k: p0 + d * k
            a, b = P(foot), P(top)
            s.steps((a.x, a.y, z(foot)), (b.x, b.y, z(top) + .02), w, c)
            if rail:
                nn = Vector((-d.y, d.x, 0))
                for k in (-1, 1):
                    q0, q1 = a + nn * k * (w / 2 + .25), b + nn * k * (w / 2 + .25)
                    for v in (q0, q1):
                        s.box(T(v.x, v.y, s.h(v.x, v.y) - .4), (.5, .5, 1.5), rail, taper=.85)
                        s.blocks.append((v.x, v.y, .4))
            t = e + q

    def spiral(s, cx, cy, a0, turn, z0, z1, w=2.3, c="#e9e1d0", rmax=11):
        """A solid stair winding up a crag, each tread cut into the slope."""
        n = math.ceil((z1 - z0) / .3)
        rr = []
        for i in range(n):
            a, z = math.radians(a0 + turn * i / (n - 1)), lerp(z0, z1, (i + 1) / n)
            r = rmax
            while r > 1.5 and s.h(cx + r * math.cos(a), cy + r * math.sin(a)) < z - .05:
                r -= .1
            rr.append(r + w * .46)
        for _ in range(6):
            rr = [(rr[max(0, i - 1)] + rr[i] * 2 + rr[min(n - 1, i + 1)]) / 4 for i in range(n)]
        for i in range(n):
            a, z = math.radians(a0 + turn * i / (n - 1)), lerp(z0, z1, (i + 1) / n)
            x, y = cx + rr[i] * math.cos(a), cy + rr[i] * math.sin(a)
            low = min(s.h(x + q * math.cos(a), y + q * math.sin(a)) for q in (-w / 2, 0, w / 2)) - .5
            arc = abs(math.radians(turn)) / (n - 1) * (rr[i] + w / 2)
            s.box(T(x, y, min(low, z - .5), rz=math.degrees(a)), (w, arc + .16, z - min(low, z - .5)), wobble(s.rng, c, .1), var=.04)
            if i % 4 == 0:
                q = rr[i] + w / 2 - .14
                s.box(T(cx + q * math.cos(a), cy + q * math.sin(a), z - .1, rz=math.degrees(a)), (.2, .2, .95), wobble(s.rng, c, .2), taper=.8)
        return [(cx + rr[i] * math.cos(math.radians(a0 + turn * i / (n - 1))), cy + rr[i] * math.sin(math.radians(a0 + turn * i / (n - 1)))) for i in range(n)]

    def festoon(s, a, b, cs=("#ffe7a0",), n=7, sag=.7, r=.1):
        """Lights on a string."""
        a, b = Vector(a), Vector(b)
        P = [a.lerp(b, t / 14) - Vector((0, 0, sag * 4 * (t / 14) * (1 - t / 14))) for t in range(15)]
        s.tube(P, .015, 3, "#6b5a4a", "matte+")
        for i in range(n):
            t = (i + .5) / n
            p = a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t) + r * 1.5))
            s.cyl(T(p.x, p.y, p.z + r * .7), r * .4, r * .3, r * .6, 5, "#6b5a4a", "matte+")
            s.ball(T(*p, s=(r, r, r * 1.25)), cs[i % len(cs)], 1, 0, "glow")

    def ingots(s, M, c="#e0a83a", n=4):
        for z in range(n):
            for i in range(n - z):
                for j in range(2):
                    s.box(M @ T((i - (n - z - 1) / 2) * .34, (j - .5) * .62, z * .19), (.3, .56, .17), wobble(s.rng, c), "gold+", .78)
        s.block_on(M, n * .17, .6)

    def trellis(s, a, b, fruit="#6b3a7a", leaf="#6f9a3c"):
        """A row of vines."""
        a, b = Vector((*a, 0)), Vector((*b, 0))
        L = (b - a).length
        n = max(2, round(L / 1.7))
        rz = math.degrees(math.atan2(b.y - a.y, b.x - a.x))
        tops = []
        for i in range(n + 1):
            p = a.lerp(b, i / n)
            s.box(s.at(p.x, p.y, -.2, rz), (.1, .1, 1.9), DARK)
            tops.append(Vector((p.x, p.y, s.h(p.x, p.y) + 1.55)))
            s.blocks.append((p.x, p.y, .45))
        for z in (0, -.55):
            s.tube([p + Vector((0, 0, z)) for p in tops], .02, 3, ROPE, "matte+")
        for i in range(round(L / .42)):
            p = a.lerp(b, (i + .5) / round(L / .42))
            s.blocks.append((p.x, p.y, .45))
            k = s.rng.uniform(.26, .4)
            s.ball(s.at(p.x, p.y, s.rng.uniform(.75, 1.5), s.rng.uniform(0, 360), (k * 1.2, k * .8, k)), wobble(s.rng, leaf, .2), 1, .25, "leaf", .14)
            if i % 2 == 0:
                for q in range(5):
                    s.ball(s.at(p.x + s.rng.uniform(-.07, .07), p.y + s.rng.uniform(-.2, .2), .72 - q * .06 + .1, s=.055), fruit, 1, 0, "matte+")

    # ------------------------------------------------------------------------- the dead
    def candle(s, M, h=.3, fc="#ffcf7a", c="#ece3cc"):
        s.cyl(M, .05, .042, h, 7, c, "matte+")
        s.ball(M @ T(0, 0, h + .06, s=(.022, .022, .055)), fc, 1, 0, "glow+")

    def skull(s, M, k=1.0, c=BONE):
        s.ball(M @ T(0, 0, .17 * k, s=(.15 * k, .18 * k, .15 * k)), c, 2, .04, "matte+")
        s.box(M @ T(0, -.1 * k, 0), (.16 * k, .14 * k, .12 * k), c, "matte+", .9)
        for q in (-1, 1):
            s.ball(M @ T(q * .058 * k, -.155 * k, .17 * k, s=.038 * k), "#1c1a1e", 1, 0, "matte+")

    def bones(s, x, y, n=5, c=BONE):
        for _ in range(n):
            M = s.at(x + s.rng.uniform(-.6, .6), y + s.rng.uniform(-.6, .6), .05, s.rng.uniform(0, 360), ry=90)
            L = s.rng.uniform(.3, .6)
            s.tube([(0, 0, 0), (0, 0, L)], .028, 5, c, "matte+", M=M)
            for z in (0, L):
                s.ball(M @ T(0, .025, z, s=.045), c, 1, 0, "matte+")
                s.ball(M @ T(0, -.025, z, s=.045), c, 1, 0, "matte+")

    # ------------------------------------------------------------------------ houses
    def longhouse(self, x, y, rz, L=11, W=5, H=2.2, roof="#55523f", wall="#6d5138", door="#a5301f", z=None, RH=3.6,
                  trim="#3f2f24", m_roof="thatch", m_trim="matte", glow="#ffcf7a", smoke=.9):
        """Bowed walls, layered thatch and crossed gable beasts, like the reconstructed halls at Trelleborg."""
        s, rng = self, self.rng
        z = s.h(x, y) if z is None else z
        M = T(x, y, z - .15, rz=rz)
        n = 10

        def ring(t):
            u = 2 * t - 1
            return u * L / 2, W / 2 * (1 - .24 * u * u), H * (1 - .1 * u * u), RH * (1 - .16 * (1 - u * u)) + H

        R = [ring(i / n) for i in range(n + 1)]
        for i in range(-n, n + 1):              # nobody walks through walls
            for k in (-.85, -.4, 0, .4, .85):
                p = M @ Vector((i / n * L / 2, k * W / 2 * (1 - .24 * (i / n) ** 2), 0))
                s.blocks.append((p.x, p.y, .62))
        layers, over = 6, 1.22
        for i in range(n):
            (x0, w0, h0, r0), (x1, w1, h1, r1) = R[i], R[i + 1]
            for k in (1, -1):
                a, b = Vector((x0, k * w0, 0)), Vector((x1, k * w1, 0))
                d = b - a
                ang = math.degrees(math.atan2(d.y, d.x))
                m = max(2, round(d.length / .34))
                for j in range(m):              # upright planks, none quite flush
                    p = a.lerp(b, (j + .5) / m)
                    out = rng.uniform(0, .05) * k
                    s.box(M @ T(p.x, p.y + out, 0, rz=ang), (d.length / m - .015, .12, lerp(h0, h1, .5)), wobble(rng, wall, .22), "matte", var=.05)

                def P(t, v, lift=0.0):          # t along this bay, v from eave to ridge
                    xx, ww, hh, rr = lerp(x0, x1, t), lerp(w0, w1, t), lerp(h0, h1, t), lerp(r0, r1, t)
                    e, top = Vector((xx, k * ww * over, hh - .35)), Vector((xx, 0, rr))
                    q = e.lerp(top, v)
                    q.z -= .55 * math.sin(math.pi * v) * .35
                    return q + Vector((0, k * .5, .8)) * lift

                for r in range(layers):
                    v0, v1 = r / layers, (r + 1) / layers
                    for c in range(3):
                        t0, t1 = c / 3, (c + 1) / 3
                        j0, j1 = rng.uniform(-.035, .02), rng.uniform(-.035, .02)
                        tone = wobble(rng, mix(roof, "#000000", .16 * (r % 2)), .14)
                        lo0, lo1 = P(t0, v0 - .02 + j0, .16), P(t1, v0 - .02 + j1, .16)
                        up0, up1 = P(t0, v1, .02), P(t1, v1, .02)
                        f = (0, 1, 2, 3) if k < 0 else (3, 2, 1, 0)
                        s.add([lo0, lo1, up1, up0], [f], tone, M, m_roof, .06)
                        b0, b1 = P(t0, v0 - .02 + j0, 0), P(t1, v0 - .02 + j1, 0)
                        s.add([b0, b1, lo1, lo0], [f], mix(tone, "#000000", .35), M, m_roof, .06)
                q = [P(0, 0), P(1, 0), P(1, 1), P(0, 1)]
                s.add([p - Vector((0, 0, .06)) for p in q], [(3, 2, 1, 0) if k < 0 else (0, 1, 2, 3)], trim, M)
            if i % 2 == 0:
                for k in (1, -1):               # raking buttress posts
                    s.tube([(x0, k * w0 * 1.3, 0), (x0, k * w0 * 1.02, h0 * .95)], .09, 6, trim, M=M)
        ridge = [Vector((r[0], 0, r[3] + .1)) for r in R]
        s.tube(ridge, .16, 6, mix(roof, "#000000", .3), m_roof, M=M)
        for i in range(1, n * 2):               # ridge stitching
            t = i / (n * 2) * n
            p = ridge[int(t)].lerp(ridge[min(n, int(t) + 1)], t % 1)
            for k in (-1, 1):
                s.tube([p + Vector((0, -k * .16, .24)), p + Vector((0, k * .5, -.3))], .035, 4, trim, "matte+", M=M)
        c = ridge[n // 2]
        s.box(M @ T(c.x, 0, c.z - .1), (1.0, .6, .42), trim)
        for k in (-1, 1):
            s.add([(c.x - .75, k * .65, c.z + .3), (c.x + .75, k * .65, c.z + .3), (c.x + .75, 0, c.z + .72), (c.x - .75, 0, c.z + .72)], [(0, 1, 2, 3) if k < 0 else (3, 2, 1, 0)], roof, M, m_roof)
        if smoke:
            p = M @ Vector((c.x, 0, c.z + .6))
            s.meta["smoke"].append([p.x, p.y, p.z, smoke])
        for k in (-1, 1):                       # shuttered windows
            for u in (-.42, .42):
                xx = u * L / 2
                w = W / 2 * (1 - .24 * u * u) + .06
                B = M @ T(xx, k * w, H * .48, rz=0 if k < 0 else 180)
                s.box(B @ T(0, -.02, 0), (.52, .06, .5), glow, "glow", var=0)
                for a, sz in (((-.3, -.05, -.06), (.08, .1, .62)), ((.3, -.05, -.06), (.08, .1, .62)), ((0, -.05, -.08), (.7, .1, .08)), ((0, -.05, .5), (.7, .1, .08)), ((0, -.05, 0), (.05, .08, .5))):
                    s.box(B @ T(*a), sz, trim)
                for q in (-1, 1):
                    s.box(B @ T(q * .56, -.07, -.04, rz=q * 14), (.36, .05, .58), door, "matte+")
        for e, sg in ((0, -1), (n, 1)):
            xx, w, hh, rr = R[e]
            s.add([(xx, -w, 0), (xx, w, 0), (xx, w, hh), (xx, 0, rr - .1), (xx, -w, hh)],
                  [(0, 1, 2, 3, 4) if sg > 0 else (4, 3, 2, 1, 0)], mix(wall, "#000000", .15), M, var=.1)
            m = max(6, round(2 * w / .36))
            for j in range(m):                  # gable planks
                yy = -w + (j + .5) * 2 * w / m
                top = lerp(hh, rr - .15, 1 - abs(yy) / w)
                if abs(yy) < .7:
                    s.box(M @ T(xx + sg * .05, yy, 2.05), (.09, 2 * w / m - .015, max(.1, top - 2.05)), wobble(rng, wall, .22), var=.05)
                else:
                    s.box(M @ T(xx + sg * .05, yy, 0), (.09, 2 * w / m - .015, top), wobble(rng, wall, .22), var=.05)
            for j in range(4):                  # door boards, bands and ring
                s.box(M @ T(xx + sg * .1, (j - 1.5) * .3, 0), (.1, .285, 1.95), wobble(rng, door, .12), var=.03)
            for zz in (.4, 1.5):
                s.box(M @ T(xx + sg * .16, 0, zz), (.03, 1.16, .1), IRON, "gold+")
            s.tube([(xx + sg * .2, .36 + .09 * math.cos(a), 1.0 + .09 * math.sin(a)) for a in [TAU * q / 8 for q in range(9)]], .018, 4, IRON, "gold+", caps=False, M=M)
            s.box(M @ T(xx + sg * .55, 0, -.02), (1.0, 1.7, .2), "#8b8f8c")
            s.box(M @ T(xx + sg * .12, 0, 1.95), (.22, 1.66, .2), trim, m_trim)
            for k in (-1, 1):
                s.box(M @ T(xx + sg * .12, k * .74, 0), (.2, .2, 2.0), trim, m_trim)
                a = Vector((xx + sg * .3, k * w * 1.25, hh - .5))      # barge boards crossing into beast heads
                b = Vector((xx + sg * .3, 0, rr + .2))
                d = b - a
                tip = b + d.normalized() * 1.2
                s.tube([a, a.lerp(b, .5) - Vector((0, 0, .1)), b, tip, tip + Vector((0, -k * .32, .42)), tip + Vector((0, -k * .62, .5)), tip + Vector((0, -k * .98, .3))],
                       [.12, .12, .13, .1, .15, .16, .04], 6, trim, m_trim, M=M)
                s.ball(M @ T(*(tip + Vector((sg * .1, -k * .58, .56))), s=.045), "#e0a83a", 1, 0, "gold+")
        return M

    # ----------------------------------------------------------------------- the living
    def folk(self, who, x, y, yaw=0, act="idle", say=None, z=None, path=None, block=True, s=1.0, speed=1.1):
        """Someone who lives here. yaw 0 looks north (+y); path: points walked in a loop."""
        f = {"who": who, "x": x, "y": y, "z": z, "yaw": yaw, "act": act, "s": s}
        if say:
            f["say"] = say
        if path:
            f["path"], f["speed"] = path, speed
        elif block:
            self.blocks.append((x, y, .5 * s))
        self.meta["folk"].append(f)

    def flock(self, kind, x, y, z, n=8, r=14):
        self.meta["flocks"].append({"kind": kind, "pos": [x, y, z], "n": n, "r": r})
