"""Plantasia Wand (episode 006): board outline and placement for tools/kicad.

Coordinates: board mm (origin at the board's centre, +x toward the wand's FRONT, +y up the wand, as
seen from the top face, which looks at the wand's -X side). The stepped outline, holes and everything
that lines up with the enclosure come from fit.json (boards.wand), which Stage 4's model reads too.

Board y vs the wand: y = z - 151.5. Regions:
  foot     y -148.5..-127.5, x +-14   XIAO ESP32-S3 Plus crosswise (top), USB-C out of the back (-x)
  handle   y -127.5..4.5,    x +-8.5  LiPo against the top face from y -122 to -69 (no top parts there),
                                      microSD (top) above it; bottom-face parts <= 2 mm tall
  neck     y 4.5..34.5,      x -5.8..6.5   side-push button at the front edge, speaker amp, speaker pads
  handle2  y 34.5..53.5,     x +-8.5
  upper    y 53.5..148.5,    x +-5 (front edge 3.4 beside the screen, y 74.5..116.5): screen FPC,
                                      mic, NFC matching caps, tip harness connector
  The PN532 sits in the handle (top face, y -36..-8): first placed up top, but then 15 nets had to squeeze past
  the screen and Freerouting never finished.

XIAO at orientation 90 (USB-C toward board -x). Its pads, relative to its centre: pins 1-7 (D0-D6) and the
extra D11-D16 castellations along y -8.26 / -8.66 (the foot's bottom edge), pins 8-14 (D7-D10, 3V3, GND, 5V)
and D17-D19 along y +8.26 / +8.66 (toward the handle), pin 1 / 14 at x -7.62 (USB end); BAT+ / BAT- at
(+5.52, -1.0) / (+5.52, +1.0).
"""
import pcbnew

from fitlib import load_fit
from pcbkit import add_text, circle_pts, circle_rect, rect_pts, silk_circle, silk_rect  # noqa: F401

FIT = load_fit(__file__)                         # ../../fit.json, board "wand"
BOARD = FIT.board_tuple()
OUTLINE = FIT.outline
BOARD_THICKNESS = FIT.thickness
HOLES = [tuple(h) for h in FIT.holes]            # H1, H2 in the foot
HOLE_KEEPOUT = 3.0

XIAO = FIT.feature("xiao")
BTN = FIT.feature("button")
FPC = FIT.feature("screen_fpc")
MIC = FIT.feature("mic")
TIP = FIT.feature("tip")
BAT = FIT.keepout("battery")

NO_PARTS = [
    ((BAT[0], BAT[1], BAT[2], BAT[3]), "F"),     # the LiPo lies against the top face
    ((-7.5, -66.5, 7.5, -60.5), "F"),            # the microSD card sticks out of its socket here
    ((MIC[0] - 2.0, MIC[1] - 2.0, MIC[0] + 2.0, MIC[1] + 2.0), "B"),   # mic duct's silicone boot (Stage 4)
]
NO_COPPER = []        # (the mic's port hole: the kit's fix-up tracks keep the hole clearance themselves now)
NO_POUR = []

FIXED = {
    "U1": (XIAO[0], XIAO[1], 90),                # USB-C toward -x: the ferrule's back opening
    "SW1": (BTN[0] - 1.73, BTN[1], 270),         # side push: body edge on the front edge, plunger out past it
    "J3": (FPC[0], FPC[1], 180),                 # FH12 mouth up the wand (+y), pads facing down the board: the
                                                 # screen nets fan out downward with the full width (mouth-to-the-
                                                 # front had its pads facing the back edge and never routed)
    "U3": (MIC[0], MIC[1] + 0.77, 0),            # port hole (footprint (0, +0.77)) on the mic feature
    "J4": (TIP[0], TIP[1], 180),           # JST SH mouth up, at the top edge
    "FID1": (12.0, -138.5, 0),
    "FID2": (-6.5, -60.0, 0),
    "FID3": (-3.0, 84.0, 0),
}
ROWS = {}
ROW_LABELS = {}

