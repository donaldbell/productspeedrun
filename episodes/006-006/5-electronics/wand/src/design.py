"""Plantasia Wand (episode 006): the parts and nets for tools/kicad.

A XIAO carrier (Rev A) on a long, stepped board standing on edge inside the wand (SYSTEM.md, fit.json):
a wide foot in the gold ferrule holds the XIAO ESP32-S3 Plus crosswise with its USB-C out of the back,
a 17 mm handle section carries the microSD card, the speaker amp, the switches for the orb LED and the
peripherals' power, and the side-push button, and a 10 mm upper strip carries the screen's FPC
connector, the PN532 NFC reader with its antenna matching, the PDM mic and the harness to the orb.

The XIAO brings the ESP32-S3 (16 MB flash, 8 MB PSRAM for Whistle speech-to-text), USB-C (charging and
the USB drive), the LiPo charger and the 3.3 V LDO. No radio is used: the product works fully offline.
"""
from schkit import *  # noqa: F401,F403
from parts import XIAO_S3_PLUS_FP, xiao_esp32s3_plus

setup("plantasia-wand", lib="plantasia", title="Plantasia Wand", company="Product Speedrun 006",
      date="2026-11-25",
      comments=["XIAO ESP32-S3 Plus carrier: PN532 NFC, microSD, PDM mic, PAM8302 speaker amp, 0.96in IPS, orb LED"],
      ns="6a1f2c58-3b7e-4d06-9c41-8e2d5f7a0006")

XIAO = xiao_esp32s3_plus()
WIRE2 = "Connector_Wire:SolderWire-0.1sqmm_1x02_P3.6mm_D0.4mm_OD1mm"

# --- Power (top-left): LiPo pads, VBAT bulk, switched 3V3 for the peripherals, orb LED supply switch
part("J1", "Connector_Generic:Conn_01x02", "LiPo", WIRE2, "", "", at(6, 20), {"1": "VBAT", "2": "GND"},
     "Solder pads for the LiPo pouch's leads (+ = pin 1); the cell has its own protection PCB", dnp=True)
cap("C1", "22uF", at(14, 20), "VBAT", "GND")
part("Q1", "Transistor_FET:AO3401A", "AO3401A", "Package_TO_SOT_SMD:SOT-23", "C15127", "AO3401A", at(28, 12),
     {"1": "PERIPH_PG", "2": "3V3", "3": "3V3_SW"},
     "P-MOSFET SOT-23: switches 3V3 to the screen, microSD, NFC reader and mic (off in deep sleep)")
res("R1", "100k", at(22, 6), "3V3", "PERIPH_PG")              # off unless the GPIO pulls the gate low
res("R2", "10k", at(22, 18), "PERIPH_EN", "PERIPH_PG")         # with C2: ~100 us soft start
part("C2", "Device:C", "10nF", "Capacitor_SMD:C_0603_1608Metric", "C57112", "CL10B103KB8NNNC", at(34, 6),
     {"1": "3V3", "2": "PERIPH_PG"}, "Capacitor, ceramic, 10 nF 50 V X7R 0603 (gate soft start)")
cap("C3", "10uF", at(38, 18), "3V3_SW", "GND")
part("Q2", "Transistor_FET:AO3401A", "AO3401A", "Package_TO_SOT_SMD:SOT-23", "C15127", "AO3401A", at(54, 12),
     {"1": "LED_PG", "2": "VBAT", "3": "VLED"}, "P-MOSFET SOT-23: high-side switch for the orb's WS2812")
res("R3", "100k", at(48, 6), "VBAT", "LED_PG")
part("Q3", "Transistor_FET:AO3400A", "AO3400A", "Package_TO_SOT_SMD:SOT-23", "C20917", "AO3400A", at(48, 24),
     {"1": "LED_NG", "2": "GND", "3": "LED_PG"}, "N-MOSFET SOT-23: drives Q2's gate from the 3.3 V GPIO")
res("R4", "100", at(40, 26), "LED_EN", "LED_NG")
res("R5", "100k", at(44, 32), "LED_NG", "GND")                # orb dark at boot and in deep sleep
cap("C4", "10uF", at(62, 18), "VLED", "GND")
res("R6", "100", at(68, 26), "LED_IO", "LED_DIN")

