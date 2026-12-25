"""Huginn. Rigid parts with pivots at the joints, so the web side can animate him."""
from common import *

CUSTOM_EXPORT = True
BLK, BLUE, VIO = "#1a2130", "#2c4058", "#3a3552"


class Parts:
    id, cam = "raven", dict(eye=(2.6, 2.7, 1.5), at=(0, 0, .05), lens=40, low="#cdd6d8", high="#e8ecec", sky=1, sun=((.5, .5, .7), "#fff0d8", 3))

    def __init__(self):
        self.p = {}

    def part(self, name, pivot=(0, 0, 0)):
        s = Stage(name, seed=len(self.p) + 3)
        self.p[name] = (s, Vector(pivot))
        return s

    def objects(self):
        out = []
        for name, (s, pv) in self.p.items():
            for o in s.objects():
                o.data.transform(Matrix.Translation(-pv))
                o.location = pv
                o.name = f"{name}__{o.name.split('.')[0]}"
                out.append(o)
        return out


def feather(s, M, L, w, c, tip=.5):
    vs = [(-w * .3, 0, 0), (w * .3, 0, 0), (w * .5, L * .55, .012), (w * .34, L * .86, 0), (0, L, -.01), (-w * .34, L * .86, 0), (-w * .5, L * .55, .012)]
    cc = lambda p, n: mix(c, BLUE, s.rng.uniform(0, tip))
    s.add(vs, [(0, 1, 2, 3, 4, 5, 6)], cc, M, "raven", .1)
    s.add([(x, y, z - .012) for x, y, z in vs], [(6, 5, 4, 3, 2, 1, 0)], cc, M, "raven", .1)


def build():
    R = Parts()
    b = R.part("body")
    shade = lambda p, n: mix(mix(BLK, BLUE, max(0, n.z) * .8), VIO, max(0, -n.y) * .4)
    b.tube([(0, -.62, .05), (0, -.42, .03), (0, -.14, 0), (0, .12, .01), (0, .34, .08), (0, .5, .17)], [.07, .17, .255, .27, .215, .15], 9, shade, "raven", .1)
    b.tube([(0, .4, .11), (0, .455, .145)], [.2, .185], 9, "#a5301f", "raven", 0)         # Odin's red thread
    h = R.part("head", (0, .5, .17))
    h.ball(T(0, .6, .25, s=(.15, .19, .155)), shade, 2, .04, "raven")
    h.tube([(0, .74, .26), (0, .9, .245), (0, 1.04, .19)], [.072, .055, .012], 6, "#2b2d33", "raven", flat=1.15)
    h.tube([(0, .72, .2), (0, .86, .195), (0, .95, .185)], [.05, .035, .008], 5, "#212329", "raven")
    for k in (-1, 1):
        h.ball(T(k * .125, .665, .29, s=.028), "#ffd27a", 1, 0, "glow")
        for i in range(3):
            feather(h, T(k * .05 * i, .56 - i * .02, .1, rx=-150 + i * 6, rz=k * 10 * i), .22, .09, BLK)
    t = R.part("tail", (0, -.55, .05))
    for i in range(-3, 4):
        feather(t, T(i * .025, -.5, .06 - abs(i) * .008, rz=180 - i * 9), .62 - abs(i) * .045, .15, BLK)
    for k, side in ((-1, "L"), (1, "R")):
        sh, wr = Vector((k * .17, .16, .13)), Vector((k * .78, .3, .15))
        w = R.part("wing" + side, sh)
        w.tube([sh, sh.lerp(wr, .5) + Vector((0, .05, .02)), wr], [.075, .055, .04], 5, BLK, "raven")
        for i in range(7):
            q = sh.lerp(wr, i / 6.5)
            feather(w, T(q.x, q.y + .02, q.z - .004 * i, rz=180 + k * (4 + i * 2)), .6 - .012 * i, .17, BLK)
            feather(w, T(q.x, q.y + .03, q.z + .018, rz=180 + k * (4 + i * 2)), .3, .17, BLUE)
        o = R.part("tip" + side, wr)
        tp = Vector((k * 1.12, .28, .14))
        o.tube([wr, tp], [.04, .02], 5, BLK, "raven")
        for i in range(8):
            u = i / 7
            q = wr.lerp(tp, u)
            feather(o, T(q.x, q.y, q.z - .003 * i, rz=180 + k * lerp(18, 86, u ** .9)), lerp(.58, .74, math.sin(u * 2.2)), .125, BLK)
            if i < 5:
                feather(o, T(q.x, q.y + .015, q.z + .016, rz=180 + k * lerp(18, 60, u)), .27, .13, BLUE)
        f = R.part("fold" + side, (k * .2, .2, .1))
        for i in range(6):
            feather(f, T(k * (.2 - i * .022), .27 - i * .07, .2 - i * .022, rx=-5 - i, ry=k * (60 + i * 3), rz=180 - k * (8 - i)), .78 + i * .02, .17, [BLK, BLUE, BLK][i % 3])
        l = R.part("leg" + side, (k * .1, -.02, -.2))
        l.tube([(k * .1, -.02, -.14), (k * .105, -.05, -.3)], [.06, .03], 5, BLK, "raven")
        l.tube([(k * .105, -.05, -.3), (k * .11, .0, -.45)], .018, 4, "#34343a", "raven")
        for a in (-26, 0, 26, 180):
            l.tube([(k * .11, 0, -.45), (k * .11 + .13 * math.sin(math.radians(a)), .13 * math.cos(math.radians(a)), -.462)], [.016, .008], 4, "#34343a", "raven")
    return R


def after(R):
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    export(objs, os.path.join(RAW, "raven.glb"))
