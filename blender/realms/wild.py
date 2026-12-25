"""Everything the realms share: mountains, weathered surfaces and the twigs that trees are made of.

  npm run world -- wild            all of it
  npm run world -- wild surfaces   just rock, snow, timber, soil and cloth
  npm run world -- wild peaks      just the mountains
  npm run world -- wild twigs      just the fir branch and the leafy twig
"""
from common import *

TEX = os.path.join(RAW, "tex")


# ------------------------------------------------------------------- seamless noise
def grid(N):
    v, u = np.mgrid[0:N, 0:N] / N
    return u, v


def perlin(u, v, fx, fy, seed):
    r = np.random.default_rng(seed)
    a = r.uniform(0, TAU, (fy, fx))
    x, y = u * fx, v * fy
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    x, y = x - i, y - j
    s, t = x * x * x * (x * (x * 6 - 15) + 10), y * y * y * (y * (y * 6 - 15) + 10)

    def g(di, dj):
        q = a[(j + dj) % fy, (i + di) % fx]
        return np.cos(q) * (x - di) + np.sin(q) * (y - dj)
    return ((g(0, 0) * (1 - s) + g(1, 0) * s) * (1 - t) + (g(0, 1) * (1 - s) + g(1, 1) * s) * t) * 1.5


def fb(u, v, fx, fy, o, seed, ridge=False, gain=.5):
    h, a = 0, 1
    for k in range(o):
        n = perlin(u, v, fx << k, fy << k, seed + k)
        h, a = h + a * ((1 - 2 * np.abs(n)) if ridge else n), a * gain
    return h


def cells(u, v, fx, fy, seed, jitter=.9):
    """Distance to the nearest and second nearest seed point."""
    r = np.random.default_rng(seed)
    px, py = r.uniform(.5 - jitter / 2, .5 + jitter / 2, (2, fy, fx))
    x, y = u * fx, v * fy
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    f1, f2 = np.full(u.shape, 9.0), np.full(u.shape, 9.0)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1):
            a, b = (j + dj) % fy, (i + di) % fx
            d = np.hypot(i + di + px[a, b] - x, j + dj + py[a, b] - y)
            f2 = np.minimum(f2, np.maximum(f1, d))
            f1 = np.minimum(f1, d)
    return f1, f2


step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
norm = lambda h: (h - h.min()) / (h.max() - h.min())


def save(name, a):
    """float array, rows bottom up, 0..1"""
    h, w, n = a.shape
    if n == 3:
        a = np.dstack([a, np.ones((h, w))])
    im = bpy.data.images.new(name, w, h, alpha=True)
    im.colorspace_settings.name = "Non-Color"
    im.alpha_mode = "CHANNEL_PACKED"
    im.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel())
    im.filepath_raw = os.path.join(TEX, f"{name}.png")
    im.file_format = "PNG"
    os.makedirs(TEX, exist_ok=True)
    im.save()


def relief(h, k):
    """Height to (normal x, normal y, height)."""
    dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    l = np.sqrt(dx * dx + dy * dy + 1)
    lo, hi = np.percentile(h, (1, 99))
    return np.dstack([.5 - .5 * dx / l, .5 - .5 * dy / l, np.clip((h - lo) / (hi - lo), 0, 1)])


