"""Yggdrasil. Nine limbs and roots, each cradling a world."""
from common import *

CUSTOM_EXPORT = False
# Blender coordinates; -y faces the visitor. Mirrored in src/content.ts.
SPOTS = {
    "asgard": (0, -2.5, 25.6), "vanaheim": (-13, -4, 17.2), "alfheim": (13, -4, 17.2),
    "midgard": (0, -8, 9.2), "jotunheim": (-14.6, .5, 8), "svartalfheim": (14.6, .5, 7.6),
    "niflheim": (-10.6, -2.4, -1.2), "muspelheim": (10.6, -2.4, -1.6), "helheim": (0, -6, -4.6),
}
RAD = 3.6


def build():
    s = Stage("hub", 20, 5)
    bark, moss = "#6d6055", "#868a63"
    bc = lambda p, n: mix(mix(bark, "#463c36", .5 - noise.noise(p * .35)), moss, smooth(.35, .9, n.z) * .55)

    def limb(pts, r0, r1, n=9, k=6):
        P = catmull(pts, k)
        N = len(P)
        P = [p + Vector((noise.noise(p * .4), noise.noise(p * .4 + Vector((9, 0, 0))), noise.noise(p * .4 + Vector((0, 9, 0))))) * r0 * .45 for p in P]
        s.tube(P, [lerp(r0, r1, (i / (N - 1)) ** .75) * (1 + .16 * noise.noise(p * .9)) for i, p in enumerate(P)], n, bc, var=.12, twist=.1)
        return P

    # trunk: several stems grown into one another
    for i in range(6):
        a = TAU * i / 6
        ca, sa = math.cos(a), math.sin(a)
        limb([(ca * 3.6, sa * 3.2, -3.5), (ca * 1.9, sa * 1.8, 1), (math.cos(a + .7) * 1.25, math.sin(a + .7) * 1.2, 7), (math.cos(a + 1.5) * 1.1, math.sin(a + 1.5) * 1.1, 13), (math.cos(a + 2.1) * 1.5, math.sin(a + 2.1) * 1.4, 18.5)], 1.75, .7, 9, 7)

    starts = {"asgard": (0, .4, 16), "vanaheim": (-.8, 0, 12), "alfheim": (.8, 0, 12.4), "midgard": (0, -.8, 6), "jotunheim": (-1, 0, 4.8), "svartalfheim": (1, 0, 4.4),
              "niflheim": (-1.6, -.6, .4), "muspelheim": (1.6, -.6, .2), "helheim": (0, -1.6, -.4)}
    limbs = {}
    for k, (x, y, z) in SPOTS.items():
        a = Vector(starts[k])
        b = Vector((x, y, z - 2.35))
        out = Vector((x - a.x, y - a.y, 0))
        up = k in ("asgard", "vanaheim", "alfheim")
        m1 = a + out * .38 + Vector((0, 0, .4 if up else -.9))
        m2 = a + out * .78 + Vector((0, 0, (b.z - a.z) * (.55 if up else .92) - (0 if up else .8)))
        limbs[k] = limb([a, m1, m2, b], 1.25 if k != "midgard" else 1.0, .5, 9, 6)
        for i in range(5):                                        # fingers of wood holding the island
            q = TAU * i / 5 + .5
            c, d = math.cos(q), math.sin(q)
            limb([b - Vector((0, 0, .2)), b + Vector((c * 1.5, d * 1.5, .15)), b + Vector((c * 2.75, d * 2.75, 1.15)), b + Vector((c * 3.25, d * 3.25, 2.1))], .36, .09, 6, 4)

    # roots running down into the mist
    for i in range(11):
        a = TAU * i / 11 + .2
        r = s.rng.uniform(5, 11)
        limb([(math.cos(a) * 2.4, math.sin(a) * 2.2, -1.5), (math.cos(a) * r * .55, math.sin(a) * r * .55, -5), (math.cos(a + .3) * r, math.sin(a + .3) * r, -10), (math.cos(a + .5) * r * 1.2, math.sin(a + .5) * r * 1.2, -17)], .95, .12, 7, 5)

    # crown
    leafs = ["#a8432c", "#c0602f", "#cf8b3c", "#8e3a2e", "#d6a24c"]
    tips = []
    for i in range(27):
        a = TAU * i / 27 + s.rng.uniform(-.1, .1)
        back = .5 + .5 * math.sin(a)                              # fuller behind the worlds than in front
        r = s.rng.uniform(6, 11) + 4.5 * back
        z = s.rng.uniform(16.5, 22.5) - r * .1 + 1.2 * back
        P = limb([(math.cos(a) * .9, math.sin(a) * .9, s.rng.uniform(12, 16.5)), (math.cos(a) * r * .45, math.sin(a) * r * .45, z - 2.4), (math.cos(a) * r, math.sin(a) * r, z)], .5, .09, 6, 5)
        tips += [(P[-1], 1.0), (P[-3], .95), (P[-5], .85), (P[-7], .7)]
    keep = [Vector(p) for p in SPOTS.values()]

    def clear(q, r):                    # keep leaves out of the worlds, and out of the view towards them
        for p in keep:
            if -2.2 - r < q.z - p.z < 3.6 + r and abs(q.x - p.x) < RAD + r and q.y - r < p.y + RAD:
                return False
        return True


    def tuft(q, r):
        c = s.rng.choice(leafs)
        s.crown(T(*q, rz=s.rng.uniform(0, 360), s=(r, r, r * .62)), lambda p, nn, c=c: mix(mix(c, "#3c1f22", .38), mix(c, "#ffe3a8", .16), nn.z * .5 + .5), c)

    for t, k in tips * 3:
        r = s.rng.uniform(.75, 1.7) * k
        q = Vector(t) + Vector((s.rng.uniform(-1.5, 1.5), s.rng.uniform(-1.5, 1.5), s.rng.uniform(-.3, 1.2)))
        if clear(q, r) and not (q.y < -4 and q.z < 15.5):
            tuft(q, r)
    for k in ("vanaheim", "alfheim", "jotunheim", "svartalfheim", "niflheim", "muspelheim"):    # sprigs growing on the limbs
        P = limbs[k]
        for i in range(5):
            q = P[s.rng.randrange(5, 13)] + Vector((s.rng.uniform(-.3, .3), s.rng.uniform(-.3, .3), .55))
            tuft(q, s.rng.uniform(.4, .8))

    # Ratatoskr, who carries messages up and down the trunk
    M = T(3.1, -3.15, 4.35, rz=-150, rx=6, s=.62)
    fur = "#b8502a"
    s.ball(M @ T(0, 0, .55, ry=0, s=(.42, .5, .62)), fur, 2, .04, "messenger")
    s.ball(M @ T(0, .08, 1.3, s=(.34, .4, .34)), fur, 2, .03, "messenger")
    s.ball(M @ T(0, .4, 1.22, s=(.17, .2, .15)), "#e9c9a4", 1, 0, "messenger")
    s.ball(M @ T(0, .38, .55, s=(.28, .2, .42)), "#e9c9a4", 1, 0, "messenger")
    for k in (-1, 1):
        s.cyl(M @ T(k * .2, 0, 1.55, ry=k * 12), .12, 0, .42, 4, fur, "messenger")
        s.ball(M @ T(k * .2, .36, 1.4, s=.06), "#1a1512", 1, 0, "messenger")
        s.tube([(k * .3, .15, .85), (k * .24, .5, .8)], [.1, .07], 4, fur, "messenger", M=M)
        s.ball(M @ T(k * .3, .2, .1, s=(.17, .34, .13)), fur, 1, 0, "messenger")
    s.tube(catmull([(0, -.4, .15), (0, -.95, .4), (0, -1.1, 1.2), (0, -.75, 1.9), (0, -1.1, 2.4), (0, -1.45, 2.2)], 3), [.12, .32, .42, .4, .3, .06], 7, lambda p, n: mix(fur, "#d98a4c", s.rng.random() * .6), "messenger", M=M)
    s.box(M @ T(0, .62, .62, rx=18), (.5, .06, .36), "#efe9d6", "messenger")
    s.cyl(M @ T(0, .7, .74, rx=108), .07, .07, .05, 7, "#a5301f", "messenger")

    s.cam = dict(eye=(0, -58, 13), at=(0, 0, 10.2), lens=34, low="#dfe5e4", high="#b7c6cc", sky=1.05, sun=((.45, .6, .5), "#fff0d2", 2.4))
    return s


def after(st):
    import json
    with open(os.path.join(WORLD, "hub.json"), "w") as f:
        json.dump({k: [v[0], v[2], -v[1]] for k, v in SPOTS.items()} | {"messenger": web((3.1, -3.15, 5.1)), "crowns": [[*web(c[:3]), *c[3:]] for c in st.meta["crowns"]]}, f)