# --- MCU: XIAO ESP32-S3 Plus, soldered flat across the foot (bottom-left)
part("U1", XIAO, "XIAO ESP32S3 Plus", XIAO_S3_PLUS_FP, "", "102010805", at(24, 70),
     {"1": "BTN", "2": "SD_CS", "3": "LCD_CS", "4": "LCD_DC", "5": "SDA", "6": "SCL", "7": "MIC_CLK",
      "8": "MIC_DAT", "9": "SCK", "10": "MISO", "11": "MOSI",
      "15": None, "16": None, "17": None, "18": "AUDIO", "19": None, "20": None,
      "23": "LED_EN", "22": "LED_IO", "21": "PERIPH_EN",
      "12": "3V3", "13": "GND", "14": None, "32": "VBAT", "33": "GND"},
     "Seeed XIAO ESP32-S3 Plus (16 MB flash, 8 MB PSRAM, USB-C, LiPo charger, 3.3 V LDO), castellations + BAT pads reflowed to the carrier")
cap("C5", "10uF", at(44, 58), "3V3", "GND")
res("R7", "10k", at(44, 70), "3V3", "BTN")
part("SW1", "Switch:SW_Push", "BUTTON", "Button_Switch_SMD:SW_SPST_EVQP7C", "", "EVQ-P7C01P", at(44, 82),
     {"1": "BTN", "2": "GND"},
     "Side-push tact switch at the board's front edge, under the gold sprout button: wake, scan, hold = voice note")
cap("C6", "100nF", at(52, 82), "BTN", "GND")

# --- Storage: microSD on the shared SPI bus (middle-left)
part("J2", "Connector:Micro_SD_Card_Det_Hirose_DM3AT", "microSD", "Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5",
     "", "DM3AT-SF-PEJM5", at(24, 106),
     {"1": "SD_DAT2", "2": "SD_CS", "3": "MOSI", "4": "3V3_SW", "5": "SCK", "6": "GND", "7": "MISO",
      "8": "SD_DAT1", "9": None, "10": None, "SH": "GND"},
     "microSD push-push socket: voice-note WAVs, transcripts, plant log; shows up as the PLANTASIA USB drive")
res("R8", "10k", at(42, 96), "3V3_SW", "SD_CS")
res("R9", "10k", at(46, 96), "3V3_SW", "MISO")
res("R10", "10k", at(50, 96), "3V3_SW", "SD_DAT1")
res("R11", "10k", at(54, 96), "3V3_SW", "SD_DAT2")
cap("C7", "10uF", at(60, 92), "3V3_SW", "GND")
cap("C8", "100nF", at(64, 92), "3V3_SW", "GND")

# --- Screen: 0.96" 80 x 160 IPS (ST7735S) on a 13-pin 0.5 mm FPC (top-middle)
part("J3", "Connector_Generic_MountingPin:Conn_01x13_MountingPin", "LCD FPC",
     "Connector_FFC-FPC:Hirose_FH12-13S-0.5SH_1x13-1MP_P0.50mm_Horizontal", "", "FH12-13S-0.5SH(55)", at(84, 20),
     {"1": "GND", "2": "GND", "3": "LCD_A", "4": "3V3_SW", "5": "GND", "6": "GND", "7": "LCD_DC", "8": "LCD_CS",
      "9": "SCK", "10": "MOSI", "11": "LCD_RST", "12": "GND", "13": "GND", "MP": "GND"},
     "FPC connector for the 0.96in 80x160 ST7735S IPS panel (13-pin; check the panel's pinout before ordering)")
cap("C9", "1uF", at(96, 8), "3V3_SW", "GND")
res("R12", "10k", at(100, 14), "3V3_SW", "LCD_RST")           # power-on reset with C10 (the rail is switched)
cap("C10", "100nF", at(104, 14), "LCD_RST", "GND")
res("R13", "10", at(100, 26), "3V3_SW", "LCD_A")             # backlight ~10-25 mA from the switched 3.3 V (no VBAT run up the board)

