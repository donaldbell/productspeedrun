"""Plantasia Soil Sensor (episode 006): board outline and placement for tools/kicad.

Grove-probe size (the hosts' request): the board is a 19 x 59.5 mm fork. Coordinates are board mm (origin
at the bbox centre, +x right, +y up toward the head's top, as seen from the top face, which looks at the leaf
emblem). The outline comes from fit.json (boards.soil-moisture-sensor):
  head   x +-9.5, y 10.05..29.75 (z 43.8..63.5), chamfered corners clear of the cavity's inside radii
  tines  x +-4.4..+-7.6 (3.2 wide, centres +-6.0), y -26.15..10.05 (they stop short of the prongs' chisel tips): the capacitive prongs. E1 (sense, -x)
         and E2 (ground, +x) run down them on both faces, and NO_COPPER keeps everything else off.
Top face: the ATtiny (SOIC-14), the NTAG, the probe front end, the coil pads (coil + ferrite sit on the
face plate above, so top parts <= 1.8 mm). Bottom face: the CR1220 holder turned 90 deg, the UPDI pads in the
strip beside it, the rests at (+-8.4, 27).
"""
import pcbnew

from fitlib import load_fit
from pcbkit import add_text, circle_rect, rect_pts, silk_circle, silk_rect  # noqa: F401

FIT = load_fit(__file__)                         # ../../fit.json, board "soil-moisture-sensor"
BOARD = FIT.board_tuple()
OUTLINE = FIT.outline
BOARD_THICKNESS = FIT.thickness
HOLES = []
HOLE_KEEPOUT = 3.0

COIN = FIT.feature("coin")
ROOT_Y = 11.0                                    # electrode root holes, just inside the head

NO_PARTS = [
    ((-9.5, 25.5, -7.3, 28.5), "B"),             # rests / clamp ribs at (+-8.4, 27)
    ((7.3, 25.5, 9.5, 28.5), "B"),
]
TINE_L = [(-7.7, -26.65), (-4.3, -26.65), (-4.3, 10.05), (-7.7, 10.05)]
TINE_R = [(4.3, -26.65), (7.7, -26.65), (7.7, 10.05), (4.3, 10.05)]
NO_COPPER = [("Tine L (sense)", TINE_L), ("Tine R (ground)", TINE_R)]
NO_POUR = []

FIXED = {
    "E1": (-6.0, ROOT_Y, 0),                     # strip runs down (-y) the tine
    "E2": (6.0, ROOT_Y, 0),
    "BT1": (COIN[0], COIN[1], 90),               # bottom face, long side along y, tabs toward +-y
    "TP1": (-8.3, 14.0, 0),                      # bottom face, in the strip beside the holder
    "TP2": (-8.3, 17.0, 0),
    "TP3": (-8.3, 20.0, 0),
    "U2": (4.6, 13.9, 0),                # NTAG flat, LA (pin 1) / LB (pin 8) on its top edge under J1; FIXED so the
                                         # auto-fitter doesn't push it against U1's pins
    "FID1": (8.3, 17.5, 0),
    "FID2": (-8.3, 24.0, 0),
    "FID3": (8.3, 24.0, 0),
}
ROWS = {}
ROW_LABELS = {}

PREFER = [
    ("U1", -1.5, 20.5, 0),
    ("C3", -4.5, 26.8, 0),
    ("C1", -1.0, 27.6, 0),
    ("C2", 1.8, 26.6, 90),
    ("J1", 4.6, 17.6, 0),                # coil pads right above LA / LB
    ("C5", 4.6, 19.6, 0),
    ("R1", 3.4, 23.0, 90),
    ("R2", 5.2, 23.0, 90),
    ("R3", 7.0, 23.0, 90),
    ("R7", 3.6, 26.6, 90),
    ("C4", 5.6, 26.6, 90),
    ("R4", -3.0, 12.6, 0),
    ("D1", -6.3, 15.0, 90),
    ("C6", -6.3, 19.0, 90),
    ("R5", -6.3, 22.5, 90),
]
BOTTOM = ["BT1", "TP1", "TP2", "TP3"]

MODEL_SUBST = {}
POWER_NETS = ("/VDD",)
GND_VIA_PADS = []
PREROUTE = []


def silk(board, placed):
    pass   # no product name: every free patch of the head is copper (the coin contact, pours)
