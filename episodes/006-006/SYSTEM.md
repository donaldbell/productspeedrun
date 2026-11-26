# Plantasia: how the two devices work together

Two devices, each with its own enclosure and board:

| Device | Board folder | What it does |
|---|---|---|
| **Wand** | `5-electronics/wand/` | Reads a plant's sensor over NFC with a tap of the orb. It shows the plant's name and moisture on the screen and lights the orb. It plays a chime for healthy, thirsty or gone, records and transcribes voice notes, and stores everything on a microSD card that shows up as a USB drive. Between check-ins it glows the orb when a plant is overdue. |
| **Soil moisture sensor** | `5-electronics/soil-moisture-sensor/` | A plain two-prong stake that stays in the pot. It runs for years on a coin cell, wakes on its own timer to measure soil moisture with its capacitive prongs, and keeps a log of readings in an NFC tag memory that the wand reads. |

The product **works fully offline** (the episode's twist), so neither device has Wi-Fi or Bluetooth turned on.

## How they talk: NFC, wand reads the sensor's tag

- **Radio:** 13.56 MHz NFC, ISO 14443-A. The sensor carries an **NFC Forum Type 2 tag with an I2C side** (NXP NTAG I2C plus 2k, NT3H2211). The sensor's microcontroller writes its readings into the tag's memory over I2C. The wand's reader (**NXP PN532**) powers the tag from its own field and reads it, so the read works even while the sensor's microcontroller is asleep. Any NFC phone can read the tag too, which helps with testing.
- **Range:** about 1 to 3 cm. The ritual is "touch the orb to the leaf": the wand's antenna coil sits in the collar under the crystal orb, and the sensor's coil sits behind the leaf emblem on the front of its head.
- **What the tag holds:** one NDEF record of type `application/vnd.plantasia.v1` (the layout is shared by both firmware projects in `plantasia_tag.h`, from Rev B onwards):
  - header (16 bytes): format version, sensor firmware version, reading interval in minutes, readings since power-on, battery mV, calibration (raw dry and wet values), and a "live" flag
  - the latest reading: moisture 0–100 % and the raw value
  - a ring buffer of 1-byte readings, one per interval: 1,440 bytes = 60 days at one an hour, newest last, with an index to the newest
- **Fresh reading on tap:** the tag's field-detect pin (FD) wakes the sensor's microcontroller when a wand's field arrives. It takes a new reading at once and writes it into the "latest" slot, about 50 ms after the tap. The wand reads the header and log first, then reads the latest slot again after 100 ms, so the screen shows a live number, not one from up to an hour ago.
- **Pairing:** none. Each tag has a factory-unique 7-byte UID. The first time the wand sees a UID, it offers to name the plant (a short voice note, transcribed, or a "Plant 3" default) and picks a plant type for the thresholds. After that the UID is the plant. The wand keeps `uid → name, type, thresholds, last check-in` in a file on its SD card.
- **Clocks:** the sensor only counts intervals. The wand turns "reading n of m" into times using the moment of the tap. The wand keeps time across deep sleep with its RTC. It sets the date from the computer when it's plugged in, because it has no network time.

## What each one decides

- **Health** (worked out on the wand from the log and the plant type's thresholds): **healthy** (in range: orb green, a rising three-note chime), **needs attention** (too dry or too wet, or drying fast: orb amber, a two-note "hmm"), **no longer alive** (at the floor for 14+ days with no watering bump: orb deep red, a falling chime). The screen shows `Name | 42%` in the matching colour, as in the concept.
- **Overdue reminder:** the wand wakes from deep sleep every 30 minutes. If any plant hasn't been checked for longer than its type's interval (default 4 days), the orb breathes softly for 2 s. A tap on the button shows which plant on the screen.

## Voice notes and USB

- Hold the multifunction button after a scan and speak. The wand records 16 kHz mono WAV to `/plants/<uid>/<date>.wav` from the PDM microphone. Releasing the button saves it and starts transcribing on the wand.
- **Transcription:** on-device, with the Cactus **Whistle** open-vocabulary speech-to-text model. This is why the wand uses the **XIAO ESP32-S3 Plus**: it has 16 MB of flash and 8 MB of PSRAM, the configuration Whistle was shown running on. It runs at about 3× real time (a 10 s note takes about 30 s), while the orb swirls. The text goes into `/plants/<uid>/notes.csv` beside the WAV. If transcription turns out too slow or too poor, the WAV is still there, and the computer can transcribe it later (an open question).
- **USB:** plugging into a computer shows a USB drive named `PLANTASIA` (ESP32-S3 native USB, mass-storage class over the SD card). It holds `plants.csv` (every reading the wand has collected, per plant), `notes.csv`, and the WAV files. No app or internet is needed. The same cable charges the wand.

## Shared parts

- **Microcontroller family: not shared, on purpose.** Every ESP32 XIAO (C3, C6, S3) needs 3.0–3.6 V. A coin cell is 3.0 V new and sags to about 2.5 V under load and with age, so an ESP32 would run out of spec for most of the cell's life. Its sleep current, and the XIAO's regulator, charger and LEDs, would also empty a coin cell in months. The sensor needs no radio of its own (its NFC tag is passive) and only a few µA. So the sensor gets a **full custom board with an ATtiny1614** (1.8–5.5 V, 0.7 µA asleep with its timer running), and the reason is in its `NOTES.md`. The wand keeps the brief's ESP32 as a XIAO carrier.
- **Shared:** the NFC data format (`plantasia_tag.h`), the 13.56 MHz air interface, and the leaf emblem in the design language.
- **Neither device has a speaker, battery or charger in common.** The wand has a rechargeable LiPo charged through the XIAO's USB-C. The sensor has a CR1220 that is swapped every few years.

## Power budgets

**Wand** (single-cell LiPo, charged by the XIAO ESP32-S3 Plus at 100 mA):

| State | Current | Notes |
|---|---|---|
| Deep sleep, with the orb reminder every 30 min | ~20 µA average | XIAO deep sleep ~14 µA. The display, SD card, NFC reader and mic share a switched 3V3 rail that is off, and the orb LED's supply is switched off too |
| Check-in (scan + screen + chime) | ~200 mA for ~15 s ≈ 0.8 mAh | PN532 field ~100 mA while polling; S3 ~50 mA; display ~20 mA; amp peaks ~250 mA |
| Voice note, 10 s + transcription 30 s | ~150 mA for 40 s ≈ 1.7 mAh | SD writes, PSRAM, CPU at 240 MHz |
| Typical day: 10 check-ins + 2 notes + sleep | ≈ 12 mAh | A 500–800 mAh cell lasts about 6–9 weeks. Charging at 100 mA takes 5–8 h (open question: a faster charger) |

**Sensor** (CR1220, ~40 mAh usable):

| State | Current | Notes |
|---|---|---|
| Asleep, with the RTC timer (internal 32 kHz oscillator) | ~0.8 µA | ATtiny1614 power-down plus PIT. The NTAG's VCC is switched off (the RF side doesn't need it) |
| Reading, every 60 min | ~2 mA × 20 ms | 1 MHz drive into the prong, peak detector, ADC, then a 4-byte tag write with the NTAG powered for ~10 ms |
| Wand tap (FD wake) | ~2 mA × 30 ms | A few times a week |
| Average | ≈ 1 µA | About 4 years on a CR1220 |

## Where things sit (proposal to Stage 4; fit.json is the contract)

- **Wand board:** a long board standing on edge in the wand's side-to-side mid-plane, so its faces look left and right. Board +y runs up the wand, and board +x points to the front (the screen and button side). At the base it widens into a **foot** that holds the XIAO ESP32-S3 Plus crosswise, with its USB-C pointing straight out of the back of the base ring: the one USB port in the control drawing. Above the foot it narrows into a strip running up past the screen. The screen (0.96" 80 × 160 IPS, 13.5 × 28 mm glass) stands at the board's front edge and faces forward, on a 13-pin FPC to a connector on the board. The multifunction button is a side-push switch on the front edge, the mic sits beside the front edge with a short sealed channel to the pinhole above the screen, and the speaker (off-board, 15 mm) sits on the back behind the grille. Two harnesses run up the shaft to the orb collar: the NFC antenna coil (2 wires) and the orb's RGB LED (3 wires).
- **Sensor board:** fork-shaped, in the plane of the head's front face. The head part carries the microcontroller, the tag chip and a CR1220 holder on the back face. The two **tines are the prongs**, like every capacitive soil sensor: one carries the sensing electrode and the other is ground, both under solder mask. They slide into thin plastic prong sleeves (or are coated and left bare). The tag's coil (off-board, about 20 mm, on a ferrite sheet) sits behind the leaf emblem.
