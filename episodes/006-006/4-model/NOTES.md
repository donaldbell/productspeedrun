# Plantasia: Stage 4 notes (3D model)

## Summary (2026-11-25)

**Done:** both devices are modelled in one Solidcraft design (`model.solidcraft`), from `build_model.py`.
- The design read is in `DESIGN.md` and the system in `../SYSTEM.md`.
- Three blockout passes were compared against the art (`blockout-01..03.png`, `compare.png`). Every signature feature reads, except the carved walnut texture (left to the render).
- The engineering is done: hollow shells, a front/back clamshell, board rails and posts, openings, the coin door, hollow prong sleeves, and stand-ins read from `../fit.json`.
- Outputs: `iso.png`, `model.step`, `model.stl`, `model.glb`, and the fit-check design `fit_model.solidcraft` (`--fit`).
- Every request between the stages is closed in `../FIT.md`. **Both boards pass the fit check** against `fit_model.solidcraft` (2026-11-26: wand 0 overlaps, sensor 0 overlaps).

**Left:** nothing from the fit checks. The details below are not modelled: the ferrule-to-shaft joint, the battery foam, the mic duct (only its boot is modelled) and the coin door's screws.

**Hosts' answers (2026-11-25):**
1. Vertical USB-C slot on the back of the ferrule: **OK**.
2. Soil sensor without a XIAO (custom ATtiny + NTAG board): **OK**, no XIAO needed. Later the hosts asked Stage 5 why the sensor was so large: it's now **Grove-probe size** (22 × 23.5 × 10.6 head, 42 mm prongs), same look and proportions.
3. Ferrule 28 mm tall: **fine**.
4. Screen colour **isn't important**: a monochrome screen is fine if it offers better options (for example a longer bar that fills more of the concept's 48 mm window). Passed to Stage 5, which picks the part. Stage 5 checked the monochrome bars: the 0.91" 128×32 OLED lights less (22.4 × 5.6), and the 2.08–2.23" 256×64 bars light 50–55 mm but their glass is 17–19 wide, too wide for the shaft. So the **0.96" 80×160 IPS stays**: it fills the window best, and the firmware can draw green on black to match the concept. The 48 mm window stays the concept's size, with the lens printed black outside the 21.7 mm lit area. *Option for the hosts:* a 30–32 mm window would frame the lit area more honestly, but it would read less like the concept.

## Product size and layout

