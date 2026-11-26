# Board size check

From the schematic's footprints (written by `tools/kicad/size_board.py`; rerun with `tools/kicad/build.sh episodes/<slug> schematic`).

| | mm² |
|---|---|
| Parts area (25 parts) | 683 |
| Big parts (BT1), with a 2 mm ring | 399 |
| **Smallest comfortable board** | **1473** (e.g. 38 x 38, or 49 x 30) |

Parts on both faces don't make it smaller: episode 002 needed this area with parts on both faces.
Add about 4 mm to each side for mounting holes and posts if they sit outside the parts area. No side can be shorter than the biggest part, 37.7 mm, plus 8 mm.
Corners cut by a large radius, cut-outs and keep-outs (antennas, under tall parts) need extra area on top.

## Biggest parts

| Ref | Footprint | W × H mm | Note |
|---|---|---|---|
| BT1 | BatteryHolder_LINX_BAT-HLD-012-SMT_Pad6mm | 18.8 × 13.6 |  |
| E2 | Electrode_Tine_2.4x36mm | 2.9 × 37.7 |  |
| E1 | Electrode_Tine_2.4x36mm | 2.9 × 37.7 |  |
| U1 | SOIC-14_3.9x8.7mm_P1.27mm | 7.4 × 9.2 |  |
| U2 | TSSOP-8_4.4x3mm_P0.65mm | 7.8 × 3.6 |  |
| J1 | SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm | 3.3 × 2.6 |  |
| C1 | C_0805_2012Metric | 3.4 × 2.0 |  |
| TP3 | TestPoint_Pad_D1.5mm | 2.6 × 2.6 |  |
