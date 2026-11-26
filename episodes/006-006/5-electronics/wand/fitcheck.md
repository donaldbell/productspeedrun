# Fit check: plantasia-wand in the enclosure

Real board (KiCad STEP export, parts included) placed in `4-model/fit_model.solidcraft` where `fit.json` puts it, with Stage 4's stand-ins removed (W PCB, W XIAO, W XIAO USB-C, W Button SW, W FPC Conn, W Mic, W Tip Conn). Re-run with `python3 tools/fit/fitcheck.py episodes/006-006/5-electronics/wand`.

**Result: PASS**: 0 overlaps, 8 gaps under 0.3 mm, 0 pairs the checker couldn't measure.

Board placed at enclosure x 2.4..3.3, y -14.0..14.0, z 3.0..300.0.

## Close (under 0.3 mm)

- Shaft (1) to plantasia-wand_PCB: 0.03 mm
- Shaft to plantasia-wand_PCB: 0.03 mm
- Ferrule to plantasia-wand_PCB: 0.11 mm
- W Mic Boot to plantasia-wand_PCB: 0.16 mm
- W Battery to plantasia-wand_PCB: 0.18 mm
- Shaft to Crystal_SMD_3225-4Pin_3.2x2.5mm: 0.25 mm
- Ferrule to Seeed_XIAO_nRF52840: 0.27 mm
- W Speaker to plantasia-wand_PCB: 0.30 mm

![fit check](fitcheck.png)
