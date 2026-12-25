"""Everyone who walks: Awen the traveller, the people of the nine realms, and their animals.

Each one is a single skinned mesh with a small skeleton. They face +y in Blender (north, away from the
camera on the web side) and stand on the origin. All movement is done on the web, in src/engine/person.ts.
"""
from common import *

SKIN, HAIR, MUSTARD, MADDER = "#dfae86", "#3a261b", "#d6a21c", "#a5301f"
LEATHER, SOLE = "#5b3d28", "#2b1f19"


class Body(Stage):
    """A Stage that remembers which bones pull on every vertex."""

    def __init__(self, sid, joints, seed=1):
        super().__init__(sid, seed=seed)
        self.joints = joints
        self.w = lambda p: {"hips": 1}
        self.weights = {}

    def add(self, vs, fs, c, M=None, m="folk", var=.04, uv=None):
        m = m.rstrip("+")
        if m not in ("glow", "shade"):
            m = "folk"
        o = len(self.soups[m].v) if m in self.soups else 0
        super().add(vs, fs, c, M, m, var)
        self.weights.setdefault(m, []).extend(self.w(p) for p in self.soups[m].v[o:])

    def loft(self, rings, n, c, var=.03, M=None, sq=.88):
        """Horizontal oval rings, each (z, half width, front depth, back depth[, x, y])."""
        vs = []
        for r in rings:
            z, rx, f, b = r[:4]
            cx, cy = r[4:6] if len(r) > 4 else (0, 0)
            for i in range(n):
                a = TAU * (i + .5) / n
                ca, sa = math.cos(a), math.sin(a)
                ca, sa = math.copysign(abs(ca) ** sq, ca), math.copysign(abs(sa) ** sq, sa)
                vs.append((cx + rx * ca, cy + (f if sa > 0 else b) * sa, z))
        k = len(rings)
        fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]
        fs += [tuple(range(n))[::-1], tuple(range((k - 1) * n, k * n))]
        self.add(vs, fs, c, M, "folk", var)


