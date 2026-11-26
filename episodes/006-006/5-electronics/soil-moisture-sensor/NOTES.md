# Plantasia Soil Sensor: electronics notes (Stage 5, Rev A)

## Summary

- **Board:** a full custom 2-layer board, 1.0 mm thick, fork-shaped, the size of Seeed's Grove moisture probe (the hosts' reference). Overall 19 × 55.9 mm: a 19 × 19.7 head with an ATtiny1614, an NXP NTAG I2C plus tag and a CR1220, plus two 3.2 mm tines (the capacitive prongs) at 12 mm centres. The enclosure is 22 × 23.5 × 10.6 with 42 mm prongs, ~66 mm overall.
- **Done:** ERC 0, DRC 0 violations / 0 unconnected, fit check PASS (2026-11-25, Grove-size version).
- **Why not a XIAO carrier (a deliberate deviation from "Rev A boards: XIAO carrier"):** every ESP32 XIAO (C3, C6, S3) needs 3.0–3.6 V. A CR2032 is 3.0 V new and sags to ~2.5 V under load and with age, so an ESP32 would run out of spec for most of the cell's life. The XIAO's regulator, charger and LEDs would also drain a coin cell in months. This device needs no radio (its NFC tag is passive, powered by the wand's field) and only a few µA on average. So it gets a small custom board with an AVR that runs from 1.8 V. The microcontroller families differ on purpose. What the two boards share is the NFC data format (`../../SYSTEM.md`).

## Block diagram

```
CR1220 ── VDD (no regulator) ── ATtiny1614 ── PB2: 1 MHz square wave ── R4 ── E1 (sense tine) ~ soil ~ E2 (GND tine)
                                    │                                     └── D1 ── C6 ∥ R5 ── PA7 (ADC): moisture
                                    ├── PA3 ── R7 ── TAG_VCC ── NTAG I2C plus (I2C: PB1 SDA, PB0 SCL)
                                    │                              └── LA/LB ── coil behind the leaf emblem ⇠ wand's field
                                    └── PA2 ◂── tag FD (field detect: a tap wakes it for a fresh reading)
```

## Part choices

| Part | Why |
|---|---|
| **ATtiny1614** (VQFN-20 3 × 3) | 1.8–5.5 V, ~0.7 µA in power-down with the PIT (RTC) running from its 32 kHz ULP oscillator: the "timer" in the brief. 10-bit ADC, TWI, a timer that makes the 1 MHz probe drive, UPDI programming over one pin. It's in KiCad's library, and the maker toolchain (megaTinyCore) is easy. |
| **NXP NTAG I2C plus 2k** (NT3H2211, TSSOP-8) | The "NFC tag" and the "onboard memory" in one chip: 1,912 bytes of EEPROM that the wand reads over RF and the ATtiny writes over I2C. The RF side runs from the wand's field, so a read never wakes the microcontroller. Its field-detect pin does wake it, for a live reading. Its VCC is switched from PA3 (via R7) and is off between writes. |
| **Capacitive probe on the board's tines** | The classic capacitive soil-sensor design. E1 and E2 are 2.8 × 44 mm copper strips on both faces of each tine, under solder mask (no exposed metal, nothing to corrode), joined by a plated hole at the root. NO_COPPER keeps pours and tracks off the tines. The tines slide into Stage 4's hollow prong sleeves. Those sleeves are an open question (main NOTES Q5, FIT.md): an air gap and water-absorbing nylon weaken and drift the reading, so the recommendation is bare masked tines with sealed edges. The front end is R4 + E1's capacitance, peak-detected by a BAT54J into C6. **Its values (R4 10k, C6 100 nF, R5 1M) are first guesses: calibrate dry and wet.** |
| **CR1220 in a LINX BAT-HLD-012 holder** (bottom face, turned 90°) | ~40 mAh: about 4 years at ~1 µA. The back cover is the coin door. C1 (22 µF) carries the short 2–3 mA bursts past the cell's internal resistance. The kit copy of the footprint has a 6 mm negative pad, so tracks can run under the cell. The first version used a CR2032, but its holder alone was 24 × 21 mm. |
| Light sensor | **Dropped** when the hosts asked for the Grove-size sensor: a 3 mm phototransistor collides with the holder or the top wall in a 10.6 mm-thick head. The brief's "timer or light sensor" is met by the ATtiny's timer, and Stage 4's top pills are now vents. |
| Tag coil **off-board** | ≤ 14 mm, ~2.6 µH (around 8 turns), on a 0.3 mm ferrite sheet on the inside of the face plate, behind the emblem. The ferrite keeps the coin cell and the board's copper from detuning it. The board keeps its GND pours under it: the ferrite does the shielding. (A pour-free area under the coil was tried, but it left ground stubs that nothing joined.) C5 (not fitted) trims the tuning. |

## Pins (ATtiny1614-SS)

Picked by layout. Probe side (left): PB2 PROBE_DRV (TCA0 WO2), PA7 MOIST (AIN7). Tag side (right): PB1 SDA, PB0 SCL, PA2 TAG_FD (fully asynchronous pin: wakes from power-down), PA3 TAG_PWR. PA0 UPDI (pads on the bottom face beside the holder). PA1, PA4–PA6 and PB3 are free.

## Power budget

| State | Current |
|---|---|
| Asleep, PIT running | ~0.8 µA |
| Hourly reading: probe drive + ADC ~20 ms at ~2 mA, a 16-byte tag write with the NTAG on for ~20 ms | ~0.02 µA average |
| Wand tap (FD wake, fresh reading) | negligible |
| **Average** | **≈ 1 µA**, so the CR2032's shelf life sets the runtime (5+ years) |

## How it fits the enclosure

All the numbers are in `../../fit.json` (`boards.soil-moisture-sensor`). The board stands in the head's front-face plane, with its top face toward the emblem. It's clamped by ribs from the face plate and the back cover at (±12.3, 30), and no top-face parts sit beyond |x| 11. Stage 4's stand-ins: S PCB, S Coin Holder, S Phototransistor.

## Open questions

- The probe's front-end values and the dry and wet calibration (one-time, stored in the tag header).
- The coil's turns and the ferrite, for a 2–3 cm read range from the wand's orb.
- SIZE.md counts each 44 mm electrode as a part (it asks for 2,032 mm²). The real need is the head's 27 × 26 for the parts plus the tines, which fits.
- Should the moisture log also hold a temperature reading? The ATtiny's internal sensor is free.

## Results

- **ERC:** 0 errors (`erc.rpt`).
- **DRC:** 0 violations, 0 unconnected (`drc.rpt`).
- **Fit check:** PASS: 0 overlaps against Stage 4's `4-model/fit_model.solidcraft` (`fitcheck.md`, `fitcheck.png`).
  - 0.00 mm: the clamp ribs on the board's top face, by design.
  - 0.04 mm: the coil above the SOIC-14. About 0.12 mm in reality, since the checker reads top-face parts 0.085 mm high. That's the stack Stage 4 budgeted (coil + ferrite 0.6, 0.2 gap, parts ≤ 1.8).
  - 0.13 mm: the tines in their sleeve slots and the head's floor.
- **Getting there:**
  - First version: 27 × 72 mm with a CR2032, DRC 0/0, fit PASS (f44c682). The hosts then asked for Grove-probe size, which brought the CR1220, the shorter and slimmer tines, and no light sensor. The tines stop at z 7.6, short of the prongs' chisel tips.
  - The ATtiny1616 in VQFN-20 (0.4 mm pitch) wouldn't route in the small head. The SOIC-14 ATtiny1614 is the same family and firmware.
  - The NTAG is FIXED at (4.6, 13.9), so its antenna pins face the coil pads; the auto-fitter had pushed it against the ATtiny's pins.
- **Kit additions from this board:**
  - polygon outlines
  - `NO_POUR`; route_pcb keeps pour-only rule areas out of Freerouting's DSN, and via stitching skips pour-free areas
  - fix-up tracks keep clear of bare holes and keep-outs
  - footprints: `Electrode_Tine_2.4x36mm` (and 2.8 × 44), `BatteryHolder_LINX_BAT-HLD-012-SMT_Pad6mm`, `BatteryHolder_Keystone_3034_1x20mm_Pad9mm`, `LED_D3.0mm_Horizontal_O1.27mm_Z2.0mm_NoSilk`
  - `parts.nt3h2211()`
  - test pads now kept out of the BOM on the symbol side too (KiCad 10's parity check)
