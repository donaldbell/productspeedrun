"""Plantasia (006): Solidcraft CLI script (headless). Two devices in one design: the wand and the soil moisture sensor.

  python3 build_model.py [--blockout] [--upto N]      writes model_build.json (+ model_colors.json)
  solidcraft-cli run model_build.json --save model.solidcraft --out model.step --out model.stl

Model frame: Z up. The WAND stands on its base at the origin (z 0 -> orb top z 400); its front (screen, button, mic)
faces -Y, its back (speaker grille, USB-C on the ferrule) +Y. The SOIL SENSOR stands beside it at x +75, prong tips on
z 0, leaf emblem facing -Y. See DESIGN.md for the design read (W1-W9, S1-S6), SYSTEM.md for how the two work together.
"""
import json, math, os, sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "..", "..", "tools", "fit"))
from fitlib import load_fit  # noqa: E402
FW = load_fit(here, board="wand")
FS = load_fit(here, board="soil-moisture-sensor")
BLOCKOUT = "--blockout" in sys.argv
FITVAR = "--fit" in sys.argv          # the fit-check design: no vines, leaves, readout or emblems (outside the shell)
UPTO = int(sys.argv[sys.argv.index("--upto") + 1]) if "--upto" in sys.argv else 99

cmds, stage_marks = [], []
NEW_OPS = ("solid.extrude", "solid.sphere", "solid.cylinder", "solid.box", "solid.revolve", "solid.sweep", "solid.loft")
def c(command, **params):
    if command in NEW_OPS and "body_name" in params and "operation" not in params:
        params["operation"] = "new"
    cmds.append({"command": command, "params": params})
