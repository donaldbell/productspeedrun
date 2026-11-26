# Board size check

From the schematic's footprints (written by `tools/kicad/size_board.py`; rerun with `tools/kicad/build.sh episodes/<slug> schematic`).

| | mm² |
|---|---|
| Parts area (71 parts) | 1362 |
| Big parts (U1, J2), with a 2 mm ring | 1062 |
| **Smallest comfortable board** | **2650** (e.g. 51 x 51, or 65 x 41) |

Parts on both faces don't make it smaller: episode 002 needed this area with parts on both faces.
Add about 4 mm to each side for mounting holes and posts if they sit outside the parts area. No side can be shorter than the biggest part, 22.8 mm, plus 8 mm.
Corners cut by a large radius, cut-outs and keep-outs (antennas, under tall parts) need extra area on top.

## Biggest parts

| Ref | Footprint | W × H mm | Note |
|---|---|---|---|
| U1 | Seeed_XIAO_ESP32S3_Plus_SMD | 19.7 × 22.8 |  |
| J2 | microSD_HC_Hirose_DM3AT-SF-PEJM5 | 15.8 × 17.8 |  |
| J3 | Hirose_FH12-13S-0.5SH_1x13-1MP_P0.50mm_Horizontal | 12.7 × 8.0 |  |
| J4 | JST_SH_SM05B-SRSS-TB_1x05-1MP_P1.00mm_Horizontal | 8.8 × 6.6 |  |
| U2 | HVQFN-40-1EP_6x6mm_P0.5mm_EP4.1x4.1mm | 7.3 × 7.3 |  |
| SW1 | SW_SPST_EVQP7C | 5.6 × 4.1 |  |
| J5 | SolderWire-0.1sqmm_1x02_P3.6mm_D0.4mm_OD1mm | 6.2 × 2.7 |  |
| J1 | SolderWire-0.1sqmm_1x02_P3.6mm_D0.4mm_OD1mm | 6.2 × 2.7 |  |
