# Build outputs: PocketBeagle 2 Ethernet cape, rev D

Prototype files, generated with `python tools/make_build.py`. Don't edit them by hand; regenerate after every design change.
Same folder layout as [rev C](../rev.C/README.md). Nothing has been ordered or built yet.

## PCB order (JLCPCB)

Upload `fabrication/pocketbeagle2_ethernet_cap_gerber.zip`. Leave everything not listed at its default.

| Option | Select |
|---|---|
| Layers / thickness | **4 layers, 1.6 mm** |
| Dimensions | 35.3 x 72.8 mm (read from the Gerbers) |
| PCB quantity | 5 (the minimum) |
| Surface finish | **ENIG** (the PHY has 0.4 mm pitch pads) |
| Outer / inner copper | 1 oz / 0.5 oz |
| Impedance control | **Yes**, stackup **JLC04161H-3313** |
| Min via hole size / diameter | **0.2 mm / 0.45 mm** |
| Mark on PCB | Remove mark |
| Confirm production file | **Yes** |

PCB remark to paste:

> Impedance control, F.Cu, reference plane In1 (GND): 0.15 mm tracks = 50 ohm single-ended, 0.13 mm tracks with 0.2 mm gap = 100 ohm differential.
> Please adjust the track widths to your stackup and send the production file for approval.

## Assembly (JLCPCB)

Choose one pair from `assembly/` and never mix them:

| Variant | BOM | CPL |
|---|---|---|
| **JLC fits everything, headers too** | `*_bom_jlcpcb_with_headers.csv` | `*_cpl_jlcpcb_with_headers.csv` |
| You solder the headers | `*_bom_jlcpcb.csv` | `*_cpl_jlcpcb.csv` |

| Option | Select |
|---|---|
| PCBA type | **Economic** |
| Assembly side | **Top side** |
| PCBA quantity | 2 for the test order |
| Confirm parts placement | **Yes** |

- **Check U2 in the placement preview: pin 1 (the dot) must be at the bottom left, next to C3.** Its 270 degree correction comes from a
  community rotation table and from rev C's PHY; it has not been seen in the preview for this part. A wrong rotation means a dead board.
- J1's plug must open over the board edge, away from U2.
- J2/J3 (HC-PZ254-11.5L-2x18PZ, C41376109) are only in the `with_headers` files. In the preview both must sit on
  their 36 holes, on the same side as the parts. With the other pair, buy them separately (2 per cape) and solder them on that side.
- If the form refuses Economic with the 3313 stackup, ask JLCPCB. Don't change the stackup.
- Check the stock of U2 (C187932), J1 (C54408), L1 (C964122) and the headers again.

## Before paying

- Measure the 3.3 V rise time on a rev B board: it must be above 0.5 ms, below 0.1 ms can damage the RTL8211F.
- The title blocks (schematic PDF only, not the board) still say REV.C.

## DRC result (expected)

- 1 error: VOUT is joined by the PocketBeagle 2 itself, not on the cape.
- Warnings: 72 co-located holes (J2/J3 share the U1 holes), 59 field mismatches, 4 library mismatches, 5 silkscreen notices at J1 and C4.