# --- NFC: PN532 (I2C 0x24) with EMC filter and matching to the off-board coil in the orb (top-right)
part("U2", "RF_NFC:PN5321A3HN_C1xx", "PN532", "Package_DFN_QFN:HVQFN-40-1EP_6x6mm_P0.5mm_EP4.1x4.1mm", "",
     "PN5321A3HN/C106,51", at(130, 30),
     {"1": "GND", "2": None, "3": "GND", "4": "NFC_TX1", "5": "NFC_VDD", "6": "NFC_TX2", "7": "GND", "8": "NFC_VDD",
      "9": "NFC_VMID", "10": "NFC_RX", "11": "GND", "12": None, "13": None, "14": "NFC_OSCIN", "15": "NFC_OSCOUT",
      "16": "3V3_SW", "17": "GND", "18": "GND", "19": None, "20": None, "21": None, "22": None, "23": "3V3_SW",
      "24": None, "25": None, "26": None, "27": "SCL", "28": "SDA", "29": None, "30": None, "31": None,
      "32": None, "33": None, "34": None, "35": None, "36": "GND", "37": None, "38": "NFC_RST",
      "39": "NFC_VDD", "40": "3V3_SW", "41": "GND"},
     "NXP PN532 NFC reader (ISO 14443-A), I2C (I0 high, I1 low), reads the sensor's NTAG I2C plus")
res("R15", "4.7k", at(112, 50), "3V3_SW", "SDA")               # pull-ups on the switched rail: nothing back-powers the PN532
res("R16", "4.7k", at(116, 50), "3V3_SW", "SCL")
res("R17", "10k", at(120, 50), "3V3_SW", "NFC_RST")             # RSTPD_N high: the PN532 starts with its rail
cap("C11", "4.7uF", at(112, 14), "3V3_SW", "GND")             # VBAT / PVDD
cap("C12", "100nF", at(116, 14), "3V3_SW", "GND")
cap("C13", "4.7uF", at(144, 8), "NFC_VDD", "GND")             # DVDD (the internal LDO's output), AVDD, TVDD
cap("C14", "100nF", at(148, 8), "NFC_VDD", "GND")
cap("C15", "100nF", at(152, 8), "NFC_VDD", "GND")
cap("C16", "100nF", at(156, 8), "NFC_VMID", "GND")
part("Y1", "Device:Crystal_GND24", "27.12MHz", "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", "", "27.12 MHz 3225 CL 12 pF",
     at(130, 58), {"1": "NFC_OSCIN", "2": "GND", "3": "NFC_OSCOUT", "4": "GND"}, "Crystal 27.12 MHz, 3.2 x 2.5 mm, for the PN532")
cap("C17", "22pF", at(122, 62), "NFC_OSCIN", "GND")
cap("C18", "22pF", at(138, 62), "NFC_OSCOUT", "GND")
L_DESC = "Inductor 560 nH 0805 wire-wound, >= 300 mA, Q > 30 at 13.56 MHz (EMC filter)"
part("L1", "Device:L", "560nH", "Inductor_SMD:L_0805_2012Metric", "", "LQW21HNR56J00L", at(154, 22),
     {"1": "NFC_TX1", "2": "NFC_F1"}, L_DESC)
part("L2", "Device:L", "560nH", "Inductor_SMD:L_0805_2012Metric", "", "LQW21HNR56J00L", at(154, 40),
     {"1": "NFC_TX2", "2": "NFC_F2"}, L_DESC)
cap("C19", "220pF", at(160, 28), "NFC_F1", "GND")             # EMC low-pass ~14.4 MHz
cap("C20", "220pF", at(160, 46), "NFC_F2", "GND")
cap("C21", "68pF", at(168, 22), "NFC_F1", "ANT1")             # series matching (tune on the real coil)
cap("C22", "68pF", at(168, 40), "NFC_F2", "ANT2")
cap("C23", "100pF", at(174, 28), "ANT1", "GND")               # parallel matching (tune)
cap("C24", "100pF", at(174, 46), "ANT2", "GND")
res("R18", "1.5k", at(150, 56), "NFC_F1", "NFC_RXC")           # receive path from the filter output
part("C25", "Device:C", "1nF", "Capacitor_SMD:C_0603_1608Metric", "C1588", "CL10B102KB8NNNC", at(150, 64),
     {"1": "NFC_RXC", "2": "NFC_RX"}, "Capacitor, ceramic, 1 nF 50 V X7R 0603 (RX coupling)")
