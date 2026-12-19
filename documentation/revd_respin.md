# Rev D respin: RTL8211F cost-down (draft)

Branch `revd-rtl8211f` (also in the library submodule), started 2026-12-19. Goal: **PCB + PCBA below $10 per board.**
The audio part moves to rev E (decided 2026-12-19). The schematic is drawn (2026-12-19); the board file is still rev C.

## 1. Cost

JLCPCB Economic assembly, you solder J2/J3. Without shipping and VAT. Estimates, not quotes: fees as in
[revc_respin.md](revc_respin.md), part prices from the 2026-12-17 check, RTL8211F $1.41 from the September 2026 JLC parts list.

| Boards | Rev C | Rev C, 4 parts swapped to basic | Rev D, RTL8211F |
|---|---|---|---|
| 10 | about $12.40–12.70 | about $11.00 | **about $8.50** |
| 20 | about $10.50 | about $9.75 | **about $7.40** |

Rev D has 3 special-fee part types (PHY, jack, inductor); rev C has 8 in the JLC parts list.
Parts swap on rev C: C36 to 1 nF `C9196`; R22 11k to 2 × 22k in parallel; R30/R7 5k76/2k49 to 5k1/2k2 (0.257 × VDDIO, strap mode 3 allows 0.225–0.284).

## 2. Electrical plan

| Function | RTL8211F pins | Connection |
|---|---|---|
| I/O at 3.3 V | 28 DVDD_RG, 32 CFG_EXT = 1, 34/33 CFG_LDO = 00 | VDD_3V3; 4k7 up on LED0, 4k7 down on LED1 and LED2 |
| 1.0 V | 30 REG_OUT → 2.2 µH → 21 DVDD10, 3/8/38 AVDD10 | replaces U3 and U4. Inductor `C964122` (2.06 A; datasheet asks for at least 600 mA) |
| 3.3 V | 29 DVDD33, 11/40 AVDD33 | VDD_3V3, 10 µF X5R at pin 29 |
| PHY address 1 | 22 up, 27 and 26 down | 4k7 each. Rev C is address 0, so the device tree changes |
| RX delay on, TX delay off | 25 up, 24 down | the AM62x adds the TX delay itself; the Linux driver can override both. To confirm against the BSP |
| PLL stays on | 23 down | 4k7 |
| Jack LEDs | 33 LED1, 34 LED2 (active high with the straps above) | 470R to J1.11 and J1.14 as today. LED0 stays unused. Link/activity is set in the driver |
| Reset, interrupt | 12, 31 | as rev C, plus a 4k7 pull-up on reset |
| Bias | 39 RSET | R22 1k5 + R41 1k = 2.5k. Target is 2.49k 1 % (the datasheet gives no value; confirmed by ST support for an RTL8211F-CG design), but 2.49k is a special-fee part at JLC |
| MDIO | 14 | R21 is 1k5 instead of 2k2, as the datasheet asks |
| Cable side | 1, 2, 4, 5, 6, 7, 9, 10 | same order as the DP83867CR |

## 3. Checks before ordering

- **3.3 V rise time:** the chip needs more than 0.5 ms and may be damaged below 0.1 ms. The PocketBeagle 2's 3.3 V comes from a
  TLV62595 with 1.75 ms typical soft start (about 0.25 ms of it delay), so it should be fine. Measure it on a rev B board.
- **Off time:** 3.3 V must be off for at least 100 ms before it comes back.
- **TSN:** this chip has no 1588 support; timestamps come from the AM62x, as on rev C. Compare its delay variation if that matters to you.
- **0–70 °C** part, like the DP83867CR.

## 4. Layout: GO

Study by a Fable agent, 2026-12-19: [revd/layout_plan.md](revd/layout_plan.md) (repeat the check with `python3 documentation/revd/plan_check.py`).
Rotating the chip does not help. Passing between the header pins and entering from the board edge does.

- 5 RGMII vias against 7 on rev C, no lane worse: RX and TX_CLK none, TD0-TD3 and TX_CTRL one each. Cable pairs stay on the front.
- RD1-RD3 run 1.4-2.4 mm from the east edge, under the guide rib of the rev C enclosure: narrow the rib for rev D.
- Lane spacing beside J2 is 0.3 mm for 14 mm (rev C: 0.5 mm).
- Checked on lane centre-lines only. Not checked: cable pairs, strap resistors, decoupling, B.Cu meanders, KiCad DRC.

## 5. Still to do in the files

- Title blocks still say REV.C (Konnect cannot change them): File > Page Settings in KiCad.
- Net classes for the new nets (`RXC_PHY`, `RXCTL_PHY`, `RXD0_PHY`-`RXD3_PHY`, `VDD_1V0`) before routing.
- `ldo_1v1.kicad_sch` and `ldo_2v5.kicad_sch` are no longer used but still in the folder.
- New library symbols have no LCSC/MPN fields; the placed parts do.