PREFER = [
    # power: cell pads + bulk between the foot and the cell (top); the peripheral switch on the foot's bottom face
    ("J1", 6.5, -125.0, 90),            # THT cell pads at the side: the middle is where every net leaves the XIAO
    ("C1", 3.0, -125.0, 90),
    ("C5", -6.5, -125.0, 90),
    ("Q1", -9.0, -136.5, 0),             # peripheral switch on the foot's empty bottom face, under the XIAO's 3V3 pin
    ("R1", -12.0, -136.5, 90),
    ("R2", -12.0, -140.0, 90),
    ("C2", -9.0, -140.5, 0),
    ("C3", -9.0, -133.0, 0),
    ("R7", -12.0, -144.0, 90),
    # microSD on the top face above the cell; its pull-ups + decoupling in a row on the top face above it
    # (a row on the bottom under the socket blocked both layers)
    ("J2", 0.0, -52.0, 0),
    ("R8", -6.4, -40.0, 0),
    ("R9", -3.2, -40.0, 0),
    ("R10", 0.0, -40.0, 0),
    ("R11", 3.2, -40.0, 0),
    ("C8", 6.4, -40.0, 0),
    ("C7", -5.5, -37.5, 0),
    # button debounce
    ("C6", 5.0, 18.5, 90),
    # speaker amp in the neck, its pads toward the speaker (back edge)
    ("U4", 0.0, 24.0, 0),
    ("C30", 3.5, 28.5, 90),
    ("C31", 3.5, 24.0, 90),
    ("C28", -3.0, 28.5, 90),
    ("C29", -3.0, 24.5, 90),
    ("R20", 0.0, 31.5, 0),
    ("R21", 3.5, 32.5, 90),
    ("C27", -3.0, 32.5, 90),
    ("R22", 3.5, 19.5, 90),
    ("J5", -7.0, 37.5, 90),             # speaker pads at handle2's back edge, beside the speaker, off the neck's trunk
    # orb LED switch in handle2 (top face)
    ("Q2", -3.0, 42.0, 0),
    ("R3", -6.0, 42.0, 90),
    ("Q3", -3.0, 47.0, 0),
    ("R4", 0.5, 47.0, 90),
    ("R5", 0.5, 43.0, 90),
    ("C4", 4.0, 42.0, 90),
    ("R6", 4.0, 47.0, 90),
    # screen: backlight resistor + FET below the FPC, reset RC + decoupling above it (top face: the bottom
    # face there is the trunk for the nets running past the screen)
    ("R13", 3.0, 64.5, 0),
    ("C9", -3.0, 64.5, 0),
    ("R12", -3.0, 62.3, 0),
    ("C10", 0.0, 62.3, 0),
    # NFC: PN532 + EMC filter + RX path on the handle's top face (room to spare), between the microSD and the neck;
    # the series / parallel matching caps sit at the top, by the harness to the coil (ANT1 / ANT2 run up the board)
    ("U2", 0.0, -25.0, 270),             # turned so pins 1-10 (TX1/TX2, TVDD/AVDD, VMID, RX) face up at the filter,
                                         # I2C faces down toward the XIAO, the oscillator pins face left
    ("Y1", -6.2, -24.5, 90),
    ("C17", -6.6, -28.6, 90),
    ("C18", -6.6, -20.4, 90),
    ("C11", -3.0, -30.6, 0),
    ("C12", 0.0, -31.2, 0),
    ("R15", 3.0, -31.6, 90),
    ("R16", 5.0, -31.6, 90),
    ("R17", 7.0, -31.6, 90),
    ("C13", 5.6, -23.0, 90),
    ("C14", 5.6, -26.6, 90),
    ("C15", 2.5, -19.6, 0),
    ("C16", -1.8, -19.6, 0),
    ("R19", -4.6, -19.2, 90),
    ("L1", 2.5, -15.2, 90),
    ("L2", -1.0, -15.2, 90),
    ("C19", 5.6, -15.2, 90),
    ("C20", -4.2, -15.2, 90),
    ("R18", 2.5, -11.0, 90),
    ("C25", -0.6, -11.0, 90),
    ("C21", -2.5, 128.0, 90),
    ("C22", 0.0, 128.0, 90),
    ("C23", -2.5, 132.0, 90),
    ("C24", 0.0, 132.0, 90),
    ("C26", -2.5, 137.5, 90),
]

# Bottom face (the wand's +X side): only a few small parts, kept off the middle, so the bottom layer is a free
# trunk for the ~15 nets that run from the XIAO up the board (first try: rows of parts there and Freerouting never
# finished); <= 2 mm tall in the handle
BOTTOM = ["Q1", "R1", "R2", "C2", "C3", "R7", "C6", "C21", "C22", "C23", "C24", "C26"]

MODELS = "${KIPRJMOD}/../../../../tools/kicad/models/"
MODEL_SUBST = {
    "U1": MODELS + "Seeed_XIAO_ESP32S3_Plus.step",
    # KiCad doesn't ship the LGA-5 model its footprint names: SPH0645's is the same 3.5 x 2.65 body
    "U3": "${KICAD10_3DMODEL_DIR}/Sensor_Audio.3dshapes/Knowles_SPH0645LM4H-6_3.5x2.65mm.step",
    # nor the HVQFN-40 one: the plain 6 x 6 QFN-40 body is the same
    "U2": "${KICAD10_3DMODEL_DIR}/Package_DFN_QFN.3dshapes/QFN-40-1EP_6x6mm_P0.5mm.step",
}
POWER_NETS = ("/VBAT", "/3V3", "/VLED", "/SPK_P", "/SPK_N")   # not 3V3_SW: 0.5 mm tracks can't reach the PN532's 0.5 mm-pitch pads
GND_VIA_PADS = []    # not U2 / U4: forced GND vias there sat on the bottom-layer trunk; Freerouting routes GND
# Ground links laid (and locked) before Freerouting, across the two places where the long nets fill both layers
# and the pours split (found on the first clean-signal build): the neck, and the start of the top strip. Plus the
# mic's two GND pads, which sit either side of its port hole.
PREROUTE = [
    ("C29.2", (-5.0, 25.42), (-5.0, 3.6), (-7.0, 1.6), (-7.0, -13.0), "C20.2"),   # along the back edge
    ("C4.2", (6.0, 44.0), (6.0, 52.2), (4.2, 52.2), (4.2, 61.5), (1.9, 61.5), "C10.2"),   # along the front edge
    ("U3.3", (1.9, MIC[1] - 0.66), (1.9, MIC[1] + 0.95), "U3.2"),
]
# Freerouting routes GND too (the default). Leaving it to the pours (ROUTE_GND = False, a kit option added for
# this board) routed faster but split the pours into islands on this narrow board: 29 unconnected against 7.
ROUTE_GND = True
# ROUTE_FIRST (kit option added for this board: long nets routed and locked first) helped while the screen's FPC
# connector faced the back edge; with the connector turned mouth-up, the plain run routes better, so it's off.
ROUTE_FIRST = []


def silk(board, placed):
    for ref in ("J5", "Y1"):              # their reference labels have no room clear of the board edge
        placed[ref].Reference().SetVisible(False)
    add_text(board, "PLANTASIA", 0.0, -20.0, pcbnew.B_SilkS, 1.4, angle=90, bold=True)
    add_text(board, "Product Speedrun 006  wand rev A", 3.0, -20.0, pcbnew.B_SilkS, 0.9, angle=90)