| | Wand | Soil moisture sensor |
|---|---|---|
| Overall | 400 mm (15.75 in) tall: Ø 33 orb, Ø 27.8 handle, Ø 35.2 ferrule | 22 × 10.6 × 23.5 head on 42 mm prongs (65.5 tall): Grove-probe size, at the hosts' request |
| Position in the model | at the origin, standing on its ferrule, front −Y | at x +75, prong tips on z 0, emblem −Y |
| Parts | walnut shaft (front + back clamshell, split on the XZ plane), gold ferrule (screwed to the board's foot), gold collar, solid acrylic orb, curved screen bezel + thick black cover lens, gold sprout button with a stem, gold vines + leaves (moulded relief, kept as separate bodies) | front shell (face plate + sides + floor), back cover (coin door, split at the back seam), two prong sleeves (potted solid round the tines), two pill light-pipe plugs, gold emblem |
| Wall | shaft 1.6, ferrule 1.8 | 1.2 |

Bodies named `Shaft (1)` and `Head (1)` are the front pieces of the split (Solidcraft's naming): `Shaft` / `Head` are the back half and the back cover.

### Wand inside (all from `fit.json`, board `wand`)

- **Board:** 1.0 thick, standing on edge in the YZ plane at x 2.4–3.4. Top face looks −X, parts on both faces. The outline is stepped:
  - foot 28 wide in the ferrule (z 3–24);
  - handle 17 wide;
  - a neck at the speaker and button (front edge −6.5, back edge +5.8);
  - an upper strip 10 wide, stepped back to y −3.4 behind the screen, up to z 300.
- **XIAO ESP32-S3 Plus** lies crosswise on the foot's top face. Its USB-C mouth sits at y 15.5 behind a 3.8 × 9.6 stadium opening in the ferrule's back, centre z 13. The board's top face sits at x +2.4 so the port is centred.
- **Held by:**
  - two Ø5 posts from the ferrule's +X wall into the foot, with M2 self-tappers from the top face;
  - slotted rails moulded into both shaft halves along the board's long edges, gripping 0.8 mm. There are no rails beside the battery, the button switch, the screen, the mic or the speaker.
- **Battery:** 6 × 20 × 50 LiPo (~600 mAh) beside the top face at z 31–81, x −3.8…2.2. Board parts are kept off that area.
- **Screen:** 0.96" IPS glass (13.5 × 28) at y −5.5…−4.0, behind a 2.9 mm acrylic cover lens. The glass only fits that far back at the window's top end (inner r 8.76 at z 260). Its FPC leaves the glass's lower end, folds over the board's front edge and drops into a mouth-up FH12 connector at z 220–228. Below the glass (z < 231.5) the lens's back steps forward to y −7.0 to make room, and the back rail starts at z 230, above the connector.
- **Button:** Ø15 gold cap in a Ø15.4 hole, with a stem (Ø3.2, offset x 1.3) onto a side-push EVQ-P7C at the board's front edge (z 165). The stem stops 0.2 short of the plunger.
- **Mic:** Ø1.0 pinhole at z 292. A silicone boot sits on the board's bottom face over the bottom-port mic, joined to the pinhole by a duct round the board's front edge (to model on the next pass).
- **Speaker:** 11 × 15 × 3 rectangular, behind the back grille at z 173. An Ø15 round one doesn't fit the shaft's curve.
- **Orb:** a solid acrylic sphere, cut flat to sit on the cup, with an Ø14.4 bore underneath. It holds the Ø14 disc PCB: an NFC coil on its rim and a WS2812 in the middle, under the frosted glow. The harness runs down an Ø4 channel to the board's JST at z 297.5. The NFC range with an Ø14 coil is short (~1 cm), so the check-in ritual is "touch the orb to the leaf".

### Sensor inside (board `soil-moisture-sensor`)

- **Board:** a fork-shaped custom board (ATtiny1614 + NXP NTAG I2C plus), 1.0 thick, standing in the XZ plane at y −1.6…−0.6, top face toward the emblem. Its two 3.2-wide tines are the capacitive electrodes and slide into the prong sleeves (slots 1.3 × 3.6, from z 7.1 up). The tines end at z 7.6, above the tips' taper.
- **Held by** Ø3 ribs from the face plate and the back cover at the board's rests (±8.4, 27).
- **NFC coil:** Ø14 on the inside of the face plate, behind the emblem.
- **Coin cell:** a CR1220 in its holder on the board's back face; the back cover is the coin door (split at y +3.7, 0.5 clear of the holder).
- **Pills on top:** vents with smoked plugs. The light sensor was dropped: the ATtiny's timer paces the readings, which still meets the brief's "timer or light sensor".
- **Prong sleeves:** pale grey **PETG** (or PP), **potted solid** round the tines, with **0.6 mm over each electrode face** (0.45 wall + 0.15 potting; sleeves 4.8 × 2.2). Stage 5 found hollow nylon sleeves hurt the reading: an air gap round each tine, nylon taking up 2–3 % water, and water wicking into the slot. The hosts chose to keep the sleeves' look (2026-11-26) over bare tines. Not steel, which would shield the electrodes.

## Build

```
python3 build_model.py [--blockout] [--fit]          # writes model_build.json (or fit_build.json) + model_colors.json
solidcraft-cli run model_build.json --save model.solidcraft --out model.step --out model.stl     # ~1 min
solidcraft-cli run fit_build.json --save fit_model.solidcraft                                     # ~30 s
python3 make_glb.py                                                                               # ~20 s
```

`--blockout` builds the outer form only (~25 s). Run `build_model.py` without `--fit` last, because `model_colors.json` follows the last run.

## Shortcuts and open points

- The vines, leaves, bead ring, mic ring and button rim are separate bodies that overlap the shaft's surface; on a real part they're moulded relief and paint.
- The ferrule-to-shaft joint (a bayonet or two hidden screws), the battery's foam cradle, the mic duct and the coin door's screws are described above, not modelled.
- The shaft's clamshell seam runs down both sides (x = ±r), through the vines; the paint hides it.
- The orb glow bead is a visual stand-in for the LED's light, for the renders.