def surfaces(N=512):
    u, v = grid(N)
    wx, wy = fb(u, v, 3, 3, 4, 1) * .05, fb(u, v, 3, 3, 4, 9) * .05
    U, V = u + wx, v + wy
    # rock: tilted beds, broken by joints, roughened by frost
    beds = fb(U, V + U.round() * 0 + .06 * np.sin(TAU * u), 2, 11, 4, 20, True)
    ledge = norm(fb(U, V, 3, 7, 3, 30))
    ledge = np.floor(ledge * 7) / 7 + step(.55, 1, ledge * 7 % 1) / 7
    f1, f2 = cells(U + wx, V + wy, 5, 8, 41)
    crack = step(.0, .09, f2 - f1)
    g1, g2 = cells(U - wy, V + wx, 13, 19, 43)
    chip = step(.0, .13, g2 - g1)
    rock = .5 * norm(beds) + 1.1 * ledge + .2 * crack + .1 * chip + .1 * fb(u, v, 24, 24, 4, 50) + .22 * norm(fb(U, V, 6, 9, 5, 52, True))
    # snow: wind-packed, softly pitted
    snow = .8 * fb(u, v, 3, 4, 4, 60, gain=.42) + .1 * fb(U, V, 9, 26, 2, 63) + .035 * fb(u, v, 60, 60, 2, 66)
    # timber: u runs along the grain
    k = fb(u, v, 1, 5, 2, 70) * .05
    grain = fb(u + 0, v + k, 2, 34, 3, 71) * .5 + fb(u, v + k, 4, 90, 2, 76, True) * .28
    split = step(.0, .06, np.abs(fb(u, v + k, 2, 13, 2, 79)))
    wood = grain + .55 * split + .05 * fb(u, v, 40, 120, 1, 83)
    # soil: stones trodden into earth
    f1, f2 = cells(U, V, 16, 16, 90)
    big, _ = cells(U + .3, V, 7, 7, 91)
    soil = .5 * fb(u, v, 5, 5, 6, 92) + .5 * step(.55, .2, f1) * (.4 + .6 * step(-.2, .4, fb(u, v, 4, 4, 2, 97))) + .7 * step(.34, .12, big) + .12 * fb(u, v, 60, 60, 2, 98)
    # cloth: a coarse tabby weave, worn unevenly
    q = 40
    warp, weft = np.sin(TAU * u * q), np.sin(TAU * v * q)
    over = np.sin(TAU * u * q / 2) * np.sin(TAU * v * q / 2) > 0
    cloth = .5 * np.where(over, np.abs(warp), np.abs(weft)) + .5 * fb(u, v, 6, 6, 5, 110) + .2 * fb(u, v, 90, 90, 1, 115)
    rows = [relief(rock, 7.5), relief(snow, 9), relief(wood, 5), relief(soil, 6), relief(cloth, 3.2)]
    save("surfaces", np.concatenate(rows, 0))


# ------------------------------------------------------------------------ mountains
SPAN = 520.0


def heights(N=1536):
    """A ring of eroded peaks round an open middle, with the fjord's mouth to the south."""
    v, u = np.mgrid[0:N, 0:N] / (N - 1) * 2 - 1
    x, y = u * SPAN, v * SPAN
    r, a = np.hypot(x, y), np.arctan2(y, x)

    def noise_d(px, py, seed):
        rg = np.random.default_rng(seed)
        G = rg.uniform(-1, 1, (256, 256))
        i, j = np.floor(px).astype(int), np.floor(py).astype(int)
        fx, fy = px - i, py - j
        sx, sy = fx ** 3 * (fx * (fx * 6 - 15) + 10), fy ** 3 * (fy * (fy * 6 - 15) + 10)
        dx, dy = 30 * fx * fx * (fx * (fx - 2) + 1), 30 * fy * fy * (fy * (fy - 2) + 1)
        A, B, C, D = (G[(j + q) % 256, (i + p) % 256] for p, q in ((0, 0), (1, 0), (0, 1), (1, 1)))
        k1, k2, k4 = B - A, C - A, A - B - C + D
        return A + k1 * sx + k2 * sy + k4 * sx * sy, dx * (k1 + k4 * sy), dy * (k2 + k4 * sx)

    h, amp, dx, dy = 0, 1.0, 0, 0
    px, py = x / 92 + 31.3, y / 92 + 17.7
    for o in range(9):                              # each octave is damped where the slope is already steep, as streams do
        n, gx, gy = noise_d(px, py, 200 + o)
        ridge = 1 - 2 * np.abs(n) if o < 3 else n
        sg = -2 * np.sign(n) if o < 3 else 1
        dx, dy = dx + gx * sg * .55, dy + gy * sg * .55
        h = h + amp * ridge / (1 + .55 * (dx * dx + dy * dy))
        amp *= .5
        px, py = 1.62 * px - 1.18 * py + 3.1, 1.18 * px + 1.62 * py + 7.7
    h = (h - h.min()) / (h.max() - h.min())
    mouth = np.abs(np.arctan2(np.sin(a + math.pi / 2 - .5), np.cos(a + math.pi / 2 - .5)))      # opening, south-south-east
    near = step(74 + 26 * np.sin(a * 3 + 1) + 14 * np.sin(a * 7), 190, r)
    far = step(210, 430, r)
    H = near * (h ** 1.6 * 104 + 10 * step(0, .5, h)) + far * (26 + 78 * h ** 1.3)
    H *= .12 + .88 * step(.16, .62, mouth + .1 * np.sin(r / 40))
    H *= 1 - .75 * step(470, 520, r)
    for _ in range(26):                             # talus: anything steeper than rock will stand slides down
        for ax in (0, 1):
            for d in (-1, 1):
                diff = H - np.roll(H, d, ax)
                mv = np.clip(diff - 1.55 * (2 * SPAN / N), 0, None) * .22
                H = H - mv + np.roll(mv, -d, ax)
    return H - 9, x, y


