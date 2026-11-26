"""Plantasia Soil Sensor (episode 006): the parts and nets for tools/kicad.

A full custom board, not a XIAO carrier: it runs for years on a coin cell (CR1220, Grove-probe sized), and every ESP32 needs 3.0-3.6 V
(a coin cell sags to ~2.5 V), so an ATtiny1614 (1.8-5.5 V, < 1 uA asleep) does the work (SYSTEM.md).

The board is a fork in the plane of the head's front face. Its two tines ARE the capacitive prongs:
E1 (the sensing electrode) and E2 (ground) are copper strips on both faces of the tines under solder
mask, inside the prong sleeves. The head carries the ATtiny, the NTAG I2C plus tag (its coil sits behind
the leaf emblem), the moisture front end, a side-looking phototransistor under the top pill, and the
CR1220 holder on the back face.
"""
from schkit import *  # noqa: F401,F403
from parts import nt3h2211

setup("plantasia-sensor", lib="plantasia", title="Plantasia Soil Sensor", company="Product Speedrun 006",
      date="2026-11-25",
      comments=["ATtiny1614 + NTAG I2C plus 2k on a CR1220: capacitive moisture on the PCB tines, light, NFC log"],
      ns="0c7d3e91-52a4-4b18-a6f0-3d9e1b2c0006")

TAG = nt3h2211()
WIRE2 = "Connector_Wire:SolderWire-0.1sqmm_1x02_P3.6mm_D0.4mm_OD1mm"
TP = "TestPoint:TestPoint_Pad_D1.5mm"

# --- Power (top-left): CR1220 holder on the back face, bulk for the cell's high internal resistance
part("BT1", "Device:Battery_Cell", "CR1220", "ProductSpeedrun:BatteryHolder_LINX_BAT-HLD-012-SMT_Pad6mm", "", "BAT-HLD-012-SMT",
     at(8, 20), {"1": "VDD", "2": "GND"}, "12 mm coin cell holder (CR1220), SMD, on the back face behind the coin door")
cap("C1", "22uF", at(18, 20), "VDD", "GND")
cap("C2", "100nF", at(24, 20), "VDD", "GND")

# --- MCU: ATtiny1614 in SOIC-14 (1.27 mm pitch routes easily in the small head), UPDI pads (bottom-left)
part("U1", "MCU_Microchip_ATtiny:ATtiny1614-SS", "ATtiny1614", "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm",
     "", "ATTINY1614-SSNR", at(24, 64),
     {"1": "VDD", "14": "GND",
      "10": "UPDI", "11": None, "12": "TAG_FD", "13": "TAG_PWR", "2": None, "3": None, "4": None,
      "5": "MOIST", "6": None, "7": "PROBE_DRV", "8": "SDA", "9": "SCL"},
     "Microchip ATtiny1614: 1.8-5.5 V, RTC/PIT wake from power-down at ~0.7 uA, 10-bit ADC, TWI, UPDI")
cap("C3", "100nF", at(40, 58), "VDD", "GND")
part("TP1", "Connector:TestPoint", "UPDI", TP, "", "", at(44, 70), {"1": "UPDI"}, "UPDI programming pad")
part("TP2", "Connector:TestPoint", "VDD", TP, "", "", at(48, 70), {"1": "VDD"}, "Programming pad: VDD")
part("TP3", "Connector:TestPoint", "GND", TP, "", "", at(52, 70), {"1": "GND"}, "Programming pad: GND")

# --- NFC tag: NTAG I2C plus 2k, powered from a GPIO only while the ATtiny writes it (top-right)
part("U2", TAG, "NT3H2211", "Package_SO:TSSOP-8_4.4x3mm_P0.65mm", "", "NT3H2211W0FTTJ", at(84, 24),
     {"7": "TAG_VCC", "4": "SCL", "6": "SDA", "5": "TAG_FD", "1": "COIL_A", "8": "COIL_B", "3": None, "2": "GND"},
     "NXP NTAG I2C plus 2k: the NFC tag the wand reads (RF-powered), plus I2C for the ATtiny to write the log")
res("R7", "100", at(62, 14), "TAG_PWR", "TAG_VCC")             # GPIO -> tag supply (passive, so ERC sees the flag)
cap("C4", "100nF", at(70, 14), "TAG_VCC", "GND")
res("R1", "10k", at(66, 26), "TAG_VCC", "SDA")                 # pull-ups on the tag's switched supply
res("R2", "10k", at(70, 26), "TAG_VCC", "SCL")
res("R3", "1M", at(70, 36), "VDD", "TAG_FD")                   # FD pulls low while a wand's field is present
part("C5", "Device:C", "22pF", "Capacitor_SMD:C_0603_1608Metric", "C1653", "0603CG220J500NT", at(100, 30),
     {"1": "COIL_A", "2": "COIL_B"}, "Capacitor, ceramic, C0G 0603: antenna trim across LA/LB (fit only if tuning needs it)",
     dnp=True)
