# Plantasia: electronics (Stage 5, Rev A)

## Summary (2026-11-26)

**Done:** both boards are routed, at DRC 0 violations / 0 unconnected, and pass the fit check against Stage 4's model.

**Questions for the hosts:**
1. **Wand trade-offs made to route a 297 mm, 10–17 mm-wide 2-layer board.** Rev B could restore these by moving the XIAO up the board or going to 4 layers:
   - the screen backlight is on whenever the wand is awake (no dimming);
   - the speaker amp is on whenever the wand is awake (~4 mA);
   - the PN532 is polled instead of interrupt-driven.
2. **Speech to text:** Whistle on the ESP32-S3 runs at about 3× real time. Is a ~30 s wait after a 10 s note OK, or should transcription happen on the computer at export?
3. **Charging:** the XIAO charges at 100 mA, so ~6 h for the ~550 mAh cell. Add a 500 mA charger in Rev B?
4. **Soil sensor at Grove-probe size:** it now runs on a CR1220 (~4 years). The light sensor was dropped (no room); the timer covers "when to read".
5. **Soil sensor prongs: sleeves or bare?** The probe is capacitive: the board's tines carry copper electrodes sealed under solder mask, and the soil's water content changes the capacitance between them (no exposed metal, so nothing corrodes and fertiliser salts barely matter). Stage 4 slides the tines into hollow nylon prong sleeves, which costs signal (an air gap round each tine), drifts (nylon absorbs water) and can read 'wet' if water gets into the slot. Recommended: **no sleeves**, the masked tines left bare below the head with their cut edges sealed (conformal coat or epoxy dip), as commercial capacitive probes do. Alternative: keep the sleeves' look in PP or PETG, thin-walled and potted solid. No board change either way; logged as an [open] request in `../FIT.md`.

**Still open (engineering):** NFC matching values to tune on the real coils; the screen's 13-pin FPC pinout to check against the panel bought; the XIAO S3 Plus footprint (from Seeed's library) to check against a real module.


Two devices, two boards. How they work together (NFC, the tag's data, pairing, power) is in `../SYSTEM.md`.

| Board | Folder | What it is |
|---|---|---|
| Wand | `wand/` | XIAO ESP32-S3 Plus carrier, 297 mm long, stepped to follow the wand's taper: PN532 NFC reader (coil in the orb), microSD, 0.96" IPS screen, PDM mic, speaker amp, orb LED switch |
| Soil moisture sensor | `soil-moisture-sensor/` | Full custom fork-shaped board at Grove-probe size (19 × 56 mm): ATtiny1614, NTAG I2C plus tag, CR1220, capacitive electrodes on the board's own tines |

Not the same microcontroller family, on purpose: no ESP32 runs from a coin cell (it needs 3.0–3.6 V). The reasons are in `../SYSTEM.md` and `soil-moisture-sensor/NOTES.md`.

Each board's `NOTES.md` has its part choices, pins, power budget, fit and open questions.
