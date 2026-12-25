"""The rock at the front of the picture, where the traveller stands and looks up at the tree."""
from common import *


def run(argv):
    s = Stage("ledge", 4, 21)
    s.height = lambda x, y: 0
    stone = lambda p, n: mix(mix("#5d6266", "#494d52", .5 + noise.noise(p * .9)), "#7f8a5c", smooth(.5, .9, n.z) * smooth(-.4, -.05, p.z) * (.55 + noise.noise(p * 1.7)))
    # a crag of stacked blocks; the top is level under his feet
    for x, y, z, r, h in ((0, 0, -.62, 1.25, .8), (-1.1, -.5, -.95, 1.1, .75), (1.2, -.35, -1.0, 1.15, .7), (.35, -1.1, -1.25, 1.35, .8), (-.6, .7, -1.2, 1.05, .8), (.9, .6, -1.35, .95, .8),
                          (0, -.4, -2.2, 1.9, 1.2), (-1.7, -.9, -2.0, 1.2, 1.0), (1.8, -.7, -2.1, 1.25, 1.0), (0, -.5, -3.8, 2.4, 1.6), (0, -.4, -5.8, 2.6, 2.0)):
        s.ball(T(x, y, z, rz=s.rng.uniform(0, 360), s=(r, r * .85, h)), stone, 2, .22, "matte", .08)
    s.cyl(T(0, 0, -.3, rz=12), 1.0, .82, .3, 9, stone, var=.08)
    for i in range(90):
        a, r = s.rng.uniform(0, TAU), 1.15 * math.sqrt(s.rng.random())
        if r < .34:
            continue
        x, y, h = r * math.cos(a), r * math.sin(a), s.rng.uniform(.1, .3)
        M = T(x, y, -.06 - max(0, r - .8) * .45, rz=s.rng.uniform(0, 360), rx=s.rng.uniform(-16, 16))
        for k in range(3):
            s.add([(-.012 + k * .03, 0, 0), (.012 + k * .03, 0, 0), (.02 + k * .04, .05, h)], [(0, 1, 2), (2, 1, 0)], s.rng.choice(["#8e9a5a", "#a5a565", "#75874f"]), M, "leaf", .1)
    for x, y, r in ((.95, .05, .17), (.92, .06, .13), (.95, .04, .1), (.94, .05, .07)):       # a cairn someone left
        s.ball(T(x, y, -.02 + {.17: 0, .13: .19, .1: .33, .07: .44}[r], rz=r * 900, s=(r * 1.15, r, r * .62)), "#8b8f8c", 2, .1)
    objs = s.objects()
    bake(objs, 160)
    finalize(objs)
    export(objs, os.path.join(RAW, "ledge.glb"))