def person(name, **o):
    d = dict(skin=SKIN, hair=HAIR, style="short", beard=None, top=MUSTARD, trim=MADDER, trim2="#f0e2bd", pants="#4b4038", wrap="#8c7a5c",
             boots=LEATHER, dress=False, apron=None, cloak=None, lining=None, hood=None, fur=None, hat=None, elf=False, s=1.0, wide=1.0, head=1.02,
             mail=False, gear=(), tool=None, eyes="#3b2a1e", glow=None, belt="#3c2a1e", n=12, seed=3, bracers=True, shade=False, pods=False, sleeves=None, patch=False, vest=None, pads=None)
    d.update(o)
    g = type("G", (), d)
    J = {"hips": (None, (0, 0, .97)), "spine": ("hips", (0, 0, 1.1)), "chest": ("spine", (0, 0, 1.27)), "neck": ("chest", (0, 0, 1.48)), "head": ("neck", (0, .012, 1.56))}
    arm = Vector((.6, .04, -.8)).normalized()
    S, E, H = {}, {}, {}
    for k, q in ((-1, "L"), (1, "R")):
        a = Vector((arm.x * k, arm.y, arm.z))
        S[q] = Vector((k * .178, 0, 1.392))
        E[q] = S[q] + a * .27
        H[q] = E[q] + (a + Vector((0, .1, 0))).normalized() * .245
        J["upper" + q], J["fore" + q], J["hand" + q] = ("chest", S[q]), ("upper" + q, E[q]), ("fore" + q, H[q])
        J["thigh" + q], J["shin" + q], J["foot" + q] = ("hips", (k * .095, 0, .93)), ("thigh" + q, (k * .1, .006, .51)), ("shin" + q, (k * .1, -.015, .1))
    if g.cloak:
        for i, x in enumerate((-.2, 0, .2)):
            for r, (y, z) in enumerate(((-.14, 1.38), (-.17, 1.1), (-.2, .8))):
                J[f"cloak{i}{r}"] = (f"cloak{i}{r - 1}" if r else "chest", (x, y, z))
    s = Body(name, J, g.seed)
    n = g.n
    one = lambda b: (lambda p: {b: 1})

    def blend(a, b, t):
        return {a: 1 - t, b: t} if 0 < t < 1 else {b if t >= 1 else a: 1}

    def torso(p):
        if p.z > 1.27:
            return blend("chest", "neck", smooth(1.44, 1.56, p.z))
        return blend("spine", "chest", smooth(1.14, 1.27, p.z)) if p.z > 1.12 else blend("hips", "spine", smooth(1.0, 1.12, p.z))

    # legs and boots ----------------------------------------------------------------------
    for k, q in ((-1, "L"), (1, "R")):
        def leg(p, q=q):
            return blend("foot" + q, "shin" + q, smooth(.06, .15, p.z)) if p.z < .3 else blend("shin" + q, "thigh" + q, smooth(.45, .57, p.z))
        s.w = leg
        s.loft([(.44, .064, .062, .066, k * .1, 0), (.51, .068, .072, .064, k * .1, .004), (.58, .075, .076, .074, k * .1, .003), (.74, .088, .092, .092, k * .096, 0), (.92, .078, .088, .096, k * .084, 0)], n, g.pants)
        s.loft([(.1, .046, .046, .05, k * .1, -.015), (.2, .056, .05, .066, k * .1, -.014), (.32, .066, .056, .082, k * .1, -.012), (.42, .064, .06, .07, k * .1, -.004), (.47, .066, .064, .068, k * .1, 0)], n,
               lambda p, nn: mix(g.wrap, "#000000", .3 * float(int((p.z + p.x * .25 * k) * 24) % 2)))
        bt = g.boots
        s.loft([(.05, .056, .06, .058, k * .1, -.02), (.13, .058, .056, .064, k * .1, -.018), (.22, .068, .06, .082, k * .1, -.013), (.29, .074, .066, .092, k * .1, -.013)], n, bt)
        s.loft([(.272, .08, .072, .094, k * .1, -.013), (.3, .088, .08, .102, k * .1, -.013), (.33, .078, .07, .092, k * .1, -.013)], n, g.fur or mix(bt, "#ffffff", .2), .12)
        for z in (.14, .2):
            s.loft([(z, .066, .062, .076, k * .1, -.016), (z + .02, .067, .063, .078, k * .1, -.016)], n, mix(bt, "#000000", .4))
        s.w = one("foot" + q)
        foot = [(-.088, .042, .075), (-.05, .05, .098), (.02, .052, .1), (.085, .055, .072), (.14, .05, .055), (.18, .028, .034)]
        for lift, c, w in ((.018, bt, 1), (0, SOLE, 1.09)):
            vs = []
            for y, hw, hh in foot:
                hh = hh if lift else .02
                vs += [(k * .1 + hw * w * a, y * (1 if lift else 1.03), lift + hh * b) for a, b in ((-1, 0), (1, 0), (.96, .55), (.55, 1), (-.55, 1), (-.96, .55))]
            m = len(foot)
            fs = [(i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) * 6 + (j + 1) % 6, (i + 1) * 6 + j)[::-1] for i in range(m - 1) for j in range(6)]
            fs += [tuple(range(6)), tuple(range((m - 1) * 6, m * 6))[::-1]]
            s.add(vs, fs, c)

    # tunic or dress -----------------------------------------------------------------------
    def cloth(p, nn):
        c = col(g.top)
        if g.mail and p.z > .8:
            c = mix(c, "#000000", .32 * float((int(p.z * 60) + int(math.atan2(p.y, p.x) * 11)) % 2))
        hem = .2 if g.dress else .6
        if p.z < hem + .055:
            return mix(g.trim, g.trim2, float(int(math.atan2(p.y, p.x) * 7 + 40) % 2) * smooth(hem + .012, hem + .02, p.z) * smooth(hem + .05, hem + .04, p.z))
        return mix(c, "#000000", .22 * max(0, noise.noise(Vector((p.x * 9, p.y * 9, p.z * 3)))) + .12 * max(0, -nn.z))

    s.w = torso
    s.loft([(.97, .168, .118, .13), (1.05, .15, .108, .112), (1.13, .152, .115, .112), (1.22, .17, .13, .12), (1.32, .186, .134, .13), (1.385, .186, .12, .124), (1.43, .162, .096, .11), (1.465, .118, .08, .09), (1.495, .08, .066, .074)], n + 4, cloth)

    def skirt(p):
        t = smooth(.96, .62, p.z) * (.62 if not g.dress else .55)
        r = smooth(-.07, .07, p.x)
        return {"hips": 1 - t, "thighL": t * (1 - r), "thighR": t * r}

    s.w = skirt
    N = (n + 4) * 2
    lo = .2 if g.dress else .6
    rows = 6 if g.dress else 4
    for inner in (0, 1):
        vs = []
        for r in range(rows + 1):
            t = r / rows
            z = lerp(1.03, lo, t)
            for i in range(N):
                a = TAU * i / N
                f = 1 + .055 * t * math.sin(a * 9 + 1) + (.0 if inner else .012)
                rx, ry = lerp(.156, .27 if g.dress else .236, t ** .55) * f, lerp(.118, .25 if g.dress else .196, t ** .6) * f
                vs.append((rx * math.cos(a), ry * math.sin(a), z + .015 * t * math.sin(a * 4)))
        fs = [(r * N + i, (r + 1) * N + i, (r + 1) * N + (i + 1) % N, r * N + (i + 1) % N) for r in range(rows) for i in range(N)]
        s.add(vs, [f[::-1] for f in fs] if inner else fs, mix(g.top, "#000000", .5) if inner else cloth)
    s.w = torso
    if g.apron:
        s.w = lambda p: skirt(p) if p.z < 1.0 else torso(p)
        for z0, z1, w0, w1, f0, f1 in ((lo + .09, 1.03, .15, .1, (.262 if g.dress else .198), .13), (1.03, 1.33, .1, .095, .13, .15)):
            vs = []
            for t in range(5):
                u = t / 4
                for i in range(7):
                    v = i / 6 * 2 - 1
                    w = lerp(w0, w1, u)
                    y = lerp(f0, f1, u ** (1.25 if z0 < 1 else 1)) * math.sqrt(max(.2, 1 - (v * w / .27) ** 2)) + .008
                    vs.append((v * w, y, lerp(z0, z1, u)))
            s.add(vs, [(t * 7 + i + 1, t * 7 + i, (t + 1) * 7 + i, (t + 1) * 7 + i + 1) for t in range(4) for i in range(6)], g.apron)
        for k in (-1, 1):
            s.w = one("chest")
            s.tube([(k * .085, .148, 1.33), (k * .1, .115, 1.41), (k * .11, 0, 1.462), (k * .1, -.11, 1.38)], .012, 4, mix(g.apron, "#000000", .25))
            s.ball(T(k * .085, .155, 1.335, s=(.027, .014, .034)), "#d9a441", 1)
    if g.vest:                                          # a sleeveless leather jerkin, laced in front, split below the belt
        s.w = lambda p: skirt(p) if p.z < 1.0 else torso(p)
        lth = lambda p, nn: mix(g.vest, "#000000", .34 * float(abs(math.sin(math.atan2(p.y, p.x) * 6)) < .12) + .12 * max(0, noise.noise(p * 14)))
        s.loft([(.8, .226, .186, .186), (.9, .204, .165, .168), (1.0, .176, .134, .138), (1.08, .163, .124, .124), (1.16, .168, .131, .126), (1.25, .184, .145, .134), (1.34, .196, .146, .142), (1.4, .172, .12, .128), (1.425, .15, .1, .114)], n + 6, lth)
        s.w = torso
        for i in range(6):
            z = 1.13 + i * .044
            y = lerp(.134, .15, smooth(1.12, 1.3, z)) - .03 * smooth(1.33, 1.42, z)
            for k in (-1, 1):
                s.tube([(-k * .026, y, z), (k * .026, y + .004, z + .036)], .0042, 4, "#c9b48a")
    if g.pads:                                          # overlapping shoulder plates
        for k, q in ((-1, "L"), (1, "R")):
            s.w = lambda p, q=q: {"chest": .45, "upper" + q: .55}
            for i, (dx, dz, r) in enumerate(((.03, -.085, .08), (.022, -.045, .084), (.006, .0, .086))):
                s.ball(T(S[q].x + k * dx, 0, S[q].z + dz, ry=k * 34, s=(r * .82, r * 1.12, r * .7)), mix(g.pads, "#000000", .12 * (i % 2)), 2, .03)
                s.tube([(S[q].x + k * (dx + .052), .09 * math.cos(a), S[q].z + dz - .02 + .01 * math.sin(a * 2)) for a in (.5, 1.1, 1.6, 2.1, 2.7)], .006, 4, "#b98a3a")
    # belt, buckle, collar
    s.w = torso
    s.loft([(1.02, .163, .124, .124), (1.03, .167, .128, .128), (1.065, .165, .126, .125), (1.075, .16, .12, .12)], n + 4, g.belt)
    s.box(T(0, .127, 1.024), (.062, .02, .05), "#d9a441")
    s.box(T(0, .131, 1.034), (.036, .02, .03), g.belt)
    s.tube([(.03, .13, 1.045), (.075, .125, 1.03), (.085, .128, .95)], .012, 4, g.belt)
    if not g.hood and not g.fur:
        s.loft([(1.462, .108, .088, .096), (1.485, .1, .082, .09), (1.5, .086, .07, .08)], n + 2, g.trim)

    # arms ------------------------------------------------------------------------------------
    sl = g.sleeves or g.top
    for k, q in ((-1, "L"), (1, "R")):
        a, b, c = S[q], E[q], H[q]
        ax = (c - a).normalized()

        def armw(p, q=q, a=a, b=b, ax=ax):
            t = (p - a).dot(ax)
            if t < .05:
                return blend("chest", "upper" + q, smooth(-.06, .05, t))
            return blend("upper" + q, "fore" + q, smooth(.215, .325, t))

        s.w = armw
        s.tube([(k * .1, 0, 1.392), (k * .15, 0, 1.397), a + Vector((k * .018, 0, -.012)), a.lerp(b, .3), a.lerp(b, .8), b, b.lerp(c, .3), b.lerp(c, .46)], [.05, .068, .073, .068, .06, .057, .056, .054], n, lambda p, nn: mix(sl, "#000000", .2 * max(0, noise.noise(p * 11))))
        s.tube([b.lerp(c, .42), b.lerp(c, .52)], [.06, .058], n, g.trim)
        if g.bracers:
            s.tube([b.lerp(c, .5), b.lerp(c, .75), b.lerp(c, .97)], [.047, .043, .037], n, g.boots)
            for t in (.6, .72, .84):
                s.tube([b.lerp(c, t), b.lerp(c, t + .05)], .047 - (t - .6) * .02, n, mix(g.boots, "#000000", .4))
        else:
            s.tube([b.lerp(c, .5), b.lerp(c, .98)], [.052, .05], n, sl)
        s.w = one("hand" + q)
        f = (c - b).normalized()
        side = Vector((0, 1, 0))
        up = f.cross(side).normalized()
        B = Matrix((side, up, f)).transposed().to_4x4()
        B.translation = c
        s.tube([(0, 0, -.02), (0, 0, .02)], [.031, .034], 8, g.skin, M=B)
        s.ball(B @ T(0, 0, .052, s=(.045, .024, .052)), g.skin, 2)
        for i in range(4):
            x = -.033 + i * .022
            L = (.05, .062, .065, .054)[i]
            z = .088
            s.tube([(x, 0, z - .015), (x, -.006 * k, z + L * .5), (x, -.022 * k, z + L)], [.0125, .0118, .009], 5, g.skin, M=B)
        s.tube([(.036, 0, .03), (.06, -.008 * k, .058), (.064, -.014 * k, .088)], [.015, .013, .009], 5, g.skin, M=B)
        if g.tool and q == "R":
            tool(s, g.tool, c + f * .07)

    # head ------------------------------------------------------------------------------------
    s.w = lambda p: blend("neck", "head", smooth(1.5, 1.56, p.z))
    s.loft([(1.42, .066, .058, .064), (1.5, .056, .054, .058, 0, .003), (1.58, .055, .05, .058, 0, .008)], n, mix(g.skin, "#8a4a30", .16))
    s.w = one("head")
    HM = T(0, .012, 1.545) @ T(s=g.head) @ T(0, -.012, -1.545)
    face = lambda p, nn: mix(g.skin, "#c4694a", .22 * smooth(.05, .0, abs(abs(p.x) - .062)) * smooth(.045, .0, abs(p.z - 1.645)) * float(p.y > .05))
    s.loft([(1.527, .03, .03, .02, 0, .045), (1.538, .052, .052, .04, 0, .035), (1.565, .076, .078, .062, 0, .018), (1.605, .09, .088, .084, 0, .01), (1.65, .098, .092, .098, 0, .006),
            (1.7, .101, .094, .106, 0, .002), (1.745, .097, .09, .104), (1.785, .08, .073, .086), (1.81, .052, .046, .056), (1.822, .02, .018, .02)], n + 6, face, .015, HM, .94)
    s.add([(-.013, .096, 1.69), (.013, .096, 1.69), (.021, .096, 1.632), (-.021, .096, 1.632), (0, .124, 1.642), (0, .108, 1.688)],
          [(0, 5, 4, 3)[::-1], (1, 2, 4, 5)[::-1], (3, 4, 2)[::-1], (0, 1, 5)[::-1]], mix(g.skin, "#c4694a", .12), HM, "folk", .01)
    for k in (-1, 1):
        if g.glow:
            s.ball(HM @ T(k * .037, .092, 1.674, s=(.02, .01, .012)), g.glow, 1, 0, "glow")
        elif g.patch and k < 0:                          # given to Mimir's well for a drink of wisdom
            s.ball(HM @ T(-.038, .086, 1.671, rz=14, s=(.027, .017, .025)), "#2a211d", 2, var=.03)
            s.tube([(-.099, .012, 1.652), (-.083, .064, 1.66), (-.045, .1, 1.686), (.01, .1075, 1.713), (.062, .088, 1.733), (.095, .03, 1.746)], .0065, 5, "#2a211d", M=HM)
        else:
            s.ball(HM @ T(k * .037, .086, 1.672, rz=-k * 14, s=(.0185, .012, .0118)), "#e4ddd0", 2, var=0)
            s.ball(HM @ T(k * .0365, .0952, 1.672, rz=-k * 14, s=(.0094, .006, .0102)), g.eyes, 2, var=0)
            s.ball(HM @ T(k * .0325, .1005, 1.6765, s=.003), "#ffffff", 1, var=0)
            s.tube([(k * .016, .0985, 1.6865), (k * .037, .1005, 1.6905), (k * .059, .088, 1.684)], [.004, .0052, .003], 4, mix(g.skin, "#5a2f22", .55), M=HM)
        s.tube([(k * .013, .105, 1.6965), (k * .038, .1035, 1.704), (k * .066, .086, 1.698)], [.0062, .0074, .003], 5, mix(g.hair, "#000000", .1), M=HM)
        s.ball(HM @ T(k * .1, -.004, 1.66, rz=k * 18, s=(.013, .024, .034)), mix(g.skin, "#c4694a", .15), 2)
        if g.elf:
            s.cyl(HM @ T(k * .102, -.012, 1.672, rx=26, ry=k * 28), .021, 0, .105, 5, g.skin)
        if g.pods:                                      # some things come along to every realm
            s.ball(HM @ T(k * .1135, .008, 1.658, s=.0115), "#fbfbfb", 1, var=0)
            s.tube([(k * .1145, .012, 1.655), (k * .107, .024, 1.62)], .0055, 5, "#fbfbfb", var=0, M=HM)
    if g.beard != "long":
        s.tube([(-.032, .096, 1.606), (-.016, .104, 1.598), (0, .1065, 1.596), (.016, .104, 1.598), (.032, .096, 1.606)], [.002, .0048, .0055, .0048, .002], 5, "#8d3f35", M=HM)
        s.tube([(-.02, .103, 1.6015), (0, .1075, 1.6), (.02, .103, 1.6015)], [.001, .0036, .001], 4, "#fbf4ea", M=HM)
    hair(s, g, HM)

    # cloak, hood, fur ---------------------------------------------------------------------------
    if g.cloak:
        cols, rws = 19, 10
        zz = [1.38, 1.1, .8]

        def cw(p):
            r = min(2, max(0, sum(p.z < z for z in (1.24, .95))))
            u = min(1.999, max(0, (p.x / (.17 + .22 * (1.4 - p.z)) + 1)))
            i, f = int(u), u % 1
            t = smooth(1.44, 1.34, p.z)
            row = {0: smooth(1.36, 1.14, p.z), 1: smooth(1.06, .84, p.z), 2: 1}[r]
            out = {"chest": 1 - t}
            for b, wt in ((i, 1 - f), (i + 1, f)):
                nxt = min(2, r + 1)
                out[f"cloak{b}{r}"] = out.get(f"cloak{b}{r}", 0) + t * wt * (1 - row if r < 2 else 1)
                if r < 2:
                    out[f"cloak{b}{nxt}"] = out.get(f"cloak{b}{nxt}", 0) + t * wt * row
            return out

        s.w = cw
        for inner in (0, 1):
            vs = []
            for r in range(rws + 1):
                v = r / rws
                z = lerp(1.468, .4, v)
                am = math.radians(lerp(118, 62, smooth(0, .34, v)))
                for i in range(cols):
                    u = i / (cols - 1) * 2 - 1
                    a = u * am
                    fold = .02 * smooth(.08, .7, v) * math.sin(u * 13 + 1)
                    rx = lerp(.13, .235, smooth(0, .12, v)) + .13 * v + fold - .009 * inner
                    ry = lerp(.1, .165, smooth(0, .14, v)) + .115 * v + fold - .009 * inner
                    vs.append((rx * math.sin(a), -ry * math.cos(a), z - .035 * (abs(u) ** 2) * v))
            fs = [(r * cols + i, r * cols + i + 1, (r + 1) * cols + i + 1, (r + 1) * cols + i) for r in range(rws) for i in range(cols - 1)]
            cc = g.lining or mix(g.cloak, "#000000", .45)
            band = lambda p, nn: g.trim2 if .425 < p.z < .455 else mix(g.cloak, "#000000", .3 * max(0, math.sin(math.atan2(p.x, -p.y) * 11)))
            s.add(vs, [f[::-1] for f in fs] if not inner else fs, cc if inner else band)
        s.w = one("chest")
        s.ball(T(.115, .106, 1.405, s=(.036, .016, .036)), "#d9a441", 2)
        s.tube([(.07, .118, 1.43), (.165, .1, 1.375)], .006, 4, "#e9e3d3")
        s.tube([(-.13, .06, 1.44), (-.03, .112, 1.42), (.1, .112, 1.405)], [.018, .022, .02], 5, g.cloak)
    if g.hood == "down":                                # the hoodie, in wool
        s.w = lambda p: blend("chest", "neck", .35)
        hc = lambda p, nn: mix(g.top, "#000000", .16 + .18 * max(0, -nn.z))
        s.tube([(.108 * math.sin(a), .02 - .112 * math.cos(a) * (1.12 if math.cos(a) > 0 else .86), 1.488 + .02 * math.cos(a)) for a in [TAU * i / 16 for i in range(17)]], [.03, .036, .042, .046, .048, .046, .042, .036, .03], 7, hc, caps=False)
        s.ball(T(0, -.135, 1.425, rx=-14, s=(.105, .055, .095)), hc, 2, .06)
        s.tube([(-.075, -.115, 1.5), (0, -.165, 1.515), (.075, -.115, 1.5)], [.022, .034, .022], 7, hc)
        for k in (-1, 1):
            s.tube([(k * .036, .108, 1.462), (k * .044, .137, 1.4), (k * .046, .146, 1.33 + k * .012)], .0055, 5, "#7b6a52")
            s.cyl(T(k * .046, .147, 1.305 + k * .012), .008, .007, .028, 6, "#3c2a1e")
    if g.hood == "up":
        s.w = one("head")
        hc = lambda p, nn: mix(g.cloak or g.top, "#000000", .12 + .2 * max(0, -nn.z))
        vs, m = [], 9
        for r, (y, k) in enumerate(((.125, .92), (.06, 1.1), (-.03, 1.16), (-.1, 1.0), (-.16, .55))):
            for i in range(m):
                a = math.radians(lerp(-35, 215, i / (m - 1)))
                vs.append((math.cos(a) * .125 * k, y - .02 * (math.sin(a) < 0), 1.665 + math.sin(a) * .16 * k))
        fs = [(r * m + i, r * m + i + 1, (r + 1) * m + i + 1, (r + 1) * m + i) for r in range(4) for i in range(m - 1)]
        s.add(vs, fs, hc, HM)
        s.add([(x * .96, y, z * 1.0 - .004) for x, y, z in vs], [f[::-1] for f in fs], mix(g.cloak or g.top, "#000000", .55), HM)
    if g.fur:
        s.w = one("chest")
        for i in range(40):
            a = TAU * i / 40
            for r, (rad, z, L) in enumerate(((.19, 1.41, .1), (.168, 1.452, .1), (.128, 1.49, .09))):
                q = a + r * .1
                p = Vector((rad * 1.12 * math.sin(q), -rad * .82 * math.cos(q), z))
                out = Vector((math.sin(q), -math.cos(q), 0))
                s.tube([p, p + out * L * .55 + Vector((0, 0, .012)), p + out * L * .92 + Vector((0, 0, -.07))], [.026, .023, .003], 5, wob(s, g.fur, .34))
    for it in g.gear:
        gear(s, g, it)

    return finish(s, (g.wide, g.wide, 1), g.s)


