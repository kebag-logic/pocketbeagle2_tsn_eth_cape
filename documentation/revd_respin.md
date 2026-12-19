# Rev D respin: RTL8211F cost-down (draft)

Branch `revd-rtl8211f` (also in the library submodule), started 2026-12-19. Goal: **PCB + PCBA below $10 per board.**
The audio part moves to rev E (decided 2026-12-19). Schematic and board are drawn and [reviewed](revd/review/review.md) (2026-12-19). Order files: [build/rev.D/](../build/rev.D/README.md).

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

## 4. Layout: longer board, everything on one side

Decided by the owner on 2026-12-19:

- All parts sit on the PocketBeagle side, with the header bodies. Only the test points are on the outer side.
- The board is about 17.5 mm longer (72.8 instead of 55.3 mm), so the jack (HR911130A, 13.3 mm tall) sits past the PocketBeagle's front edge. Headers and the 11.1 mm gap stay as they are.
- The enclosure is redone after the board.

Looked at and dropped: recessed jack with a separate transformer (harder EMI), no transformer (no isolation), raised headers (special part, taller stack).

The plan for this version is [revd/long_board/plan.md](revd/long_board/plan.md). After the review, the 3.3 V feed became copper areas on In2, the converter copper was widened, the design rules file was repaired (its later rules never ran, on rev C too) and C14/C18 went from 15 to 18 pF. [revd/layout_plan.md](revd/layout_plan.md) is the first study, with the parts on the outer side; it no longer applies.

## 5. Still to do in the files

- Title blocks still say REV.C (Konnect cannot change them): File > Page Settings in KiCad.
- `ldo_1v1.kicad_sch` and `ldo_2v5.kicad_sch` are no longer used but still in the folder.
- New library symbols have no LCSC/MPN fields; the placed parts do.