part("J1", "Connector_Generic:Conn_01x02", "COIL", "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", "", "", at(108, 24), {"1": "COIL_A", "2": "COIL_B"},
     "Solder pads for the tag coil's leads (~20 mm, ~2.6 uH, on a ferrite sheet behind the emblem)", dnp=True)

# --- Moisture front end: 1 MHz square wave into the probe electrode, peak detector into the ADC (bottom-right)
res("R4", "10k", at(70, 56), "PROBE_DRV", "PROBE")
part("E1", "Connector_Generic:Conn_01x01", "PROBE", "ProductSpeedrun:Electrode_Tine_2.4x36mm", "", "",
     at(84, 50), {"1": "PROBE"}, "Sensing electrode: copper on both faces of one tine, under solder mask")
part("E2", "Connector_Generic:Conn_01x01", "GND", "ProductSpeedrun:Electrode_Tine_2.4x36mm", "", "",
     at(84, 62), {"1": "GND"}, "Ground electrode: copper on both faces of the other tine, under solder mask")
part("D1", "Diode:BAT54J", "BAT54J", "Diode_SMD:D_SOD-323F", "", "BAT54J,115", at(78, 70), {"1": "MOIST", "2": "PROBE"},
     "Schottky diode SOD-323F: peak detector (low drop at coin-cell voltage)")
cap("C6", "100nF", at(90, 76), "MOIST", "GND")
res("R5", "1M", at(96, 76), "MOIST", "GND")                    # bleeds C6 between readings

# --- Mechanical: fiducials (no screw holes: the head is clamped between the front plate and back cover)
for i in range(3):
    part("FID%d" % (i + 1), "Mechanical:Fiducial", "Fiducial", "Fiducial:Fiducial_1mm_Mask2mm", "", "",
         at(60 + 4 * i, 100), {}, "Fiducial")

for i, (net, xy) in enumerate((("VDD", at(4, 32)), ("GND", at(8, 32)), ("TAG_VCC", at(12, 32))), 1):
    part("#FLG%02d" % i, "power:PWR_FLAG", "PWR_FLAG", "", "", "", xy, {"1": net}, power=True)

NOTES += [
    (at(4, 3), "POWER: CR1220 (3.0 V, ~40 mAh) straight onto VDD, no regulator. Average ~1 uA, so ~4 years, limited by the cell's\n"
               "shelf life. C1 22 uF carries the 2-3 mA bursts past the cell's internal resistance. No reverse protection: the holder is keyed."),
    (at(4, 40), "MCU: ATtiny1614 at 5 MHz (OK down to 1.8 V). Asleep in power-down with the PIT on the 32 kHz ULP oscillator: wakes hourly.\n"
                "Pins picked by layout: probe + light side PB2 PROBE_DRV (TCA0 WO2, 1 MHz), PA7 MOIST (AIN7), PA6 LIGHT (AIN6), PA5 LIGHT_EN;\n"
                "tag side PB1/PB0 SDA/SCL, PA2 TAG_FD (fully async: wakes on a wand's field), PA3 TAG_PWR. UPDI on PA0 (TP1-TP3)."),
    (at(62, 3), "TAG: NTAG I2C plus 2k. The RF side runs from the wand's field, so the log reads even when the ATtiny sleeps.\n"
                "TAG_VCC (PA4) powers its I2C side only while writing (4-byte pages, ~4 ms each). FD -> PA6: tap = fresh reading.\n"
                "Coil ~2.6 uH resonates with the chip's 50 pF; C5 (DNP) trims it."),
    (at(62, 86), "MOISTURE: PB2 drives a 1 MHz square wave through R4 into E1 (the tine electrode). Wet soil adds capacitance to E2 (ground),\n"
                 "so the amplitude at E1 falls; D1 + C6 hold its peak and the ADC reads MOIST after ~5 ms. R5 bleeds C6.\n"
                 "Calibrate dry (air) and wet (water) once; the values go in the tag header. LIGHT: Q1 + R6, powered from PA3 for the reading only."),
]

OFF_BOARD += [
    ("BT2", "CR1220", "Lithium coin cell 3 V, ~40 mAh", "off-board", "CR1220"),
    ("L1", "Tag coil", "NFC tag coil ~14 mm, ~2.6 uH (about 8 turns 0.15 mm enamelled wire), on a 0.3 mm ferrite sheet behind the emblem",
     "off-board", "hand-wound + ferrite sheet"),
]
