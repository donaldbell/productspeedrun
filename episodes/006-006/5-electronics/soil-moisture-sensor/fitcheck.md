# Fit check: plantasia-sensor in the enclosure

Real board (KiCad STEP export, parts included) placed in `4-model/fit_model.solidcraft` where `fit.json` puts it, with Stage 4's stand-ins removed (S PCB, S Coin Holder). Re-run with `python3 tools/fit/fitcheck.py episodes/006-006/5-electronics/soil-moisture-sensor`.

**Result: PASS**: 0 overlaps, 5 gaps under 0.3 mm, 0 pairs the checker couldn't measure.

Board placed at enclosure x 65.5..84.5, y -1.6..-0.7, z 7.6..63.5.

## Close (under 0.3 mm)

- Head (1) to plantasia-sensor_PCB: 0.00 mm
- S Coil to SOIC-14_3.9x8.7mm_P1.27mm: 0.04 mm
- Head to plantasia-sensor_PCB: 0.13 mm
- Prong L to plantasia-sensor_PCB: 0.13 mm
- Prong R to plantasia-sensor_PCB: 0.13 mm

![fit check](fitcheck.png)