def peaks():
    H, X, Y = heights()
    N = len(H)
    cell = 2 * SPAN / (N - 1)

    def blur(a, n):
        k = np.ones(n) / n
        for ax in (0, 1):
            a = np.apply_along_axis(lambda q: np.convolve(np.pad(q, n // 2, "edge"), k, "valid"), ax, a)
        return a
    dx, dy = np.gradient(H, cell, axis=1), np.gradient(H, cell, axis=0)
    l = np.sqrt(dx * dx + dy * dy + 1)
    hollow = np.clip(.62 + (H - blur(H, 9)) * .09 + (H - blur(H, 41)) * .018, 0, 1)
    nm = np.dstack([.5 - .5 * dx / l, .5 - .5 * dy / l, hollow])
    save("peaks", nm)

    def at(a, x, y):
        i, j = (x + SPAN) / cell, (y + SPAN) / cell
        i0, j0 = min(N - 2, max(0, int(i))), min(N - 2, max(0, int(j)))
        fx, fy = i - i0, j - j0
        return (a[j0, i0] * (1 - fx) + a[j0, i0 + 1] * fx) * (1 - fy) + (a[j0 + 1, i0] * (1 - fx) + a[j0 + 1, i0 + 1] * fx) * fy
    A, R = 420, 88
    vs, fs = [], []
    for k in range(R):
        r = 66 * (505 / 66) ** (k / (R - 1))
        for i in range(A):
            a = TAU * (i + .5 * (k % 2)) / A
            x, y = r * math.cos(a), r * math.sin(a)
            vs.append((x, y, at(H, x, y)))
    for k in range(R - 1):
        for i in range(A):
            j, o, p = (i + 1) % A, k * A, (k + 1) * A
            fs += [(o + i, p + i, o + j), (o + j, p + i, p + j)] if k % 2 == 0 else [(o + i, p + i, p + j), (o + i, p + j, o + j)]
    fs = [f for f in fs if max(vs[i][2] for i in f) > -8.9]
    s = Stage("peaks", 1, 1)
    s.add(vs, fs, "#8a8f94", None, "peaks", 0)
    objs = s.objects()
    for o in objs:
        bpy.context.view_layer.objects.active = o
        bpy.context.view_layer.update()
    export(objs, os.path.join(RAW, "peaks.glb"))
    print(f"## peaks: {len(fs)} tris, highest {H.max():.0f}")


# ---------------------------------------------------------------------------- twigs
def shoot(name, objs_box, size):
    """Flat, even light and a clear background: just the colour and the outline."""
    sc = bpy.context.scene
    world_flat("#ffffff", 1.0)
    sc.render.film_transparent = True
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    x0, x1, y0, y1 = objs_box
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(x1 - x0, y1 - y0)
    cam.location = ((x0 + x1) / 2, (y0 + y1) / 2, 20)
    sc.camera = cam
    sc.cycles.samples = 48
    sc.cycles.use_denoising = False
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = os.path.join(TEX, f"{name}.png")
    bpy.ops.render.render(write_still=True)


def fir_twig():
    """One bough seen from above: a stem, herringbone side shoots, needles all along."""
    reset()
    s = Stage("fir", 1, 5)
    rng = s.rng

    def needles(a, b, n, L, tone):
        d = (b - a).normalized()
        side = Vector((-d.y, d.x, 0))
        for i in range(n):
            t = i / n
            p = a.lerp(b, t)
            for k in (-1, 1):
                q = (d * rng.uniform(.55, .95) + side * k * rng.uniform(.6, 1) + Vector((0, 0, rng.uniform(-.3, .7)))).normalized()
                l = L * rng.uniform(.7, 1.1) * (1 - .35 * t)
                w = Vector((-q.y, q.x, 0)).normalized() * L * .052
                c = mix(tone, "#ffffff", rng.uniform(0, .22) + .14 * t)
                s.add([p - w, p + w, p + q * l * .7 + w * .8, p + q * l, p + q * l * .7 - w * .8], [(0, 1, 2, 3, 4)], c, None, "leaf", .12)

    def limb(a, b, r):
        s.tube([a, a.lerp(b, .5) + Vector((0, 0, .01)), b], [r, r * .7, r * .3], 5, "#6d5844", "leaf")
    a, b = Vector((0, 0, 0)), Vector((2, 0, 0))
    limb(a, b, .022)
    needles(a + (b - a) * .1, b, 110, .13, "#8f9c86")
    for i in range(17):
        t = .06 + .88 * i / 17
        for k in (-1, 1):
            p = a.lerp(b, t + (.02 if k > 0 else 0))
            L = (.62 * math.sin(math.pi * min(1, t * .85 + .22)) ** .8 + .05) * rng.uniform(.75, 1.06)
            e = p + Vector((L * .8, k * L * .78, rng.uniform(-.1, .1)))
            limb(p, e, .01)
            needles(p, e, int(L * 66), .115, rng.choice(["#8a9880", "#93a089", "#7f8d78"]))
            for j in range(3):
                m = p.lerp(e, .3 + j * .2)
                for kk in (-1, 1):
                    f = m + Vector((L * .24, k * L * .08 + kk * L * .13, 0))
                    needles(m, f, int(L * 26), .095, "#8a9880")
    s.objects()
    shoot("fir", (-.03, 2.12, -.5375, .5375), (1024, 512))


def leaf_twig():
    """A cluster of broad leaves on thin stalks, loose enough to see through."""
    reset()
    s = Stage("leaf", 1, 8)
    rng = s.rng

    def leaf(p, ang, L, z):
        M = T(p.x, p.y, z, rx=rng.uniform(-28, 28), ry=rng.uniform(-28, 28), rz=math.degrees(ang))
        half = [(0, 0), (.16, .13), (.36, .24), (.58, .23), (.8, .13), (1, 0)]
        c = mix("#a9aca2", "#e4e6da", rng.random())
        for k in (-1, 1):
            vs = [(x * L, 0, .0) for x, _ in half] + [(x * L, k * y * L, .05 * L) for x, y in half[1:-1]]
            n = len(half)
            fs = [(0, 1, n), (n - 2, n - 1, n + n - 3)] + [(i, i + 1, n + i, n + i - 1) for i in range(1, n - 2)]
            s.add(vs, fs if k > 0 else [f[::-1] for f in fs], mix(c, "#5d6054", .16 if k < 0 else 0), M, "leaf", .06)
    for i in range(11):
        a = TAU * i / 11 + rng.uniform(-.2, .2)
        R = rng.uniform(.55, .82)
        tip = Vector((R * math.cos(a), R * math.sin(a), 0))
        s.tube([(0, 0, 0), tip * .5 + Vector((rng.uniform(-.05, .05), rng.uniform(-.05, .05), 0)), tip], [.012, .009, .004], 4, "#7a6652", "leaf")
        for j in range(6):
            t = .25 + j * .15
            p = tip * t
            leaf(p, a + (.75 if j % 2 else -.75) + rng.uniform(-.35, .35), rng.uniform(.2, .3), rng.uniform(0, .3))
        leaf(tip, a + rng.uniform(-.2, .2), .26, .2)
    s.objects()
    shoot("leaf", (-1.1, 1.1, -1.1, 1.1), (512, 512))


def run(argv):
    want = [a for a in argv if a in ("surfaces", "peaks", "twigs")] or ["surfaces", "peaks", "twigs"]
    if "surfaces" in want:
        surfaces()
    if "peaks" in want:
        peaks()
    if "twigs" in want:
        fir_twig()
        leaf_twig()