def stage(name): stage_marks.append((name, len(cmds)))
def r4(v): return round(v, 4)
def P(*v): return [r4(a) for a in v]
def XY(z): return {"plane": "XY", "offset": r4(z)} if z else {"plane": "XY"}
RZ = {"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}             # sketch (x, y) = world (x, z): revolve profiles
def FRONT(y):  return {"origin": [0, r4(y), 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}    # (x, z), normal -Y (toward the front)
def BACK(y):   return {"origin": [0, r4(y), 0], "x_dir": [-1, 0, 0], "y_dir": [0, 0, 1]}   # (-x, z), normal +Y (toward the back)
def SIDE(x):   return {"origin": [r4(x), 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}    # (y, z), normal +X

COLORS = {}
def color(body, hexcol): COLORS[body] = hexcol

# ---- wand numbers (DESIGN.md "Proportions", 400 mm overall) ----------------------------------------------------
L = 400.0
SHAFT = [(13.92, 28), (13.86, 40), (13.6, 80), (13.32, 120), (12.8, 160), (12.0, 200), (11.32, 230), (10.72, 250),
         (10.0, 270), (9.2, 290), (8.3, 310), (7.1, 330), (5.9, 350), (5.2, 362), (5.0, 366)]   # pass 2: fuller neck      # (r, z) half-profile
def r_shaft(z):
    pts = SHAFT
    if z <= pts[0][1]: return pts[0][0]
    for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
        if z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return pts[-1][0]
ORB_Z, ORB_R = 383.5, 16.5
SCREEN_Z = (222.0, 270.0)       # screen frame, bottom and top (0.33-0.45 from the top)
FRAME_W, LENS_W = 13.6, 10.4
BUTTON_Z, BUTTON_D = 165.0, 15.0
MIC_Z = 292.0
GRILLE_Z = 173.0
USB_Z = 13.0                    # USB-C centre on the ferrule's back (+Y)
FERRULE_R = 17.6
SX = 75.0                       # soil sensor centre x
# soil sensor: everything scales from the head (DESIGN.md S1-S5 proportions); hosts asked for Grove-probe size (2026-11-25)
# Rev A first pass was 32 x 34 x 15.5 on 58 mm prongs; now Grove-probe size, same proportions
HW, HH, HT = 22.0, 23.5, 10.6   # sensor head width, height, thickness
HZ0 = 42.0                      # head bottom = prong length below it
S_WALL = 1.2                    # head wall
TINE_W = 3.2                    # the board's tines (fit.json outline), inside the prong sleeves
PRONG_DX = 6.0                  # prong centres at SX +- this (concept 0.55 W apart; 8 mm gap like the Grove probe)
PRONG_W, PRONG_T = TINE_W + 1.6, 2.2   # 2.2 thick: 0.45 PETG + 0.15 potting = 0.6 over each electrode face (hosts, 2026-11-26)
HR_F, HR_S = 0.19 * HW, 0.23 * HT                 # corner radii: front view, side/top views
SEAM_IN = max(1.6, 0.13 * HT)                     # seams this far in from the front and back faces
PILL_X, PILL_L, PILL_W = 0.22 * HW, 0.24 * HW, max(1.5, 0.07 * HW)
EMBLEM_S = 1.75 * HW / 32.0
COIL_D = 14.0

GOLD, GOLD_HI, GOLD_DEEP = "#c8963e", "#d8a84a", "#8a5a1c"

def revolve_profile(name, body, start_axis, spline_pts, segments=None, end_axis=None, cut=None):
    """A closed half-profile on the RZ plane: a line from the axis to the first point, fit-point splines (and lines) through
    the outline, a line back to the axis, and the axis itself. segments: [("s", pts) | ("l", pts)] after the first spline."""
    c("sketch.create", plane=RZ, name=name)
    first = spline_pts[0]
    c("sketch.line", points=[P(0, start_axis), P(*first)])
    c("sketch.spline.fit_point", points=[P(*p) for p in spline_pts])
    last = spline_pts[-1]
    for kind, pts in (segments or []):
        if kind == "s":
            c("sketch.spline.fit_point", points=[P(*last)] + [P(*p) for p in pts])
        else:
            c("sketch.line", points=[P(*last)] + [P(*p) for p in pts])
        last = pts[-1]
    ea = last[1] if end_axis is None else end_axis
    if last[0] != 0:
        c("sketch.line", points=[P(*last), P(0, ea)])
    c("sketch.line", points=[P(0, ea), P(0, start_axis)])
    c("sketch.finish")
    if cut:
        c("solid.revolve", sketch=name, axis="Z", operation="cut", targets=cut, name=name + " rev")
    else:
        c("solid.revolve", sketch=name, axis="Z", name=name + " rev", body_name=body)

def sprout(cx, cz, s):
    """The leaf-sprout emblem (wand button and sensor face), drawn in the current sketch: three ellipse leaves + a stem."""
    c("sketch.ellipse", center=P(cx, cz + 1.5 * s), major=P(cx, cz + 4.2 * s), minor_radius=r4(1.2 * s), axes=False)
    for sg in (-1, 1):
        a = math.radians(38)
        ccx, ccz = cx + sg * 2.25 * s, cz + 0.15 * s
        c("sketch.ellipse", center=P(ccx, ccz), major=P(ccx + sg * 2.3 * s * math.cos(a), ccz + 2.3 * s * math.sin(a)),
          minor_radius=r4(0.9 * s), axes=False)
    c("sketch.rectangle.two_point", p0=P(cx - 0.32 * s, cz - 3.4 * s), p1=P(cx + 0.32 * s, cz + 1.2 * s))

# ==================================================================================================================
stage("1 wand shaft: revolved half-profile (W1)")
revolve_profile("shaft profile", "Shaft", SHAFT[0][1], [(r, z) for r, z in SHAFT])
color("Shaft", "#7b4a2d")

# ==================================================================================================================
stage("2 base ferrule + bead ring (W7)")
# 28 tall (was 22 in passes 1-3): the XIAO lying across it needs the room; a flatter domed end
revolve_profile("ferrule profile", "Ferrule", 28.0, [(15.2, 28.0), (16.4, 27.0), (17.3, 25.6), (FERRULE_R, 24.4)],
                segments=[("l", [(FERRULE_R, 5.5)]),
                          ("s", [(17.42, 3.7), (16.7, 2.1), (14.9, 0.85), (11.0, 0.2), (6.0, 0.03), (0, 0)])],
                end_axis=0.0)
color("Ferrule", GOLD)
c("sketch.create", plane=RZ, name="bead profile")
c("sketch.circle.center", center=P(14.6, 30.2), radius=1.6)
c("sketch.finish")
c("solid.revolve", sketch="bead profile", axis="Z", name="bead rev", body_name="Bead Ring")
color("Bead Ring", GOLD)

# ==================================================================================================================
stage("3 collar cup, orb, glow (W2, W3)")
revolve_profile("collar profile", "Collar", 357.2,
                [(5.6, 357.2), (6.4, 358.4), (5.6, 359.6), (5.35, 360.8), (5.9, 364.0), (6.9, 367.0), (7.9, 369.0)])
color("Collar", GOLD)
c("solid.sphere", radius=ORB_R, center=P(0, 0, ORB_Z), name="orb", body_name="Orb")
color("Orb", "#eef5ff")
c("solid.sphere", radius=4.5 if BLOCKOUT else 3.0, center=P(0, 0, 371.5 if BLOCKOUT else 375.5), name="orb glow", body_name="Orb Glow")
color("Orb Glow", "#fff1b8")

# ==================================================================================================================
stage("4 gold vines (W4)")
def amp(z):
    """How far (deg) a strand swings from the side toward the front/back: less beside the screen and the button."""
    def win(z, a, b, ramp):
        if z < a - ramp or z > b + ramp: return 0.0
        if a <= z <= b: return 1.0
        d = (a - z) if z < a else (z - b)
        return 0.5 * (1 + math.cos(math.pi * d / ramp))
    return 80.0 - 44.0 * win(z, SCREEN_Z[0] - 6, SCREEN_Z[1] + 6, 14) - 34.0 * win(z, BUTTON_Z - 9, BUTTON_Z + 9, 12) \
        - 14.0 * win(z, GRILLE_Z - 12, GRILLE_Z + 12, 10)
VINE_P, VINE_Z0, VINE_Z1 = 62.0, 31.0, 357.0
def vine_points(sgn, phase):
    pts = []
    n = int((VINE_Z1 - VINE_Z0) / 3.0)
    for i in range(n + 1):
        z = VINE_Z0 + (VINE_Z1 - VINE_Z0) * i / n
        R = r_shaft(z) - 0.7 * (1.0 - 0.5 * (z - VINE_Z0) / (VINE_Z1 - VINE_Z0))   # sunk 0.7 (section r 1.8 scales to 0.9)
        phi = math.radians(90 + amp(z) * math.sin(2 * math.pi * (z - VINE_Z0) / VINE_P + phase))
        pts.append(P(sgn * R * math.sin(phi), -R * math.cos(phi), z))
    return pts
def norm(v):
    m = math.sqrt(sum(a * a for a in v)); return [a / m for a in v]
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
for tag, sgn, phase in ((() if FITVAR else (("R", 1, 0.0), ("L", -1, math.pi)))):   # half a wave apart: one S-meander across the front
    pts = vine_points(sgn, phase)
    c("sketch.create", plane="XY", name=f"vine path {tag}")
    c("sketch.options", sketch_3d=True)
    c("sketch.spline3d", points=pts)
    c("sketch.finish")
    t = norm([pts[1][k] - pts[0][k] for k in range(3)])
    xd = norm(cross(t, [0, 0, 1]))
    yd = cross(t, xd)
    c("sketch.create", plane={"origin": pts[0], "x_dir": [r4(v) for v in xd], "y_dir": [r4(v) for v in yd]},
      name=f"vine section {tag}")
    c("sketch.circle.center", center=[0, 0], radius=1.8)
    c("sketch.finish")
    c("solid.sweep", sketch=f"vine section {tag}", path_sketch=f"vine path {tag}", path=["w1"], scale=0.5,
      name=f"vine {tag}", body_name=f"Vine {tag}")
    color(f"Vine {tag}", GOLD)

# leaves at each swing of the vines, pointing up and out of the bend; none on the screen, button, mic or grille
def vine_at(sgn, z, phase):
    R = r_shaft(z)
    a = amp(z); arg = 2 * math.pi * (z - VINE_Z0) / VINE_P + phase
    phi = math.radians(90 + a * math.sin(arg))
    return R, phi, math.sin(arg)
n_leaf = 0
for sgn, phase in (() if FITVAR else ((1, 0.0), (-1, math.pi))):
    k = 0
    while True:
        z = VINE_Z0 + VINE_P * (0.25 + 0.5 * k); k += 1
        if z > VINE_Z1 - 12: break
        if z < 40: continue
        R, phi, sv = vine_at(sgn, z, phase)
        if SCREEN_Z[0] - 6 < z < SCREEN_Z[1] + 6 or abs(z - BUTTON_Z) < 12 or abs(z - MIC_Z) < 12: continue
        if sv > 0 and abs(z - GRILLE_Z) < 16: continue
        u = [sgn * math.sin(phi), -math.cos(phi), 0.0]                       # outward
        tphi = [sgn * math.cos(phi), math.sin(phi), 0.0]                     # d(position)/d(phi), unit
        s_out = 1 if sv > 0 else -1                                          # the bend's outside: toward larger/smaller phi
        lean = math.radians(48)
        d = norm([tphi[i] * s_out * math.sin(lean) + (1 if i == 2 else 0) * math.cos(lean) for i in range(3)])
        yv = cross(u, d)
        size = 1.3 * (1.0 - 0.45 * (z - VINE_Z0) / (VINE_Z1 - VINE_Z0))
        o = [R * u[0] - 0.5 * u[0], R * u[1] - 0.5 * u[1], z]
        n_leaf += 1
        nm = f"leaf {n_leaf}"
        c("sketch.create", plane={"origin": P(*o), "x_dir": [r4(v) for v in d], "y_dir": [r4(v) for v in yv]}, name=nm)
        c("sketch.ellipse", center=P(3.6 * size, 0), major=P(7.4 * size, 0), minor_radius=r4(1.9 * size), axes=False)
        c("sketch.finish")
        c("solid.extrude", sketch=nm, distance=1.25, name=nm + " ext", body_name=f"Leaf {n_leaf}")
        color(f"Leaf {n_leaf}", GOLD)

# ==================================================================================================================
stage("5 bar screen: curved frame, recessed lens, green readout (W5)")
z0, z1 = SCREEN_Z
c("sketch.create", plane=FRONT(0), name="frame outline")
c("sketch.slot.center_to_center", p0=P(0, z0 + FRAME_W / 2), p1=P(0, z1 - FRAME_W / 2), width=FRAME_W)
c("sketch.finish")
c("solid.extrude", sketch="frame outline", distance=30, name="frame ext", body_name="Screen Frame")
revolve_profile("frame skin profile", "frame skin", 200.0, [(r_shaft(z) + 0.7, z) for z in range(200, 296, 8)])
c("solid.combine", target="Screen Frame", tools=["frame skin"], operation="intersect", name="frame to skin")
color("Screen Frame", "#1b130d")
LENS_Y = -math.sqrt(r_shaft(z1) ** 2 - (LENS_W / 2) ** 2) + 0.15     # flat lens face, just inside the shaft at the top end
c("sketch.create", plane=FRONT(LENS_Y), name="lens outline")
c("sketch.slot.center_to_center", p0=P(0, z0 + FRAME_W / 2), p1=P(0, z1 - FRAME_W / 2), width=LENS_W)
c("sketch.finish")
c("solid.extrude", sketch="lens outline", distance=8, operation="cut", targets=["Screen Frame", "Shaft"], name="lens pocket")
c("sketch.create", plane=FRONT(LENS_Y - 0.06), name="lens face")
c("sketch.slot.center_to_center", p0=P(0, z0 + FRAME_W / 2), p1=P(0, z1 - FRAME_W / 2), width=LENS_W)
c("sketch.finish")
GLASS_Y = -5.5                            # the 13.5-wide glass only fits inside the shaft's top end from y -5.5 back
LENS_T = 1.5 if BLOCKOUT else (GLASS_Y - 0.05) - (LENS_Y - 0.06)
c("solid.extrude", sketch="lens face", distance=r4(LENS_T), direction="negative", name="lens ext", body_name="Cover Lens")
color("Cover Lens", "#0e0c0b")            # printed black outside the active area (Stage 5 keeps the 0.96" 80x160)
if not BLOCKOUT:
    # below the glass (z < 231.5, printed black) the lens's back steps forward to y -7.0: room for the board's front
    # edge (y -6.2), the mouth-up FPC connector (to y -6.3) and the FPC folding over that edge into its mouth
    c("sketch.create", plane=FRONT(-5.0), name="lens relief")
    c("sketch.rectangle.two_point", p0=P(-6.0, z0 - 1.0), p1=P(6.0, 231.5))
    c("sketch.finish")
    c("solid.extrude", sketch="lens relief", distance=2.0, operation="cut", targets=["Cover Lens"], name="lens relief cut")
SCREEN_C = (z0 + z1) / 2
ACT = (LENS_W - 0.3, 21.7)                # visible active area: the lens clips the 10.8 panel to ~10.1
c("sketch.create", plane=FRONT(LENS_Y - 0.08), name="active area")
c("sketch.rectangle.rounded", p0=P(-ACT[0] / 2, SCREEN_C - ACT[1] / 2), p1=P(ACT[0] / 2, SCREEN_C + ACT[1] / 2), radius=1.0)
c("sketch.finish")
c("solid.extrude", sketch="active area", distance=0.04, name="active ext", body_name="Screen")
color("Screen", "#10301a")
# readout along the axis (reads bottom to top, as in the concept): leaf icon, the name as glyph blocks, a bar, "42%"
if not FITVAR:
    c("sketch.create", plane=FRONT(LENS_Y - 0.10), name="readout")
    zb = SCREEN_C - ACT[1] / 2
    c("sketch.ellipse", center=P(0, zb + 2.0), major=P(1.0, zb + 3.2), minor_radius=0.75, axes=False)
    zz = zb + 4.4
    for i, w in enumerate([2.4, 1.8, 2.0, 1.8, 2.2, 1.8, 2.0, 1.8]):
        c("sketch.rectangle.two_point", p0=P(-w / 2, zz), p1=P(w / 2, zz + 1.0)); zz += 1.45
    zz += 0.5
    c("sketch.rectangle.two_point", p0=P(-1.6, zz), p1=P(1.6, zz + 0.3)); zz += 0.9
    for w in (2.0, 2.0, 2.4):
        c("sketch.rectangle.two_point", p0=P(-w / 2, zz), p1=P(w / 2, zz + 1.1)); zz += 1.55
    c("sketch.finish")
    c("solid.extrude", sketch="readout", distance=0.12, name="readout ext", body_name="Readout")
    color("Readout", "#7dff6a")

# ==================================================================================================================
stage("6 sprout button (W6)")
BR = BUTTON_D / 2
r_b = r_shaft(BUTTON_Z)
y_front = -(r_b + 1.4)                                    # dome crown 1.4 proud of the shaft
y_edge = -(math.sqrt(r_b ** 2 - BR ** 2) + 0.8)           # rim 0.8 proud where it meets the shaft's curve
cy = (y_edge ** 2 + BR ** 2 - y_front ** 2) / (2 * (y_edge - y_front))   # sphere centre on the button's axis
RS = abs(y_front - cy)
c("sketch.create", plane=FRONT(-6), name="button outline")
c("sketch.circle.center", center=P(0, BUTTON_Z), radius=BR)
c("sketch.finish")
c("solid.extrude", sketch="button outline", distance=12, name="button ext", body_name="Button")
c("solid.sphere", radius=r4(RS), center=P(0, cy, BUTTON_Z), name="button dome", body_name="button dome")
c("solid.combine", target="Button", tools=["button dome"], operation="intersect", name="button domed")
color("Button", GOLD_HI)
c("sketch.create", plane=FRONT(-4), name="button rim")
c("sketch.circle.center", center=P(0, BUTTON_Z), radius=BR + 1.4)
c("sketch.circle.center", center=P(0, BUTTON_Z), radius=BR + 0.2)
c("sketch.finish")
c("solid.extrude", sketch="button rim", distance=14, name="button rim ext", body_name="Button Rim")
revolve_profile("rim skin profile", "rim skin", BUTTON_Z - 14, [(r_shaft(z) + 0.9, z) for z in range(int(BUTTON_Z) - 14, int(BUTTON_Z) + 15, 7)])
c("solid.combine", target="Button Rim", tools=["rim skin"], operation="intersect", name="rim to skin")
color("Button Rim", GOLD)
if not FITVAR:
    c("sketch.create", plane=FRONT(-8), name="button sprout")
    sprout(0, BUTTON_Z - 0.2, 1.1)
    c("sketch.finish")
    c("solid.extrude", sketch="button sprout", distance=10, name="button sprout ext", body_name="Button Sprout")
    c("solid.sphere", radius=r4(RS + 0.5), center=P(0, cy, BUTTON_Z), name="sprout dome", body_name="sprout dome")
    c("solid.combine", target="Button Sprout", tools=["sprout dome"], operation="intersect", name="sprout domed")
    color("Button Sprout", GOLD_DEEP)

# ==================================================================================================================
stage("7 mic pinhole (front), speaker grille (back), USB-C (back of the ferrule) (W7, W8)")
r_m = r_shaft(MIC_Z)
c("sketch.create", plane=FRONT(-(r_m - 0.6)), name="mic ring")
c("sketch.circle.center", center=P(0, MIC_Z), radius=1.7)
c("sketch.circle.center", center=P(0, MIC_Z), radius=0.75)
c("sketch.finish")
c("solid.extrude", sketch="mic ring", distance=0.95, name="mic ring ext", body_name="Mic Ring")
color("Mic Ring", GOLD)
if BLOCKOUT:    # the engineering model has the real pinhole
    c("solid.cylinder", diameter=1.5, height=0.8, base=P(0, -(r_m - 0.7), MIC_Z), axis=[0, -1, 0], name="mic hole",
      body_name="Mic Hole")
    color("Mic Hole", "#120d0a")
# grille: short vertical slots in an oval patch, cut into the back, dark behind
r_g = r_shaft(GRILLE_Z)
slots = []
for xc in (-3.3, -1.1, 1.1, 3.3):
    half = 8.8 * math.sqrt(max(0.0, 1 - (xc / 4.6) ** 2))
    n = max(1, int((2 * half + 1.0) / 3.4))
    for k in range(n):
        zc = GRILLE_Z - (n - 1) * 1.7 + k * 3.4
        slots.append((xc, zc))
c("sketch.create", plane=BACK(r_g - 1.6), name="grille slots")
for xc, zc in slots:
    c("sketch.rectangle.two_point", p0=P(-xc - 0.5, zc - 1.2), p1=P(-xc + 0.5, zc + 1.2))
c("sketch.finish")
c("solid.extrude", sketch="grille slots", distance=4, operation="cut", targets=["Shaft"], name="grille cut")
if BLOCKOUT:
  c("sketch.create", plane=BACK(r_g - 1.9), name="grille back")
  c("sketch.rectangle.rounded", p0=P(-5.6, GRILLE_Z - 12.0), p1=P(5.6, GRILLE_Z + 12.0), radius=4)
  c("sketch.finish")
  c("solid.extrude", sketch="grille back", distance=0.35, name="grille back ext", body_name="Grille Back")
  color("Grille Back", "#1a1512")
# USB-C on the back of the ferrule: vertical stadium opening, the receptacle's shell and dark tongue inside
c("sketch.create", plane=BACK(FERRULE_R - 2.6), name="usb opening")
c("sketch.slot.center_to_center", p0=P(0, USB_Z - 2.9), p1=P(0, USB_Z + 2.9), width=3.8)   # 0.3 round the 3.2 x 8.94 shell
c("sketch.finish")
c("solid.extrude", sketch="usb opening", distance=5, operation="cut", targets=["Ferrule"], name="usb opening cut")
if BLOCKOUT:   # the engineering model has the XIAO's own USB-C (stand-in) here
    c("sketch.create", plane=BACK(FERRULE_R - 3.6), name="usb shell")
    c("sketch.slot.center_to_center", p0=P(0, USB_Z - 2.87), p1=P(0, USB_Z + 2.87), width=3.2)
    c("sketch.finish")
    c("solid.extrude", sketch="usb shell", distance=2.4, name="usb shell ext", body_name="USB Shell")
    color("USB Shell", "#b9bcc0")
    c("sketch.create", plane=BACK(FERRULE_R - 3.6), name="usb mouth")
    c("sketch.slot.center_to_center", p0=P(0, USB_Z - 3.0), p1=P(0, USB_Z + 3.0), width=2.2)
    c("sketch.finish")
    c("solid.extrude", sketch="usb mouth", distance=2.5, name="usb mouth ext", body_name="USB Mouth")
    color("USB Mouth", "#141210")

# ==================================================================================================================
stage("8 soil sensor head: soft rounded square, seams (S1, S4)")
hx0, hx1, hz1 = SX - HW / 2, SX + HW / 2, HZ0 + HH
c("sketch.create", plane=FRONT(HT / 2 + 1), name="head front")
c("sketch.rectangle.rounded", p0=P(hx0, HZ0 - 0.6), p1=P(hx1, hz1 + 0.6), radius=r4(HR_F))
c("sketch.finish")
c("solid.extrude", sketch="head front", distance=HT + 2, name="head front ext", body_name="Head")
c("sketch.create", plane=SIDE(SX - 30), name="head side")
c("sketch.rectangle.rounded", p0=P(-HT / 2, HZ0), p1=P(HT / 2, hz1), radius=r4(HR_S))
c("sketch.finish")
c("solid.extrude", sketch="head side", distance=60, operation="intersect", targets=["Head"], name="head side cut")
color("Head", "#5d6166")
for tag, yy in (("front", -(HT / 2 - SEAM_IN)), ("back", HT / 2 - SEAM_IN)):
    c("sketch.create", plane=FRONT(yy + 0.25), name=f"seam {tag}")
    c("sketch.rectangle.two_point", p0=P(hx0 - 6, HZ0 - 6), p1=P(hx1 + 6, hz1 + 6))
    c("sketch.rectangle.rounded", p0=P(hx0 + 0.5, HZ0 + 0.5), p1=P(hx1 - 0.5, hz1 - 0.5), radius=r4(HR_F - 0.6))
    c("sketch.finish")
    c("solid.extrude", sketch=f"seam {tag}", distance=0.5, operation="cut", targets=["Head"], name=f"seam {tag} cut")

# ==================================================================================================================
stage("9 soil sensor: sprout emblem, top pills, prongs (S2, S3, S5)")
if not FITVAR:
    c("sketch.create", plane=FRONT(-(HT / 2 - 0.4)), name="head sprout")
    sprout(SX, HZ0 + HH / 2 - 0.5 * EMBLEM_S / 1.75, EMBLEM_S)
    c("sketch.finish")
    c("solid.extrude", sketch="head sprout", distance=1.0, name="head sprout ext", body_name="Emblem")
    color("Emblem", GOLD)
c("sketch.create", **XY(hz1 - (0.5 if BLOCKOUT else 3.0)), name="pill pockets")
for xc in (SX - PILL_X, SX + PILL_X):
    c("sketch.slot.center_to_center", p0=P(xc - (PILL_L - PILL_W) / 2, 0), p1=P(xc + (PILL_L - PILL_W) / 2, 0), width=r4(PILL_W))
c("sketch.finish")
c("solid.extrude", sketch="pill pockets", distance=2 if BLOCKOUT else 4, operation="cut", targets=["Head"], name="pill pockets cut")
for i, xc in enumerate((SX - PILL_X, SX + PILL_X)):
    c("sketch.create", **XY(hz1 - (0.9 if BLOCKOUT else S_WALL + 0.3)), name=f"pill {i+1}")   # engineering: a light-pipe plug
    c("sketch.slot.center_to_center", p0=P(xc - (PILL_L - PILL_W) / 2, 0), p1=P(xc + (PILL_L - PILL_W) / 2, 0), width=r4(PILL_W))
    c("sketch.finish")
    c("solid.extrude", sketch=f"pill {i+1}", distance=0.6 if BLOCKOUT else S_WALL, name=f"pill {i+1} ext", body_name=f"Pill {i+1}")
    color(f"Pill {i+1}", "#2a2c2e")
PRONG_Y = FS.to_enclosure((0, 0))[1] + FS.thickness / 2     # centred on the board's mid-plane (its tines run inside)
TIP = 0.275 * HW
for tag, xc in (("L", SX - PRONG_DX), ("R", SX + PRONG_DX)):
    c("sketch.create", plane=FRONT(PRONG_Y + PRONG_T / 2), name=f"prong {tag}")
    pw = PRONG_W / 2
    c("sketch.line", points=[P(xc - pw, HZ0 + (2.5 if BLOCKOUT else 0)), P(xc + pw, HZ0 + (2.5 if BLOCKOUT else 0)),
                             P(xc + pw, TIP), P(xc, 0), P(xc - pw, TIP)], closed=True)
    c("sketch.finish")
    c("solid.extrude", sketch=f"prong {tag}", distance=PRONG_T, name=f"prong {tag} ext", body_name=f"Prong {tag}")
    color(f"Prong {tag}", "#c9cdd1")      # pale grey PETG sleeves, potted solid round the tines (steel would shield them; nylon absorbs water)

# ==================================================================================================================
# ENGINEERING (not in --blockout): hollow shells, splits, openings, board mounting, stand-ins from fit.json
# ==================================================================================================================
WALL = 1.6                                          # shaft wall
def wpt(xy, h=0.0): return FW.to_enclosure(xy, h)   # wand board (x, y) -> enclosure (x, y, z)
def spt(xy, h=0.0): return FS.to_enclosure(xy, h)
if not BLOCKOUT:
    stage("10 wand shells: hollow shaft, ferrule, collar; button hole, mic hole, lens window through the wall")
    # openings through the wall first (on the solid shaft), then the cavity
    c("sketch.create", plane=FRONT(-6), name="button hole")
    c("sketch.circle.center", center=P(0, BUTTON_Z), radius=BR + 0.2)
    c("sketch.finish")
    c("solid.extrude", sketch="button hole", distance=10, operation="cut", targets=["Shaft"], name="button hole cut")
    c("sketch.create", plane=FRONT(-5), name="mic pinhole")
    c("sketch.circle.center", center=P(0, MIC_Z), radius=0.5)
    c("sketch.finish")
    c("solid.extrude", sketch="mic pinhole", distance=7, operation="cut", targets=["Shaft"], name="mic hole cut")
    # (before the cavity) trims sit on the surface only: frame and button rim lose what overlaps the shaft wall
    c("solid.combine", target="Screen Frame", tools=["Shaft"], operation="cut", keep_tools=True, name="frame trim")
    c("solid.combine", target="Button Rim", tools=["Shaft"], operation="cut", keep_tools=True, name="rim trim")
    c("sketch.create", plane=FRONT(LENS_Y), name="lens window")
    c("sketch.slot.center_to_center", p0=P(0, z0 + FRAME_W / 2), p1=P(0, z1 - FRAME_W / 2), width=LENS_W)
    c("sketch.finish")
    c("solid.extrude", sketch="lens window", distance=4, direction="negative", operation="cut", targets=["Shaft"],
      name="lens window cut")
    # cavity: the shaft's profile inset by the wall, open into the ferrule, up to a wire channel at the neck
    inner = [(SHAFT[0][0] - WALL, 26.0)] + [(r - WALL, z) for r, z in SHAFT[1:] if z <= 362]
    revolve_profile("shaft cavity", None, 26.0, inner, cut=["Shaft", "Button"])
    c("sketch.create", **XY(354), name="wire channel")
    c("sketch.circle.center", center=P(0, 0), radius=2.0)
    c("sketch.finish")
    c("solid.extrude", sketch="wire channel", distance=15.2, operation="cut", targets=["Shaft", "Collar"], name="wire channel cut")
    # button stem onto the side-push switch at the board's front edge
    bx, by, bz = wpt(FW.feature("button"))
    c("sketch.create", plane=FRONT(by - 1.8), name="button stem")      # the plunger reaches 1.6 past the board edge
    c("sketch.circle.center", center=P(1.3, BUTTON_Z), radius=1.6)
    c("sketch.finish")
    c("solid.extrude", sketch="button stem", distance=r4((r_b - WALL) + (by - 1.8) + 0.4), operation="join",
      targets=["Button"], name="button stem ext")
    # ferrule: inner floor at z 1.8, open at the top into the shaft
    revolve_profile("ferrule cavity", None, 1.8, [(6.0, 1.85), (11.0, 2.2), (13.6, 2.9), (15.0, 4.0), (15.8, 5.4)],
                    segments=[("l", [(15.8, 24.4)]), ("s", [(15.4, 26.0), (14.0, 27.3), (12.32, 28.3)]),
                              ("l", [(12.32, 29.0)])], end_axis=29.0, cut=["Ferrule"])
    # orb: flat seat on the cup, a bore for the coil + LED disc
    c("sketch.create", **XY(ORB_Z - ORB_R - 1), name="orb seat")
    c("sketch.circle.center", center=P(0, 0), radius=12)
    c("sketch.finish")
    c("solid.extrude", sketch="orb seat", distance=r4(369.0 - (ORB_Z - ORB_R - 1)), operation="cut", targets=["Orb"], name="orb seat cut")
    c("sketch.create", **XY(368.5), name="orb bore")
    c("sketch.circle.center", center=P(0, 0), radius=7.2)
    c("sketch.finish")
    c("solid.extrude", sketch="orb bore", distance=5.7, operation="cut", targets=["Orb"], name="orb bore cut")

    stage("11 wand: board rails, ferrule posts, split front/back")
    # rails: each straight long edge of the board outline gets a slotted rail from the shaft wall (gripping 0.8)
    pts = FW.outline_pts()
    rails = {"front": [], "back": []}
    for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
        if abs(xa - xb) > 1e-6 or abs(ya - yb) < 12 or abs(xa) > 10:
            continue
        y_e = -xa                                    # enclosure y of this edge (board x = -enclosure y)
        za, zb_ = sorted((wpt((xa, ya))[2], wpt((xb, yb))[2]))
        side = "front" if y_e < 0 else "back"
        za, zb_ = za + 2.0, zb_ - 2.0
        # keep rails off the battery (z 28-84, it's wider than the board), the button switch + stem, the screen glass,
        # the mic and its duct (front), and the speaker (back)
        excl = [(0, 86)] + ([(150, 190), (224, 272), (278, 310)] if side == "front" else [(160, 186), (214, 230)])   # back: speaker; the mouth-up screen FPC connector (z 220-228)
        segs = [(za, zb_)]
        for e0, e1 in excl:
            nxt = []
            for a, b in segs:
                if b <= e0 or a >= e1: nxt.append((a, b))
                else:
                    if a < e0: nxt.append((a, e0))
                    if b > e1: nxt.append((e1, b))
            segs = nxt
        for a, b in segs:
            if b - a >= 6:
                rails[side].append((y_e, a, b))
    for side, lst in rails.items():
        if not lst:
            continue
        sg = -1 if side == "front" else 1
        c("sketch.create", plane=SIDE(1.55), name=f"rails {side}")
        for y_e, za, zb_ in lst:
            n = max(2, int((zb_ - za) / 6))
            zs = [za + (zb_ - za) * k / n for k in range(n + 1)]
            wall = [P(sg * (r_shaft(zz) - WALL + 0.5), zz) for zz in zs]
            edge = [P(y_e - sg * 0.8, zb_), P(y_e - sg * 0.8, za)]
            c("sketch.line", points=wall + edge, closed=True)
        c("sketch.finish")
        c("solid.extrude", sketch=f"rails {side}", distance=2.7, operation="join", targets=["Shaft"], name=f"rails {side} ext")
        c("sketch.create", plane=SIDE(2.35), name=f"rail slots {side}")
        for y_e, za, zb_ in lst:
            c("sketch.rectangle.two_point", p0=P(y_e - sg * 0.9, za - 1), p1=P(y_e + sg * 0.3, zb_ + 1))
        c("sketch.finish")
        c("solid.extrude", sketch=f"rail slots {side}", distance=1.1, operation="cut", targets=["Shaft"], name=f"rail slots {side} cut")
    # ferrule posts: from the +X wall to the board's bottom face, M2 self-tapper from the top face
    for i, h in enumerate(FW.holes):
        x0, y0, z0_ = wpt(h, -FW.thickness)
        x_end = min(math.sqrt(15.8 ** 2 - y0 ** 2) + 0.6, math.sqrt(16.8 ** 2 - (abs(y0) + 2.5) ** 2))   # edge stays inside the 17.6 band
        c("solid.cylinder", diameter=5.0, height=r4(x_end - x0), base=P(x0, y0, z0_),
          axis="X", operation="join", targets=["Ferrule"], name=f"foot post {i+1}")
    c("sketch.create", plane=SIDE(FW.to_enclosure((0, 0))[0] + 0.5), name="post pilots")
    for h in FW.holes:
        _, y0, z0_ = wpt(h)
        c("sketch.circle.center", center=P(y0, z0_), diameter=1.7)
    c("sketch.finish")
    c("solid.extrude", sketch="post pilots", distance=6, operation="cut", targets=["Ferrule"], name="post pilots cut")
    # clamshell: back half keeps the name "Shaft", the front half becomes "Shaft (1)"
    c("solid.split_body", body="Shaft", plane="XZ", name="shaft split")

    stage("12 wand stand-ins (board parts, from fit.json) and off-board parts")
    # board
    c("sketch.create", plane=SIDE(FW.to_enclosure((0, 0))[0]), name="w pcb")
    c("sketch.line", points=[P(wpt(p)[1], wpt(p)[2]) for p in FW.outline_pts()], closed=True)
    for h in FW.holes:
        c("sketch.circle.center", center=P(wpt(h)[1], wpt(h)[2]), diameter=FW.hole_d)
    c("sketch.finish")
    c("solid.extrude", sketch="w pcb", distance=FW.thickness, name="w pcb ext", body_name="W PCB")
    color("W PCB", "#1d3b2a")
    xt = FW.to_enclosure((0, 0))[0]               # top face x (parts on the top face go toward -X)
    def wbox(body, center_yz, size_yz, h0, h1, col):
        """A box on the wand board: centre (y, z), size (y, z), from h0 to h1 above the top face (toward -X)."""
        (yc, zc), (sy, sz) = center_yz, size_yz
        c("solid.box", length=r4(h1 - h0), width=r4(sy), height=r4(sz), center=P(xt - (h0 + h1) / 2, yc, zc),
          name=body.lower(), body_name=body)
        color(body, col)
    _, xy_y, xy_z = wpt(FW.feature("xiao"))
    xs = FW.features["xiao"]["size"]
    wbox("W XIAO", (xy_y, xy_z), (xs[0], xs[1]), 0.0, 0.8, "#1f2a36")
    c("solid.box", length=1.6, width=12, height=12, center=P(xt - 1.6, xy_y - 1.5, xy_z), operation="join", targets=["W XIAO"],
      name="xiao shield")
    _, uy, uz = wpt(FW.feature("usb"))
    c("sketch.create", plane=FRONT(uy), name="w usb")
    c("sketch.slot.center_to_center", p0=P(xt - 2.4, uz - 2.87), p1=P(xt - 2.4, uz + 2.87), width=3.2)
    c("sketch.finish")
    c("solid.extrude", sketch="w usb", distance=7.35, name="w usb ext", body_name="W XIAO USB-C")
    color("W XIAO USB-C", "#c0c4c8")
    _, sy_, sz_ = wpt(FW.feature("button"))
    wbox("W Button SW", (sy_ + 1.75, sz_), (3.5, 3.5), 0.0, 1.6, "#4a4a4a")
    c("solid.cylinder", diameter=1.2, height=1.6, base=P(xt - 0.8, sy_ + 0.05, sz_), axis=[0, -1, 0], operation="join",
      targets=["W Button SW"], name="sw plunger")
    _, fy, fz = wpt(FW.feature("screen_fpc"))
    wbox("W FPC Conn", (fy, fz + 0.95), (12.6, 7.9), 0.0, 2.0, "#e8e2d0")   # FH12-13S body, mouth up the wand (Stage 5: board x -6.3..6.3, y 68.5..76.4)
    _, my_, mz_ = wpt(FW.feature("mic"))
    wbox("W Mic", (my_, mz_), (2.65, 3.5), 0.0, 1.0, "#9a9a9a")
    _, ty_, tz_ = wpt(FW.feature("tip"))
    wbox("W Tip Conn", (ty_, tz_ - 1.2), (7.0, 4.3), 0.0, 2.9, "#f0ead8")
    # off-board parts (stay in the fit check)
    _, by_, bz_ = wpt(FW.feature("battery"))
    bsz = FW.features["battery"]["size"]
    c("solid.box", length=6.0, width=bsz[0], height=bsz[1], center=P(xt - 0.2 - 3.0, by_, bz_), name="w battery", body_name="W Battery")
    color("W Battery", "#b9c2cc")
    c("solid.box", length=11.0, width=3.0, height=15.0, center=P(0, 7.6, GRILLE_Z), name="w speaker", body_name="W Speaker")
    color("W Speaker", "#2b2b2b")
    _, _, gz = wpt(FW.feature("screen"))     # glass centre z (246): no longer the FPC connector's z since it turned mouth-up
    c("solid.box", length=13.5, width=1.5, height=28.0, center=P(0, GLASS_Y + 0.75, gz), name="w screen glass",
      body_name="W Screen Glass")
    color("W Screen Glass", "#202426")
    c("solid.cylinder", diameter=3.0, height=1.0, base=P(xt + FW.thickness + 0.05, my_, mz_), axis="X", name="w mic boot",
      body_name="W Mic Boot")
    color("W Mic Boot", "#d9d4c7")
    c("solid.cylinder", diameter=14.0, height=1.6, base=P(0, 0, 369.6), name="w orb disc", body_name="W Orb Disc")
    color("W Orb Disc", "#f4f1ea")

    stage("13 sensor: hollow head, back cover (coin door), floor slots, hollow prong sleeves, ribs, pills")
    IN = S_WALL
    c("sketch.create", plane=FRONT(HT / 2 - IN + 0.5), name="head cavity front")
    c("sketch.rectangle.rounded", p0=P(hx0 + IN, HZ0 + IN), p1=P(hx1 - IN, hz1 - IN), radius=r4(HR_F - IN))
    c("sketch.finish")
    c("solid.extrude", sketch="head cavity front", distance=HT - 2 * IN + 1.0, name="head cavity ext", body_name="head cavity")
    c("sketch.create", plane=SIDE(SX - 30), name="head cavity side")
    c("sketch.rectangle.rounded", p0=P(-HT / 2 + IN, HZ0 + IN - 0.5), p1=P(HT / 2 - IN, hz1 - IN + 0.5), radius=r4(max(0.8, HR_S - IN)))
    c("sketch.finish")
    c("solid.extrude", sketch="head cavity side", distance=60, operation="intersect", targets=["head cavity"], name="head cavity side cut")
    c("solid.combine", target="Head", tools=["head cavity"], operation="cut", name="head hollow")
    # tine slots through the floor
    c("sketch.create", **XY(HZ0 - 0.5), name="tine slots")
    for xc in (SX - PRONG_DX, SX + PRONG_DX):
        c("sketch.rectangle.two_point", p0=P(xc - TINE_W / 2 - 0.2, PRONG_Y - 0.65), p1=P(xc + TINE_W / 2 + 0.2, PRONG_Y + 0.65))
    c("sketch.finish")
    c("solid.extrude", sketch="tine slots", distance=IN + 1.0, operation="cut", targets=["Head"], name="tine slots cut")
    # prong sleeves: a 1.3 x 3.6 slot from just below the tine's end up through the top, potted solid in assembly
    tine_bot = max(spt((0, min(p[1] for p in FS.outline_pts())))[2], 0.275 * HW + 1.5)   # slots stay above the tips' taper
    c("sketch.create", plane=FRONT(PRONG_Y + 0.65), name="sleeve slots")
    for xc in (SX - PRONG_DX, SX + PRONG_DX):
        c("sketch.rectangle.two_point", p0=P(xc - TINE_W / 2 - 0.2, tine_bot - 0.5), p1=P(xc + TINE_W / 2 + 0.2, HZ0 + 1))
    c("sketch.finish")
    c("solid.extrude", sketch="sleeve slots", distance=1.3, operation="cut", targets=["Prong L", "Prong R"], name="sleeve slots cut")
    # back cover (the coin door): split at the back seam; the cover keeps the name "Head", the front shell is "Head (1)"
    c("solid.split_body", body="Head", plane={"origin": [0, r4(HT / 2 - SEAM_IN), 0], "normal": [0, 1, 0]}, name="head split")
    # ribs: from the face plate onto the board's top face, from the back cover onto its bottom face (at the rests)
    yt = FS.to_enclosure((0, 0))[1]               # board top face y (it looks -Y)
    for i, rp in enumerate(FS.rests):
        x, _, z = spt(rp)
        c("solid.cylinder", diameter=3.0, height=r4(yt - 0.02 - (-HT / 2 + IN - 0.5)), base=P(x, -HT / 2 + IN - 0.5, z), axis="Y",
          operation="join", targets=["Head (1)"], name=f"front rib {i+1}")
        y_b = yt + FS.thickness + 0.02
        c("solid.cylinder", diameter=3.0, height=r4(HT / 2 - IN + 0.5 - y_b), base=P(x, y_b, z), axis="Y",
          operation="join", targets=["Head"], name=f"back rib {i+1}")

    stage("14 sensor stand-ins (from fit.json)")
    c("sketch.create", plane=FRONT(yt + FS.thickness), name="s pcb")
    c("sketch.line", points=[P(spt(p)[0], spt(p)[2]) for p in FS.outline_pts()], closed=True)
    c("sketch.finish")
    c("solid.extrude", sketch="s pcb", distance=FS.thickness, name="s pcb ext", body_name="S PCB")
    color("S PCB", "#1d3b2a")
    cx, _, cz = spt(FS.feature("coin"))
    csz = FS.features["coin"].get("size", [21.4, 21.0])
    c("solid.box", length=csz[0], width=4.2, height=csz[1], center=P(cx, yt + FS.thickness + 2.1, cz), name="s coin", body_name="S Coin Holder")
    color("S Coin Holder", "#2a2a2a")
    if "light" in FS.features:      # dropped in the Grove-size board: the ATtiny's timer paces the readings
        lx, _, lz = spt(FS.feature("light"))
        c("solid.cylinder", diameter=3.0, height=5.9, base=P(lx, yt - 1.5, lz - 1.5), name="s photo", body_name="S Phototransistor")
        color("S Phototransistor", "#e8e8f0")
    kx, _, kz = spt(FS.feature("coil"))
    c("solid.cylinder", diameter=COIL_D, height=0.6, base=P(kx, -HT / 2 + IN, kz), axis="Y", name="s coil", body_name="S Coil")
    color("S Coil", "#b8733a")

# ---- colours, output -----------------------------------------------------------------------------------------------
n_stage = len(stage_marks)
cut = stage_marks[UPTO][1] if UPTO < n_stage else len(cmds)
out = cmds[:cut]
present = set()
for cm in out:
    bn = cm["params"].get("body_name")
    if bn: present.add(bn)
out.append({"command": "browser.visibility", "params": {"visible": False, "folder": "sketches"}})
for base_ in ("Shaft", "Head"):
    if base_ in present and f"{base_} (1)" not in COLORS:
        COLORS[f"{base_} (1)"] = COLORS[base_]
    if any(cm["command"] == "solid.split_body" and cm["params"]["body"] == base_ for cm in out):
        present.add(f"{base_} (1)")
if "Readout" in present:
    for k in range(2, 14): COLORS[f"Readout ({k})"] = COLORS["Readout"]; present.add(f"Readout ({k})")
for body, col in COLORS.items():
    if body in present:
        p = {"bodies": [body], "color": col}
        if body == "Orb": p["opacity"] = 0.35
        out.append({"command": "appearance.assign", "params": p})
json.dump({"commands": out}, open(os.path.join(here, "fit_build.json" if FITVAR else "model_build.json"), "w"), indent=1)
json.dump({b: COLORS[b] for b in COLORS if b in present}, open(os.path.join(here, "model_colors.json"), "w"), indent=1)
print(f"{len(out)} commands, stages: " + ", ".join(f"{n}@{i}" for n, i in stage_marks))
