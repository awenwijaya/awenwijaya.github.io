"""Build the world with the Blender CLI.

  blender -b --factory-startup -P blender/build.py -- [realm ...] [--preview] [--samples N]

--preview  quick unbaked render to blender/out/<realm>.png, no export
"""
import importlib
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import common as C  # noqa: E402

REALMS = ["asgard", "vanaheim", "alfheim", "midgard", "jotunheim", "svartalfheim", "niflheim", "muspelheim", "helheim"]


def opt(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def mini(objs, sid, tris=9000):
    """A light copy of the realm for the world tree."""
    keep = [o for o in objs if o.name.split(".")[0] not in ("cloud", "bifrost", "beam", "grass") and "_fine" not in o.name]
    total = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in keep)
    ratio = min(1, tris / total)
    made = []
    for o in keep:
        c = o.copy()
        c.data = o.data.copy()
        c.name = f"mini_{sid}_{o.name.split('.')[0]}"
        bpy.context.scene.collection.objects.link(c)
        bpy.context.view_layer.objects.active = c
        for x in bpy.context.selected_objects:
            x.select_set(False)
        c.select_set(True)
        md = c.modifiers.new("t", "TRIANGULATE")
        bpy.ops.object.modifier_apply(modifier=md.name)
        md = c.modifiers.new("d", "DECIMATE")
        n = sum(len(p.vertices) - 2 for p in c.data.polygons)
        md.ratio = 1 if "water" in c.name else min(1, 1800 / n) if "_big" in c.name else max(ratio, min(1, 900 / n))
        bpy.ops.object.modifier_apply(modifier=md.name)
        c.data.color_attributes.active_color = c.data.color_attributes["Col"]
        made.append(c)
    C.export(made, os.path.join(C.RAW, "mini", f"{sid}.glb"))
    for c in made:
        bpy.data.objects.remove(c)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    samples = int(opt(argv, "--samples", 160))
    names = [a for a in argv if not a.startswith("--") and not a.isdigit()] or ["wild"] + REALMS + ["raven", "folk", "ledge", "hub"]
    if names[0] in ("folk", "wild"):                   # folk hero farmer ... / wild peaks ...
        names = names[:1]
    for name in names:
        t0 = time.time()
        C.reset()
        mod = importlib.import_module(f"realms.{name}")
        if hasattr(mod, "run"):
            mod.run(argv)
            print(f"## {name}: {time.time() - t0:.1f}s")
            continue
        st = mod.build()
        objs = st.objects()
        proxy = [o for o in objs if o.name.split(".")[0] in ("fir", "crown")]
        tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
        look = st.cam
        if "--preview" in argv:
            C.world_sky(look["low"], look["high"], look.get("sky", 1))
            C.render(os.path.join(C.RAW, f"{name}.png"), look["eye"], look["at"], look.get("lens", 30),
                     (1100, 690), look.get("sun"), 24, look.get("exp", 0))
            print(f"## {name}: {tris} tris, preview {time.time() - t0:.1f}s")
            continue
        C.bake(objs, samples)
        C.finalize(objs)
        if name in REALMS:
            C.grids(st)
            C.write_meta(st)
            mini(objs, name)
        elif hasattr(mod, "after"):
            mod.after(st)
        if not getattr(mod, "CUSTOM_EXPORT", False):
            C.export([o for o in objs if o not in proxy], os.path.join(C.RAW, f"{name}.glb"))
        print(f"## {name}: {tris} tris, {time.time() - t0:.1f}s")


main()
