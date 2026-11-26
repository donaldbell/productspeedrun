# Plantasia Wand: electronics notes (Stage 5, Rev A)

## Summary

- **Board:** a XIAO ESP32-S3 Plus carrier, 2 layers, 1.0 mm thick. It's stepped, 297 mm long: a 28 mm foot in the gold ferrule, a 17 mm handle, a 12 mm neck by the button, and a 10 mm strip up past the screen.
- **Results:** ERC 0, DRC 0 violations / 0 unconnected, fit check PASS (2026-11-26).
- **Questions for the hosts:** at the end.

How the wand and the soil sensor work together (NFC, the tag's data, pairing, power) is in `../../SYSTEM.md`. The sensor board is in `../soil-moisture-sensor/`.

## Block diagram

```
USB-C (XIAO's own, out of the ferrule's back) ── XIAO ESP32-S3 Plus ── LiPo ~550 mAh (BAT pads under the XIAO)
                                                    │ 3V3
                          Q1 P-FET (PERIPH_EN) ─────┤──── 3V3_SW ── PN532 NFC ── matching ── J4 ── coil in the orb
                                                    │              microSD (SPI)
                                                    │              0.96" IPS (SPI, FPC J3)
                                                    │              PDM mic
                       VBAT ── Q2/Q3 (LED_EN) ── VLED ── J4 ── WS2812 under the orb
                       VBAT ── PAM8302A (enabled by 3V3_SW) ── 15 mm speaker behind the back grille
                       3V3_SW ── R13 ── screen backlight (on while awake)
                       button (side push, front edge) ── D0 (deep-sleep wake)
```

## Part choices

| Part | Why |
|---|---|
| **XIAO ESP32-S3 Plus** (Seeed 102010805) | The brief rolled ESP32 and asked for on-device speech-to-text ("ideally Cactus Whistle"). Whistle was shown on an ESP32-S3 with 16 MB flash and 8 MB PSRAM (N16R8). The Plus is the only XIAO with that, and its 9 extra castellations make the pin budget fit without an expander. Soldered flat. Seeed sells it on tape and reel for carriers. The radio is unused (the episode's "works fully offline" twist), so no U.FL antenna. |
| **PN532** (HVQFN-40) | The reader every maker library supports (ISO 14443-A, reads the sensor's NTAG). I2C (I0 high, I1 low), polled (no IRQ line), and RSTPDN is pulled up so it starts with its rail. The internal LDO makes DVDD, which feeds AVDD and TVDD. |
| NFC coil **off-board** | The ritual is "touch the orb to the leaf", so the coil lives in a Ø14 disc PCB under the orb (Stage 4), with the orb's WS2812-2020 in its centre. A 5-wire JST SH harness (J4) runs ~70 mm down the core. The EMC filter (L1/L2, C19/C20) and the matching caps (C21–C24) sit on this board at the harness end. **Their values are placeholders, to tune with a VNA on the real coil and harness** (NXP AN11019). |
| microSD **Hirose DM3AT** | 1.48 mm tall push-push socket, on the top face above the LiPo. It shares SPI with the screen. Through ESP32-S3 USB mass storage, the card becomes the PLANTASIA drive. |
| **0.96" 80 × 160 IPS (ST7735S)** on a 13-pin 0.5 mm FPC (Hirose FH12) | The narrowest common colour panel (13.5 mm glass) that fits the shaft at the screen window. The glass stands just in front of the board's front edge. Its FPC leaves the glass's lower end and folds over the front edge into J3, which sits **mouth-up** just below the glass, so its pads face down the board. Bar displays (2.25" 76 × 284) are 15–17 mm wide. **The 13-pin pinout used here is the common one, so check it against the panel bought.** |
| **SPH0641LU4H-1** PDM mic | Two pins (CLK, DATA), on the ESP32-S3's I2S PDM input. Bottom port through the board. Stage 4's sealed Ø1.2 duct runs from the pinhole above the screen to a silicone boot on the bottom face. |
| **PAM8302A** + 15 mm speaker | One PWM pin (LEDC at 78 kHz, R20/R21/C27 filter and attenuate it) instead of three for an I2S amp. Runs straight off the cell. Enabled by the switched 3.3 V (R22): on while the wand is awake (~4 mA idle), off in deep sleep. |
| AO3401A + AO3400A high-side switch for the orb's WS2812 | The same as episode 004. VLED = VBAT, so the 3.3 V data clears 0.7 × VDD. |
| AO3401A switch for 3V3_SW | In deep sleep the screen, SD card (100 µA+ idle), PN532 and mic are unpowered. The I2C pull-ups sit on the switched rail, so nothing back-powers the PN532. R2/C2 soft-start it. |
| EVQ-P7C side-push switch | Mounted on the board's front edge, so it presses straight in under the gold sprout button. |

## Pin budget (XIAO ESP32-S3 Plus, all 20 GPIOs)

| Pin | GPIO | Net | Note |
|---|---|---|---|
| D0 | 1 | BTN | RTC GPIO: ext0 deep-sleep wake, 10k pull-up + 100 nF |
| D1 | 2 | SD_CS | |
| D2 | 3 | LCD_CS | strap pin (JTAG source), harmless as an output |
| D3 | 4 | LCD_DC | |
| D4 / D5 | 5 / 6 | SDA / SCL | PN532 (0x24) |
| D6 / D7 | 43 / 44 | MIC_CLK / MIC_DAT | PDM (the boot log toggles 43 once, harmless) |
| D8 / D9 / D10 | 7 / 8 / 9 | SCK / MISO / MOSI | microSD + screen |
| D11–D13, D15 | 38–40, 42 | — | free. They first carried LCD_BL, NFC_IRQ, NFC_RST and AMP_EN, but those are tied off now, to take four long nets off the routing (see below) |
| D14 | 41 | AUDIO | LEDC PWM |
| D16 | 10 | — | the Plus's own battery divider (ADC_BAT): read the cell here |
| D17 | 13 | LED_EN | orb supply |
| D18 | 12 | LED_IO | WS2812 data (RMT) |
| D19 | 11 | PERIPH_EN | low = peripherals on |

USB D+/D− stay inside the XIAO (native USB: CDC + mass storage).

## Power budget

See `SYSTEM.md`: ~20 µA asleep (with the orb's reminder breathing every 30 min), ~0.8 mAh per check-in, ~1.7 mAh per 10 s voice note with transcription, ≈ 12 mAh a day. The 6 × 20 × 50 mm LiPo (~550 mAh) lasts about 6 weeks, and the XIAO charges it at 100 mA (5–6 h).

## How it fits the enclosure

All the numbers are in `../../fit.json` (`boards.wand`). The board stands on edge in the wand's mid-plane (faces looking ±X), with its top face at X +2.4 so the XIAO's USB-C is centred in the ferrule's back. It is held by two M2 screws in the foot and edge rails up the shaft.

Parts on the top face (−X): the XIAO, microSD, PN532 with its EMC filter and crystal, the screen FPC and its passives, the mic, tip connector, button, amp and orb LED switch. The top face has nothing where the LiPo lies (y −122..−69).

The bottom face keeps only a narrow column (the peripheral switch, along the handle's back edge), the button's debounce cap and the NFC matching caps near the top. Everything ≤ 2 mm tall in the handle. That leaves the bottom layer free as a trunk for the ~15 nets that run from the XIAO up 280 mm of board.

Routing lessons from this board:
- The first placement had the PN532 at the top and rows of parts on the bottom face under the microSD. Freerouting never got below ~50 unrouted.
- A 0.5 mm power-class net (3V3_SW) can't reach a 0.5 mm-pitch QFN's pads.
- Leaving GND to the pours (`ROUTE_GND = False`, a kit option added here) was faster per pass, but it split the pours into islands on this narrow board. Freerouting routes GND again.
- Through-hole wire pads and forced GND vias in the trunk's path blocked both layers. The cell pads went to the side, the speaker pads to handle2's back edge, and the forced vias were dropped.
- Four control lines were tied off instead of wired to the XIAO, which took four long nets off the trunk: PN532 IRQ (polled instead), PN532 reset (pulled up), amp enable (on the switched rail) and backlight PWM (on the switched rail, so no dimming in Rev A). Rev B can bring them back if the XIAO moves up the board or the board gets 4 layers.
- The board's back edge widens to x −6.5 beside the screen (it helped little).
- **The real fix was turning the FPC connector mouth-up** below the glass, with its pads facing down the board. Before that, its pads faced the back edge with ~2 mm of board behind them, and the four screen nets died there in every run. The front edge widens to x 6.2 there, and Stage 4 thinned the lens's lower end and moved a rail.
- The microSD's pull-up row and the PN532 block (turned so its antenna pins face the filter) stopped walling the trunk.
- **Ground:** the long nets cut the pours into three regions, at the neck and at the start of the top strip. Two short GND links are pre-routed and locked before Freerouting (`PREROUTE`), along the back edge through the neck and along the front edge into the top strip. A third links the mic's two GND pads round its port hole.
- **Last link:** the board came from a build that routed everything but MIC_CLK (285 mm, from the XIAO to the mic). The kit's new `finish_nets.py` (now part of build.sh) routed it on a 0.1 mm grid at the board's minimums: 68 segments, 12 vias. The kit's edge band was also corrected so it keeps the true 0.45 mm round the outline's inside corners.
- Freerouting varies a lot between builds on this board (from 1 to 30 unconnected with the same inputs). A fresh `build.sh` re-routes it differently. This committed board is the clean one, so after any hand edit use `export.sh`, not `build.sh`. Stage 4's stand-ins: W PCB, W XIAO, W XIAO USB-C, W Button SW, W FPC Conn, W Mic, W Tip Conn.

The kit learned polygon outlines for this board: `fit.json` `board.outline`, `layout.OUTLINE`.

## Open questions

- **Speech-to-text speed.** Whistle on the S3 ran at about 3× real time in the test we know of. Transcription happens after the note, while the orb swirls. If that turns out too slow or the accuracy too poor, keep the WAVs and transcribe them on the computer at export time.
- **Charging at 100 mA** (the XIAO's charger) is slow for 550 mAh. Episode 005's MCP73831 at 500 mA would drop in for Rev B.
- **NFC matching** needs tuning on the real coil and harness. The 70 mm feed and the coil's closeness to the orb's metal-free cup are fine in principle, but the read range (aim: 2–3 cm) is unmeasured.
- **XIAO S3 Plus footprint:** taken from Seeed's own KiCad library (OPL). Only the castellations and the two BAT pads are used, and the other underside pads sit on the mask. Check the paste and the BAT pad positions against a real board before ordering.
- The screen's FPC pinout and pitch depend on the panel bought (0.5 mm connector version assumed).

## Results

- **ERC:** 0 errors.
- **DRC:** 0 violations, 0 unconnected (`drc.rpt`).
- **Fit check:** PASS: 0 overlaps against Stage 4's `4-model/fit_model.solidcraft` (`fitcheck.md`, `fitcheck.png`). The close gaps are designed:
  - 0.03 mm: the edge rails gripping the board
  - 0.11 mm: the ferrule's posts
  - 0.16 mm: the mic's silicone boot
  - 0.18 mm: the LiPo against the top face
  - 0.25 mm: the crystal near the shaft wall
  - 0.27 mm: the XIAO in the ferrule (the stand-in is named after the nRF52840 model it was copied from)
  - 0.30 mm: the speaker