def wob(s, c, k):
    return mix(c, "#000000" if s.rng.random() < .5 else "#ffffff", s.rng.uniform(0, k))


def hair(s, g, HM):
    rng, c = s.rng, g.hair
    tone = lambda p, n: mix(c, "#a8754a", .1 + .2 * max(0, n.z) * rng.random())

    def cap(z0, k=1.045, cc=None):
        rings = [(1.61, .092, .02, .092, 0, .004), (1.65, .1, .03, .1, 0, .004), (1.7, .102, .085, .107), (1.745, .099, .092, .105), (1.785, .082, .075, .088), (1.812, .054, .048, .058), (1.826, .02, .018, .02)]
        rings = [r for r in rings if r[0] >= z0]
        s.loft([(r[0], r[1] * k, r[2] * k, r[3] * k, *r[4:]) for r in rings], 18, cc or tone, .05, HM, .94)

    def nape(lo, hi):
        vs = []
        for z, k in ((1.6, .9), (1.63, .98), (1.67, 1.04), (1.715, 1.045)):
            for i in range(13):
                a = math.radians(lerp(8, 172, i / 12))
                vs.append((.1 * k * math.cos(a), .004 - .104 * k * math.sin(a), z))
        s.add(vs, [(r * 13 + i, (r + 1) * 13 + i, (r + 1) * 13 + i + 1, r * 13 + i + 1) for r in range(3) for i in range(12)],
              lambda p, n: mix(lo, hi, smooth(1.59, 1.66, (HM.inverted() @ p).z)), HM, "folk", .05)

    if g.style not in ("quiff", "bald"):
        nape(mix(c, "#000000", .12), c)
    if g.hat in ("helm", "wing"):
        s.lathe(HM @ T(0, .001, 1.705), [(.112, 0), (.116, .012), (.108, .05), (.082, .1), (.04, .132), (.006, .142)], 16, "#8f979f", var=.05)
        s.lathe(HM @ T(0, .001, 1.697), [(.114, 0), (.121, .006), (.121, .03), (.114, .036)], 16, "#c9973a")
        s.box(HM @ T(0, .112, 1.63), (.018, .012, .09), "#c9973a")
        for k in (-1, 1):
            s.tube([(k * .012, .117, 1.7), (k * .04, .12, 1.695), (k * .07, .1, 1.69), (k * .075, .095, 1.665), (k * .045, .112, 1.652), (k * .012, .118, 1.662)], .006, 4, "#c9973a", M=HM)
            if g.hat == "wing":
                for i in range(6):
                    s.tube([(k * .118, .02 - i * .012, 1.715), (k * (.15 + i * .008), -.03 - i * .02, 1.77 + i * .012), (k * (.15 + i * .012), -.09 - i * .022, 1.8 + i * .03)], [.012, .016, .003], 4, "#f4efe4", M=HM)
        s.tube([(0, .1, 1.765), (0, .03, 1.835), (0, -.06, 1.82), (0, -.108, 1.74)], .01, 5, "#c9973a", M=HM)
    if g.hat == "straw":
        s.lathe(HM @ T(0, -.01, 1.745, rx=-6), [(.2, -.012), (.21, .0), (.115, .022), (.1, .07), (.05, .1), (.01, .106)], 18, "#d9b45e", var=.1)
        s.lathe(HM @ T(0, -.01, 1.745, rx=-6), [(.117, .022), (.119, .03), (.112, .046)], 18, g.trim)
    if g.hat == "cap":
        s.lathe(HM @ T(0, -.004, 1.735, rx=-8), [(.112, -.01), (.12, .008), (.112, .03), (.105, .06), (.07, .1), (.02, .12)], 16, g.trim)
        s.lathe(HM @ T(0, -.004, 1.727, rx=-8), [(.114, 0), (.13, .012), (.124, .036), (.112, .034)], 16, g.fur or "#cbb68e", var=.14)
    if g.hat == "flowers":
        for i in range(16):
            a = TAU * i / 16
            s.ball(HM @ T(.108 * math.cos(a), .104 * math.sin(a), 1.765 + .006 * math.sin(i * 2.3), s=.021), ["#f4efe0", "#ee7fa6", "#f2d15c", "#7fae5a"][i % 4], 1, .1)
    if g.hat == "band":
        s.lathe(HM @ T(0, 0, 1.738, rx=-4), [(.106, 0), (.111, .005), (.111, .016), (.106, .02)], 18, "#e0b04a")
        s.ball(HM @ T(0, .105, 1.752, s=(.014, .009, .018)), g.glow or "#8fe3e0", 1)

    if g.hat == "crown":
        C = HM @ T(0, 0, 1.742, rx=-5)
        s.lathe(C, [(.111, 0), (.1165, .004), (.1165, .022), (.111, .026)], 24, "#e0a83a")
        for i in range(12):
            a = TAU * i / 12 + TAU / 4
            h = .062 if i == 0 else .044 if i % 2 == 0 else .028
            s.slab(C @ T(.113 * math.cos(a), .113 * math.sin(a), .02, rz=math.degrees(a) + 90), [(-.02, 0), (.02, 0), (.004, h), (-.004, h)], .008, "#edbd55")
            if i % 2 == 0:
                s.ball(C @ T(.118 * math.cos(a), .118 * math.sin(a), .013, s=.0072), "#2f7a9a" if i else "#a5301f", 1, var=0)

    if g.style == "quiff":                              # faded sides, swept-up top
        fade = mix(g.skin, c, .62)
        cap(1.69, 1.03, lambda p, n: mix(fade, c, smooth(1.735, 1.8, (HM.inverted() @ p).z)))
        nape(mix(c, g.skin, .55), fade)
        for k in (-1, 1):
            s.box(HM @ T(k * .0985, .03, 1.655), (.008, .03, .055), fade)
        for r in range(12):
            y = .085 - r * .0162
            up = lerp(1.0, .42, r / 11)
            for i in range(9):
                x = (i / 8 * 2 - 1) * .074
                z = 1.822 - (x / .078) ** 2 * .036 - max(0, y - .02) ** 2 * 6.0 - max(0, -y - .02) ** 2 * 5.5
                p = Vector((x + rng.uniform(-.006, .006), y, z - .012))
                e = Vector((x * 1.12 + .018 + rng.uniform(-.01, .01), y - .035, z + .05 * up))
                s.tube([p, p.lerp(e, .5) + Vector((-.004, .016 * up, .014 * up)), e, e + Vector((.012, -.05, -.004))], [.015, .0145, .011, .002], 5, tone, M=HM)
    elif g.style != "bald" and g.hat not in ("helm", "wing"):
        cap(1.65, 1.06)
        for i in range(17):                             # fringe
            a = math.radians(lerp(24, 156, i / 16))
            p = Vector((.098 * math.cos(a), .09 * math.sin(a), 1.768))
            s.tube([p + Vector((0, -.02, .02)), p + Vector((p.x * .06, .008, -.018)), p + Vector((p.x * .1, .004, -.045))], [.017, .013, .003], 5, tone, M=HM)
    if g.style in ("long", "loose"):
        s.w = lambda p: {"head": 1} if p.z > 1.6 else {"head": .4, "chest": .6}
        L = .32 if g.style == "long" else .24
        for i in range(27):
            a = math.radians(lerp(-18, 198, i / 26))
            p = Vector((.103 * math.cos(a), -.1 * math.sin(a), 1.71))
            q = p + Vector((p.x * .22, -.035 * math.sin(a), -L * .5))
            s.tube([p + Vector((0, 0, .03)), p.lerp(q, .5), q, q + Vector((p.x * .12, -.03, -L * .5 * rng.uniform(.85, 1.15)))], [.016, .0195, .018, .004], 5, tone, M=HM)
        s.w = lambda p: {"head": 1}
    if g.style in ("braids", "braid"):
        for k in ((-1, 1) if g.style == "braids" else (0,)):
            a = Vector((k * .098, -.03 if k else -.105, 1.66))
            s.w = lambda p: {"head": 1} if p.z > 1.56 else {"head": .3, "chest": .7}
            for j in range(9):
                t = j / 8
                q = a + Vector((k * .03 * math.sin(t * 2), (.085 * math.sin(t * 2.2) if k else -.06 * math.sin(t * 2)), -.36 * t))
                s.ball(HM @ T(*q, rz=j * 40, s=(.026 * (1 - t * .35), .024 * (1 - t * .35), .03)), tone, 1, .15)
            s.cyl(HM @ T(*(q - Vector((0, 0, .03)))), .016, .016, .02, 6, "#d9a441")
        s.w = lambda p: {"head": 1}
    if g.style == "bun":
        s.ball(HM @ T(0, -.12, 1.76, s=(.05, .045, .05)), tone, 2, .15)
    if g.beard:
        n = 15
        L = {"short": .045, "full": .1, "long": .23}[g.beard]
        for i in range(n):
            u = i / (n - 1) * 2 - 1
            a = math.radians(90 - u * 82)
            top = 1.6 + .055 * abs(u) ** 1.6
            p = Vector((.086 * math.cos(a), .004 + .088 * math.sin(a), top - .012))
            k = L * (1 - .55 * abs(u) ** 1.4) * rng.uniform(.85, 1.1)
            e = Vector((p.x * (.72 if L > .06 else .9), p.y + .022, 1.545 - k + .02 * abs(u)))
            s.tube([p, p.lerp(e, .45) + Vector((p.x * .1, .016, 0)), e], [.018, .025, .004], 5, tone, M=HM)
        for k in (-1, 1):
            s.tube([(0, .108, 1.619), (k * .025, .11, 1.612), (k * .052, .094, 1.588)], [.009, .013, .003], 5, tone, M=HM)
        if g.beard == "long":
            for z in (1.43, 1.36):
                s.cyl(HM @ T(0, .12, z), .022, .02, .018, 8, "#d9a441")


