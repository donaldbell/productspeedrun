"""model.glb for the web viewer: the visible bodies of model.solidcraft (wand + soil sensor), one mesh per colour,
in metres, Y-up.

  python3 make_glb.py        (needs solidcraft-cli and trimesh; run after build_model.py and the saved build)

Colours come from model_colors.json (written by build_model.py). The board stand-ins and the parts hidden inside the
shells are left out. The crystal orb is see-through (alpha blend); the orb's glow, the screen and its readout glow.
glTF colours are linear: hex sRGB is converted, and the exact floats are written back after trimesh (which rounds).
"""
import json, math, os, struct, subprocess, sys, tempfile
from collections import defaultdict
import numpy as np, trimesh
from trimesh.visual.material import PBRMaterial

here = os.path.dirname(os.path.abspath(__file__))
design = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "model.solidcraft")
fit = json.load(open(os.path.join(here, "..", "fit.json")))
HIDDEN = set()
for b in fit["boards"].values():
    HIDDEN |= set(b["model"]["stand_ins"])
HIDDEN |= {"W Battery", "W Speaker", "W Screen Glass", "W Mic Boot", "S Coil"}
COLORS = {b: c for b, c in json.load(open(os.path.join(here, "model_colors.json"))).items() if b not in HIDDEN}
NAMES = {"#7b4a2d": "Walnut", "#c8963e": "Antique Gold", "#d8a84a": "Button Gold", "#8a5a1c": "Sprout Relief",
         "#eef5ff": "Crystal Orb", "#fff1b8": "Orb Glow", "#1b130d": "Screen Frame", "#0e0c0b": "Cover Lens",
         "#10301a": "Screen", "#7dff6a": "Readout", "#5d6166": "Pewter", "#c9cdd1": "Prongs", "#2a2c2e": "Pills",
         "#f4f1ea": "Orb Disc"}
GLOW = {"#fff1b8": 1.0, "#7dff6a": 0.9, "#10301a": 0.25}
CLEAR = {"#eef5ff": 0.3}

def srgb_to_linear(hexc):
    out = []
    for k in (1, 3, 5):
        c = int(hexc[k:k + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return out

def look(col):
    """(metallic, roughness) per family."""
    if col in ("#c8963e", "#d8a84a", "#8a5a1c"): return 0.7, 0.38     # painted antique gold
    if col in ("#eef5ff", "#0e0c0b", "#1b130d"): return 0.0, 0.08     # glass, glossy black
    if col in GLOW: return 0.0, 0.3
    if col == "#c9cdd1": return 0.2, 0.45
    if col == "#7b4a2d": return 0.0, 0.6
    return 0.0, 0.75

groups = defaultdict(list)
for body, col in COLORS.items():
    groups[col].append(body)
cols = list(groups)
with tempfile.TemporaryDirectory() as tmp:
    cmds = [{"command": "file.export", "params": {"path": os.path.join(tmp, f"{i}.stl"), "bodies": groups[col]}}
            for i, col in enumerate(cols)]
    script = os.path.join(tmp, "export.json")
    json.dump({"commands": cmds}, open(script, "w"))
    subprocess.run(["solidcraft-cli", "run", script, "--in", design, "--quiet"], check=True, timeout=3600)
    xf = trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0]) @ np.diag([0.001, 0.001, 0.001, 1])
    scene = trimesh.Scene()
    for i, col in enumerate(cols):
        name = NAMES.get(col, col)
        m = trimesh.load(os.path.join(tmp, f"{i}.stl"), force="mesh")
        m.apply_transform(xf)
        metal, rough = look(col)
        m.visual = trimesh.visual.TextureVisuals(material=PBRMaterial(
            name=col, baseColorFactor=srgb_to_linear(col) + [1.0], metallicFactor=metal, roughnessFactor=rough))
        scene.add_geometry(m, node_name=name, geom_name=name)
    scene.export(os.path.join(here, "model.glb"))

path = os.path.join(here, "model.glb")
b = open(path, "rb").read()
n = struct.unpack("<I", b[12:16])[0]
gltf = json.loads(b[20:20 + n])
for mat in gltf["materials"]:
    col = mat["name"]
    lin = [round(v, 6) for v in srgb_to_linear(col)]
    mat["pbrMetallicRoughness"]["baseColorFactor"] = lin + [CLEAR.get(col, 1.0)]
    if col in CLEAR:
        mat["alphaMode"] = "BLEND"
    if col in GLOW:
        mat["emissiveFactor"] = [round(v * GLOW[col], 6) for v in lin]
    mat["name"] = NAMES.get(col, col)
js = json.dumps(gltf, separators=(",", ":")).encode()
js += b" " * (-len(js) % 4)
rest = b[20 + n:]
out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + len(rest)) + struct.pack("<II", len(js), 0x4E4F534A) + js + rest
open(path, "wb").write(out)
print("wrote", path, len(out) // 1024, "KB,", len(cols), "meshes")