res("R19", "1k", at(142, 66), "NFC_VMID", "NFC_RX")

# --- Mic and harness to the orb (middle-right)
part("U3", "Sensor_Audio:SPH0641LU4H-1", "SPH0641LU4H-1", "Sensor_Audio:Knowles_LGA-5_3.5x2.65mm", "",
     "SPH0641LU4H-1", at(84, 66),
     {"1": "MIC_DAT", "2": "GND", "3": "GND", "4": "MIC_CLK", "5": "3V3_SW"},
     "PDM MEMS mic, bottom port (port hole through the board), behind the pinhole above the screen")
cap("C26", "100nF", at(96, 66), "3V3_SW", "GND")
part("J4", "Connector_Generic_MountingPin:Conn_01x05_MountingPin", "TIP", "Connector_JST:JST_SH_SM05B-SRSS-TB_1x05-1MP_P1.00mm_Horizontal",
     "", "SM05B-SRSS-TB", at(84, 86),
     {"1": "ANT1", "2": "ANT2", "3": "GND", "4": "LED_DIN", "5": "VLED", "MP": "GND"},
     "JST SH 5-pin side entry: harness up the shaft to the NFC coil and the WS2812 under the orb")

# --- Audio: PWM -> RC filter -> PAM8302 class-D -> speaker behind the back grille (bottom-right)
res("R20", "10k", at(110, 74), "AUDIO", "AUD_F")
res("R21", "1.5k", at(116, 82), "AUD_F", "GND")               # 3.3 V PWM down to ~0.4 Vpp
part("C27", "Device:C", "10nF", "Capacitor_SMD:C_0603_1608Metric", "C57112", "CL10B103KB8NNNC", at(120, 82),
     {"1": "AUD_F", "2": "GND"}, "Capacitor, ceramic, 10 nF 50 V X7R 0603 (PWM low-pass ~12 kHz)")
cap("C28", "100nF", at(124, 74), "AUD_F", "AMP_INP")
cap("C29", "100nF", at(124, 90), "AMP_INN", "GND")
part("U4", "Amplifier_Audio:PAM8302AAY", "PAM8302A", "Package_DFN_QFN:DFN-8-1EP_3x3mm_P0.65mm_EP1.55x2.4mm", "",
     "PAM8302AAYCR", at(140, 82),
     {"1": "AMP_EN", "2": None, "3": "AMP_INP", "4": "AMP_INN", "5": "SPK_P", "6": "VBAT", "7": "GND", "8": "SPK_N"},
     "2.5 W mono class-D amp, runs straight off the cell, shut down (SD low) between chimes")
res("R22", "100k", at(132, 94), "3V3_SW", "AMP_EN")          # amp on whenever the peripherals are (its rail is off in deep sleep)
cap("C30", "10uF", at(150, 72), "VBAT", "GND")
cap("C31", "100nF", at(154, 72), "VBAT", "GND")
part("J5", "Connector_Generic:Conn_01x02", "SPEAKER", WIRE2, "", "", at(160, 86), {"1": "SPK_P", "2": "SPK_N"},
     "Solder pads for the 15 mm speaker's leads", dnp=True)

# --- Mechanical: M2 holes in the foot (H1.. match fit.json holes), fiducials
for i in range(2):
    part("H%d" % (i + 1), "Mechanical:MountingHole", "M2", "MountingHole:MountingHole_2.2mm_M2", "", "",
         at(70 + 4 * i, 118), {}, "Mounting hole M2")
for i in range(3):
    part("FID%d" % (i + 1), "Mechanical:Fiducial", "Fiducial", "Fiducial:Fiducial_1mm_Mask2mm", "", "",
         at(82 + 4 * i, 118), {}, "Fiducial")

# --- Power flags (nets fed only by connectors or passive pins; NFC_VDD is the PN532's own LDO output)
for i, (net, xy) in enumerate((("VBAT", at(4, 32)), ("GND", at(8, 32)), ("VLED", at(12, 32)),
                                ("3V3_SW", at(16, 32))), 1):
    part("#FLG%02d" % i, "power:PWR_FLAG", "PWR_FLAG", "", "", "", xy, {"1": net}, power=True)