def gear(s, g, it):
    H = lambda p: {"hips": 1}
    if it == "sword":
        s.w = H
        a, b = Vector((-.2, .1, 1.0)), Vector((-.262, -.07, .47))
        s.tube([a, a.lerp(b, .5), b], [.026, .024, .014], 6, "#3c2a1e", flat=1.5)
        s.tube([b.lerp(a, .06), b], [.022, .014], 6, "#c9973a", flat=1.5)
        d = (a - b).normalized()
        s.tube([a, a + d * .03], .034, 6, "#c9973a", flat=1.6)
        s.box(Matrix.Translation(a + d * .035) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(), (.12, .03, .022), "#c9973a")
        s.tube([a + d * .05, a + d * .14], .014, 6, "#6b2a1e")
        s.ball(T(*(a + d * .155), s=.024), "#c9973a", 1)
    if it == "axe":                                     # a bearded axe slung across the back
        s.w = lambda p: {"chest": 1}
        a, b = Vector((-.2, -.225, .94)), Vector((.21, -.2, 1.6))
        d = (b - a).normalized()
        s.tube([a, a.lerp(b, .5) + Vector((.012, 0, -.01)), b], [.0155, .0145, .016], 7, "#5a3f2a")
        for t in (.08, .14, .2, .72, .76):
            s.tube([a.lerp(b, t), a.lerp(b, t + .025)], .0195, 7, "#2a1d16")
        B = Matrix.Translation(a.lerp(b, .9)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        s.slab(B, [(-.03, -.035), (.02, -.035), (.1, -.1), (.168, -.12), (.18, .02), (.15, .075), (.08, .04), (.02, .04), (-.03, .04)], .026, "#7f8a92")
        s.slab(B, [(.15, -.115), (.176, -.125), (.192, .02), (.158, .082), (.146, .07), (.17, .015)], .012, "#d3dbe0")
        s.runes(B @ T(.075, -.0145, -.02, ry=90), "au", .05, "#e0b050", "folk")
        s.tube(catmull([(-.17, .05, 1.38), (-.02, .16, 1.24), (.17, .09, 1.06)], 4), .013, 4, "#4a3222", flat=.5)
    if it == "satchel":
        s.w = H
        M = T(.222, .045, .85, rz=80, ry=-5)
        s.box(M, (.2, .085, .16), "#7a5232")
        s.box(M @ T(0, -.012, .075), (.21, .1, .095), "#8d6440")
        s.box(M @ T(0, -.066, .07), (.03, .012, .05), "#d9a441")
        s.w = lambda p: {"chest": 1} if p.z > 1.25 else {"spine": 1} if p.z > 1.08 else {"hips": 1}
        for pts in ([(.2, .1, 1.0), (.09, .14, 1.13), (-.02, .152, 1.28), (-.115, .115, 1.4), (-.13, .02, 1.462)], [(-.13, .02, 1.462), (-.1, -.1, 1.4), (.02, -.12, 1.22), (.14, -.09, 1.08), (.2, 0, 1.0)]):
            s.tube(catmull(pts, 3), .016, 4, "#5b3d28", flat=.5)
    if it == "pouch":
        s.w = H
        s.ball(T(.12, .125, .985, s=(.04, .03, .045)), "#7a5232", 2, .1)
    if it == "keys":
        s.w = H
        for i in range(3):
            s.tube([(-.1 + i * .016, .135, 1.02), (-.1 + i * .02, .14, .93 - i * .012)], .005, 4, "#c9973a")
    if it == "quiver":
        s.w = lambda p: {"chest": 1}
        s.tube([(-.12, -.19, 1.05), (.13, -.17, 1.46)], [.045, .055], 8, "#6b4630")
        for i in range(5):
            s.tube([(.12 + i * .012 - .02, -.17 + (i % 2) * .03, 1.42), (.17 + i * .012 - .02, -.165 + (i % 2) * .03, 1.6)], .006, 4, "#d8c39a")
            s.box(T(.165 + i * .012 - .02, -.165 + (i % 2) * .03, 1.55, ry=17), (.03, .006, .06), "#e9e2d0")
    if it == "shield":
        s.w = lambda p: {"chest": 1}
        s.shield(T(0, -.24, 1.2, rx=88), .33, g.trim, "#e6e0d0")


def tool(s, kind, p):
    wood, steel = "#7a5a3e", "#b4bcc4"
    if kind in ("spear", "staff", "rod", "rake", "gungnir"):
        top = {"spear": 1.35, "staff": .85, "rod": 1.5, "rake": .8, "gungnir": 1.0}[kind]
        s.tube([(p.x, p.y, .02), (p.x, p.y, p.z + top)], [.018, .015 if kind != "rod" else .006], 6, wood)
        q = T(p.x, p.y, p.z + top)
        if kind == "spear":
            s.slab(q, [(-.035, 0), (.035, 0), (.05, .1), (0, .34), (-.05, .1)], .02, steel)
            s.cyl(q @ T(0, 0, -.1), .022, .026, .12, 6, "#c9973a")
        if kind == "gungnir":
            s.slab(q, [(-.03, 0), (.03, 0), (.075, .1), (.05, .17), (0, .42), (-.05, .17), (-.075, .1)], .024, "#d5dbe0")
            s.slab(q, [(-.012, .02), (.012, .02), (.008, .3), (-.008, .3)], .031, "#e0a83a")
            for z in (-.16, -.1, -.04, -.62, -.68):
                s.cyl(q @ T(0, 0, z), .026, .026, .03, 8, "#e0a83a")
        if kind == "staff":
            s.ball(q @ T(0, 0, .05, s=(.05, .05, .07)), "#bfe9ff", 1, 0, "glow")
            for i in range(3):
                a = TAU * i / 3
                s.tube([(0, 0, -.05), (.07 * math.cos(a), .07 * math.sin(a), .03), (.045 * math.cos(a), .045 * math.sin(a), .13)], [.014, .012, .004], 4, wood, M=q)
        if kind == "rake":
            s.box(q @ T(0, 0, -.02), (.42, .04, .04), wood)
            for i in range(6):
                s.tube([(-.18 + i * .072, 0, 0), (-.18 + i * .072, .09, .02)], .01, 4, wood, M=q)
        if kind == "rod":
            s.tube([(0, 0, 0), (0, .7, -.5), (0, .95, -1.9)], .004, 3, "#e8e4d8", M=q)
    if kind in ("hammer", "sickle", "axe"):
        s.tube([p - Vector((0, .1, 0)), p + Vector((0, .3, 0))], .015, 6, wood)
        if kind == "hammer":
            s.box(T(p.x, p.y + .29, p.z - .09), (.075, .08, .18), "#8d949c")
        if kind == "axe":
            s.slab(T(p.x, p.y + .26, p.z, rz=90, ry=0), [(-.04, .02), (.04, .02), (.07, -.16), (-.07, -.16)], .025, steel)
        if kind == "sickle":
            s.tube([(p.x, p.y + .3, p.z), (p.x, p.y + .45, p.z - .06), (p.x, p.y + .5, p.z - .2), (p.x, p.y + .4, p.z - .32)], [.014, .016, .014, .003], 4, steel)
    if kind == "mug":
        s.mug(T(p.x, p.y + .05, p.z - .08), 1.0)
    if kind == "bow":
        s.tube([(p.x, p.y - .16, p.z + .62), (p.x, p.y + .04, p.z + .36), (p.x, p.y + .06, p.z), (p.x, p.y + .04, p.z - .36), (p.x, p.y - .16, p.z - .62)], [.008, .016, .02, .016, .008], 6, wood)
        s.tube([(p.x, p.y - .16, p.z + .62), (p.x, p.y - .16, p.z - .62)], .003, 3, "#efe9da")


# ---------------------------------------------------------------------------- four legs
def beast(name, L=1.0, H=.62, r=.24, leg=.055, neck=(.2, .22), nr=.12, muz=.2, hs=.13, c="#8a6a48", belly=None, face=None, legc=None, hoof="#2a2320",
          horns=None, wool=None, tail=.3, mane=None, ears=.09, s=1.0, seed=4, glow=None, bristle=None, spots=None):
    top = H + r * .55
    nk = Vector((0, L * .46, top - r * .1))
    hd = nk + Vector((0, neck[0], neck[1]))
    J = {"body": (None, (0, 0, H)), "neck": ("body", nk), "head": ("neck", hd), "tail": ("body", (0, -L * .5, top - r * .2))}
    lx, ly = r * .58, L * .37
    for a, y in (("F", ly), ("B", -ly)):
        for k, q in ((-1, "L"), (1, "R")):
            J["leg" + a + q] = ("body", (k * lx, y, H))
            J["shank" + a + q] = ("leg" + a + q, (k * lx, y, H * .48))
    b = Body(name, J, seed)
    belly, face, legc = belly or mix(c, "#ffffff", .25), face or c, legc or c
    hide = lambda p, n: mix(mix(c, belly, smooth(-.2, -.85, n.z)), spots or c, float(noise.noise(p * 3.1 + Vector((seed, 0, 0))) > .12)) if spots else mix(c, belly, smooth(-.2, -.85, n.z))
    b.w = lambda p: {"body": 1 - smooth(L * .36, L * .52, p.y) * .4, "neck": smooth(L * .36, L * .52, p.y) * .4}
    b.tube([(0, -L * .54, H + r * .15), (0, -L * .44, H + r * .12), (0, -L * .2, H + r * .02), (0, L * .1, H), (0, L * .36, H + r * .06), (0, L * .5, H + r * .22)], [r * .4, r * .82, r * .95, r * 1.0, r * .93, r * .5], 12, hide)
    if wool:
        for i in range(46):
            a, y = b.rng.uniform(0, TAU), b.rng.uniform(-L * .5, L * .46)
            k = r * (.98 - (y / L) ** 2 * .9)
            b.ball(T(k * math.cos(a), y, H + r * .1 + k * .92 * math.sin(a), s=r * b.rng.uniform(.3, .42)), wob(b, wool, .1), 1, .2)
    b.w = lambda p: {"neck": 1} if (p - nk).length < (p - hd).length else {"neck": .4, "head": .6}
    b.tube([nk - Vector((0, L * .12, r * .35)), nk, hd], [nr * 1.5, nr * 1.2, nr * .9], 9, c if not wool else wool)
    if mane:
        for i in range(12):
            t = i / 11
            p = nk.lerp(hd, t) + Vector((0, -nr * .95, nr * .55))
            b.tube([p, p + Vector((b.rng.uniform(-.05, .05), -.06, .07)), p + Vector((b.rng.choice((-1, 1)) * .07, -.12, -.09))], [.03, .032, .006], 4, mane)
    if bristle:
        b.w = lambda p: {"body": 1}
        for i in range(16):
            y = lerp(-L * .45, L * .5, i / 15)
            b.cyl(T(0, y, H + r * .92 - abs(y) * .1, rx=30), .03, 0, .15, 4, bristle)
    b.w = lambda p: {"head": 1}
    b.ball(T(hd.x, hd.y + hs * .3, hd.z, s=(hs * .82, hs * 1.05, hs * .95)), face, 2, .04)
    b.tube([hd + Vector((0, hs * .8, -hs * .1)), hd + Vector((0, hs * .8 + muz * .6, -hs * .34)), hd + Vector((0, hs * .8 + muz, -hs * .5))], [hs * .66, hs * .5, hs * .4], 9, mix(face, "#ffffff", .1))
    b.ball(T(0, hd.y + hs * .85 + muz, hd.z - hs * .42, s=(hs * .26, hs * .12, hs * .18)), "#241c1a", 1)
    for k in (-1, 1):
        b.ball(T(k * hs * .7, hd.y + hs * .75, hd.z + hs * .22, s=hs * .15), glow or "#17110e", 1, 0, "glow" if glow else "folk")
        b.tube([(k * hs * .6, hd.y - hs * .05, hd.z + hs * .6), (k * (hs * .8 + ears * .5), hd.y - hs * .15, hd.z + hs * .75 + ears * .4), (k * (hs * .85 + ears), hd.y - hs * .1, hd.z + hs * .7 + ears * (.8 if glow or name == "wolf" else .1))],
               [ears * .3, ears * .34, .004], 5, face, flat=.5)
        base = Vector((k * hs * .4, hd.y + hs * .1, hd.z + hs * .75))
        if horns == "ram":
            b.tube([base + Vector((k * .09 * (1 - math.cos(t)) + k * .02, -.09 * math.sin(t), .05 * math.sin(t) - .02 * t)) for t in [i * .62 for i in range(8)]], [.034, .03, .024, .006], 6, "#cfc0a0")
        if horns == "goat":
            b.tube([base, base + Vector((k * .03, -.05, .16)), base + Vector((k * .09, -.17, .25)), base + Vector((k * .13, -.28, .23))], [.03, .026, .018, .004], 6, "#b9aa8c")
        if horns == "cow":
            b.tube([base, base + Vector((k * .14, 0, .03)), base + Vector((k * .24, .05, .12)), base + Vector((k * .25, .08, .22))], [.035, .032, .022, .004], 7, "#e6dcc2")
        if horns == "antler":
            P = [base, base + Vector((k * .1, -.1, .2)), base + Vector((k * .24, -.12, .42)), base + Vector((k * .22, -.02, .68))]
            b.tube(P, [.026, .022, .018, .005], 6, "#d8c7a2")
            for q, d in ((1, (.02, .17, .12)), (2, (.12, .12, .14)), (2, (-.1, .1, .22))):
                b.tube([P[q], P[q] + Vector((k * d[0], d[1], d[2]))], [.016, .004], 5, "#d8c7a2")
        if horns == "tusk":
            b.tube([(k * hs * .4, hd.y + hs * .8 + muz * .7, hd.z - hs * .5), (k * hs * .72, hd.y + hs * .9 + muz * .8, hd.z - hs * .3), (k * hs * .66, hd.y + hs * .9 + muz * .7, hd.z + hs * .05)], [.018, .016, .003], 5, "#f3ead2")
    if horns == "goat":
        b.tube([hd + Vector((0, hs * .9, -hs * .7)), hd + Vector((0, hs * .8, -hs * 1.7))], [.03, .005], 5, mix(face, "#ffffff", .3))
    for a, y in (("F", ly), ("B", -ly)):
        for k, q in ((-1, "L"), (1, "R")):
            up, lo = "leg" + a + q, "shank" + a + q
            b.w = lambda p, up=up, lo=lo: {up: smooth(H * .42, H * .56, p.z), lo: 1 - smooth(H * .42, H * .56, p.z)}
            back = -.02 if a == "B" else 0
            b.tube([(k * lx * .5, y, H + r * .5), (k * lx * .86, y, H + r * .12), (k * lx, y + back, H * .74), (k * lx, y + back * 2, H * .48), (k * lx, y + back, H * .24), (k * lx, y, .05)], [leg * 1.1, leg * 2.2, leg * 1.75, leg * 1.15, leg * .9, leg * .85], 8, legc)
            b.cyl(T(k * lx, y + leg * .2, 0), leg * 1.15, leg * .95, .07, 7, hoof)
    b.w = lambda p: {"tail": 1}
    t0 = Vector(J["tail"][1])
    if tail:
        bush = name in ("wolf", "horse")
        b.tube([t0, t0 + Vector((0, -tail * .35, -tail * .1)), t0 + Vector((0, -tail * .55, -tail * .55)), t0 + Vector((0, -tail * .55, -tail))], [leg * .7, leg * (1.5 if bush else .6), leg * (1.6 if bush else .5), .008 if bush else leg * .8], 6, mane or c)
    return finish(b, (1, 1, 1), s)


# ------------------------------------------------------------------------- to one mesh
def finish(s, sc, k):
    s.scale = Vector((sc[0] * k, sc[1] * k, sc[2] * k))
    return s


def to_objects(s):
    objs = s.objects()
    for ob in objs:
        me = ob.data
        key = ob.name.split(".")[0]
        me.transform(Matrix.Diagonal((*s.scale, 1)))
        for b in s.joints:
            ob.vertex_groups.new(name=b)
        for i, w in enumerate(s.weights[key]):
            tot = sum(w.values())
            for b, v in w.items():
                if v > .004:
                    ob.vertex_groups[b].add([i], v / tot, "REPLACE")
    return objs


def rig(s, objs):
    arm = bpy.data.armatures.new(s.id)
    ao = bpy.data.objects.new(s.id, arm)
    bpy.context.scene.collection.objects.link(ao)
    bpy.context.view_layer.objects.active = ao
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (parent, p) in s.joints.items():
        b = arm.edit_bones.new(name)
        b.head = Vector(p) * s.scale
        b.tail = b.head + Vector((0, .1, 0))
        b.roll = 0
        if parent:
            b.parent = arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for ob in objs:
        ob.parent = ao
        ob.modifiers.new("rig", "ARMATURE").object = ao
    return ao


CAST = {
    # Awen, going by his own memoji: short brown quiff, no beard, and that yellow hoodie, now in wool
    "hero": lambda: person("hero", style="quiff", top="#b07d1c", trim="#6a4a22", trim2="#c9b48a", cloak="#6d2017", lining="#33201c", hood="down", fur="#5d4d40", vest="#4a3222", pads="#5a3d29", gear=("axe", "sword", "satchel"), pods=True, n=18, pants="#33302f", wrap="#6e604a", boots="#3d2a1e", head=1.08, seed=7),
    "farmer": lambda: person("farmer", style="short", hair="#8a5a30", beard="full", top="#6f8a5a", trim="#e0c27a", trim2="#5a3a24", hat="straw", tool="rake", bracers=False, seed=11, skin="#e2b48e"),
    "weaver": lambda: person("weaver", style="braids", hair="#c98f45", top="#3f6f86", trim="#e6d9b8", trim2="#a5301f", dress=True, apron="#a5402c", bracers=False, seed=13, skin="#edc6a4", wide=.93, s=.95, gear=("keys",)),
    "fisher": lambda: person("fisher", style="short", hair="#6b4630", beard="short", top="#8c4a35", trim="#e6d9b8", hat="cap", tool="rod", seed=17, gear=("pouch",)),
    "einherji": lambda: person("einherji", style="long", hair="#b57a3a", beard="full", top="#8f979f", trim="#c9973a", trim2="#6b2a1e", mail=True, hat="helm", tool="spear", cloak="#2f5a73", wide=1.12, s=1.06, gear=("sword",), sleeves="#7d2f22", pads="#4a3a30", fur="#6a5a4a", seed=19),
    "odin": lambda: person("odin", style="long", hair="#c3c8cd", beard="long", top="#2c4263", trim="#d9a441", trim2="#efe6cf", cloak="#1f3350", lining="#8a2f22", fur="#7d848c", hat="crown", patch=True,
                           tool="gungnir", wide=1.16, n=18, head=1.06, pads="#c08c34", seed=79, skin="#ddb08e", eyes="#3f8fc4", pants="#33363f", wrap="#8c7a5c", boots="#4a3226", sleeves="#33507a"),
    "drinker": lambda: person("drinker", style="long", hair="#7a3f22", beard="long", top="#8a3b2a", trim="#c9973a", trim2="#2f3a44", tool="mug", wide=1.15, s=1.04, gear=("pouch",), seed=23, fur="#6d5a48"),
    "valkyrie": lambda: person("valkyrie", style="braid", hair="#e2bd6e", top="#c7cdd2", trim="#c9973a", trim2="#f4efe4", mail=True, hat="wing", tool="spear", cloak="#f1ece0", lining="#cdb98a", wide=.95, s=1.04, sleeves="#efe7d6", seed=29, skin="#eec9a8"),
    "harvester": lambda: person("harvester", style="loose", hair="#a8632c", top="#e9dfc4", trim="#c9762a", trim2="#5f8038", dress=True, apron="#7d9c3c", hat="flowers", tool="sickle", bracers=False, wide=.93, s=.96, seed=31, skin="#d99f74"),
    "merchant": lambda: person("merchant", style="short", hair="#2c2320", beard="short", top="#2f7a78", trim="#e0a83a", trim2="#efe3c4", cloak="#c9762a", hat="cap", fur="#cbb68e", gear=("satchel",), wide=1.14, seed=37, skin="#b87d55"),
    "elf": lambda: person("elf", style="long", hair="#f1e6cf", top="#dfe6f2", trim="#b48be0", trim2="#ffffff", dress=True, elf=True, hat="band", cloak="#b9a3dc", lining="#efe2f4", bracers=False, wide=.88, s=1.08, tool="staff", eyes="#5a7fd0", seed=41, skin="#f3dccb"),
    "elfa": lambda: person("elfa", style="long", hair="#e79fb8", top="#f7d9e0", trim="#e0a83a", trim2="#ffffff", dress=True, elf=True, hat="flowers", bracers=False, wide=.86, s=1.02, eyes="#4f9a6e", seed=43, skin="#f6dfd2"),
    "dwarf": lambda: person("dwarf", style="short", hair="#b3482a", beard="long", top="#5d4a6a", trim="#e0a83a", trim2="#3a2f45", apron="#6b4630", tool="hammer", wide=1.3, s=.74, head=1.3, seed=47, skin="#c98f6c"),
    "dwarfb": lambda: person("dwarfb", style="bald", hair="#d8d2c4", beard="long", top="#3f5a5e", trim="#e0a83a", trim2="#24343a", apron="#54382a", tool="hammer", wide=1.34, s=.7, head=1.34, seed=53, skin="#d8a17c"),
    "wayfarer": lambda: person("wayfarer", style="short", hair="#4a3426", top="#5f7f93", trim="#e9f1f4", trim2="#a5301f", cloak="#e4ebee", lining="#8aa0ad", hood="up", fur="#f2f6f8", gear=("satchel",), tool="staff", seed=59, skin="#d8a888"),
    "skadi": lambda: person("skadi", style="braid", hair="#26272e", top="#4b6076", trim="#dfe8ee", trim2="#8a3b2a", fur="#dfe4e6", gear=("quiver",), tool="bow", wide=.96, s=1.12, seed=61, skin="#e3c1a8", eyes="#5a8fb0"),
    "sentinel": lambda: person("sentinel", style="bald", hair="#1a1214", top="#2e2529", trim="#ff7a2a", trim2="#6b2412", mail=True, hat="helm", tool="spear", cloak="#5a1c10", lining="#ff6a1a", wide=1.25, s=1.5, glow="#ffb04a", skin="#3a2a2a", boots="#1e181a", pants="#241c1f", wrap="#3a2a2a", seed=67),
    "modgud": lambda: person("modgud", style="long", hair="#1f2126", top="#5c6a72", trim="#9fe8cf", trim2="#2b2d36", dress=True, cloak="#2c313b", lining="#4f7a70", hood="up", tool="staff", bracers=False, wide=.92, s=1.1, eyes="#7dffce", seed=71, skin="#cfd6d2"),
    "shade": lambda: person("shade", style="loose", hair="#a9d8c8", top="#a9cfc4", trim="#c9efe2", trim2="#a9cfc4", dress=True, bracers=False, skin="#b9dfd3", hood="up", glow="#dffff2", boots="#8fb5aa", pants="#8fb5aa", wrap="#8fb5aa", belt="#9cc6ba", seed=73),
    "sheep": lambda: beast("sheep", .82, .5, .25, .04, (.13, .12), .09, .11, .1, c="#efe8d8", face="#3a302c", legc="#3a302c", wool="#f1ebdd", tail=.14, horns="ram"),
    "goat": lambda: beast("goat", .86, .62, .2, .04, (.14, .26), .085, .14, .1, c="#cfc2ab", belly="#f3ede0", legc="#8a755c", tail=.13, horns="goat", spots="#6b513c"),
    "deer": lambda: beast("deer", 1.05, .92, .21, .04, (.2, .42), .085, .16, .1, c="#b98d68", belly="#f3e6d6", legc="#9a7352", tail=.14, horns="antler"),
    "wolf": lambda: beast("wolf", 1.05, .66, .2, .045, (.2, .16), .115, .2, .12, c="#5c6670", belly="#c9d0d4", legc="#6f7a84", tail=.5, glow="#ffcf5a", hoof="#2b2f35"),
    "horse": lambda: beast("horse", 1.35, 1.02, .28, .055, (.28, .5), .13, .28, .14, c="#a9743f", belly="#c99a62", legc="#7a5030", tail=.7, mane="#efe0bf"),
    "boar": lambda: beast("boar", 1.0, .5, .27, .045, (.16, .02), .17, .26, .15, c="#8a5a34", belly="#a9794c", tail=.2, horns="tusk", bristle="#e8b84a"),
    "cow": lambda: beast("cow", 1.5, .95, .4, .075, (.26, .12), .2, .26, .19, c="#e9ecec", belly="#ffffff", face="#dfe5e6", legc="#cfd8da", tail=.75, horns="cow", spots="#8fa6b3"),
}


def run(argv):
    """npm run world -- folk [name ...]"""
    pick = [a for a in argv if a in CAST] or list(CAST)
    if "--preview" in argv:
        reset()
        few = len(pick) < 4
        gap = 1.25 if few else 1.15
        for i, k in enumerate(pick):
            for j, ang in enumerate((180, 0)):
                x = (i * 2 + j - (len(pick) * 2 - 1) / 2) * gap if few else (i - (len(pick) - 1) / 2) * gap
                s = CAST[k]()
                for ob in to_objects(s):
                    ob.matrix_world = T(x, 0, 0 if few else -j * 2.3, rz=ang + 24)
        world_sky("#cdd6d8", "#eef1f1", 1)
        w = len(pick) * (2 if few else 1) * gap + .3
        h = 2.2 if few else 4.6
        z = .95 if few else -.2
        px = min(2000, int(1100 * w / h))
        render(os.path.join(RAW, "folk.png"), (0, -14, z + .3), (0, 0, z), 36 * 14 / max(w, h), (px, int(px * h / w)), ((.5, -.6, .7), "#fff0d8", 3), 32)
        return
    for k in pick:
        reset()
        s = CAST[k]()
        objs = to_objects(s)
        bake(objs, 96, floor=.4)
        finalize(objs)
        ao = rig(s, objs)
        export([ao, *objs], os.path.join(RAW, "folk", f"{k}.glb"), skins=True)
        print(f"## folk/{k}: {sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)} tris")