NOTES += [
    (at(4, 3), "POWER: LiPo pouch ~6 x 20 x 50 mm, ~500-600 mAh (own protection PCB) on J1 -> VBAT -> the XIAO's underside BAT+ pad:\n"
               "the XIAO charges it from its USB-C (100 mA) and makes 3V3. Its D16 (GPIO10) reads the cell through Seeed's divider.\n"
               "Q1 switches 3V3 -> 3V3_SW (screen, microSD, PN532, mic) from PERIPH_EN (low = on). Q2/Q3 switch VBAT -> VLED for the orb."),
    (at(4, 40), "MCU: XIAO ESP32-S3 Plus soldered flat across the foot, USB-C out of the ferrule's back. No radio: fully offline.\n"
                "D0 BTN (deep-sleep wake), D1 SD_CS, D2 LCD_CS, D3 LCD_DC, D4/D5 I2C, D6/D7 PDM mic, D8-D10 SPI (SD + screen),\n"
                "D14 AUDIO (LEDC PWM), D17 LED_EN, D18 LED data, D19 PERIPH_EN. D16 = battery ADC. D11-D13, D15 free (they were IRQ/reset/enables: tied off to route)."),
    (at(110, 3), "NFC: PN532 on I2C (0x24), polled (no IRQ line), RSTPDN pulled up so it starts with 3V3_SW. EMC filter L1/L2 + C19/C20 (~14.4 MHz), series C21/C22 and parallel\n"
                 "C23/C24 match the ~18 mm coil in the orb's base, reached through J4 and ~80 mm of twisted pair: all four are\n"
                 "placeholders to tune with a VNA on the real coil and harness (NXP AN11019). RX through R18/C25, biased from VMID."),
    (at(70, 74), "SCREEN: 0.96in 80x160 IPS, ST7735S, SPI (SCK/MOSI shared with the microSD), CS, DC; reset by RC on the switched rail.\n"
                 "Backlight anode from 3V3_SW through R13 (10R), cathode to GND: on while the wand is awake. MIC: SPH0641LU4H-1 PDM, L channel (SEL low)."),
    (at(60, 106), "AUDIO: LEDC PWM at 78 kHz on D14 -> R20/R21 divider + C27 low-pass -> PAM8302A (gain 24 dB, enabled by 3V3_SW) on VBAT -> 15 mm 8 ohm\n"
                   "speaker behind the back grille. Three chimes: healthy (rising), needs attention (two-note), no longer alive (falling)."),
]

OFF_BOARD += [
    ("BT1", "LiPo ~550 mAh", "LiPo pouch 3.7 V ~550 mAh, ~6 x 20 x 50 mm, with protection PCB, leads soldered to J1",
     "off-board", "generic 602050"),
    ("LS1", "Speaker 15 mm 8R", "Micro speaker 15 mm x 4 mm, 8 ohm 1 W, leads soldered to J5, behind the back grille",
     "off-board", "generic 1504 8R"),
    ("L3", "NFC coil", "NFC reader coil ~18 mm, 4 turns 0.3 mm enamelled wire (~1 uH), in the orb's base behind the frosted disc",
     "off-board", "hand-wound"),
    ("D1", "WS2812B on 10 mm disc", "WS2812B-5050 RGB LED on a 10 mm round breakout under the orb, wired to J4",
     "off-board", "generic WS2812B 10 mm"),
    ("W1", "Tip harness", "JST SH 5-pin to the coil (twisted pair) and the LED disc, ~80 mm up the shaft's core",
     "off-board", "JST SHR-05V-S-B + 28 AWG"),
    ("DS1", "0.96in IPS 80x160", "0.96in IPS LCD 80 x 160, ST7735S, 13-pin 0.5 mm FPC, standing at the board's front edge",
     "off-board", "ZJY096S0800TG01 (or equivalent)"),
    ("SD1", "microSD 8 GB", "microSD card, 8 GB (about 200 hours of voice notes)", "off-board", "generic"),
]
