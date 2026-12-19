# Rev D layout plan: RTL8211F-CG RGMII, PocketBeagle 2 Ethernet cape

Date 2026-12-19. Coordinates are board coordinates in mm, y down, as in `pocketbeagle2_ethernet_cap.kicad_pcb`.
Nothing in the repository was changed. Scripts and pictures are next to this file:

- `plan_check.py`: the plan as geometry, plus the checker. Run `python3 plan_check.py`.
- `all.png`, `phy.png`, `east.png`: drawings of the plan (dashed = B.Cu).
- `plan.json`: every lane and pad of the plan, machine-readable.

## 1. Result

All six RX lanes stay on F.Cu with no via. TX_CLK also stays on F.Cu with no via. TD0 to TD3 and TX_CTRL take one via
each. That is 5 RGMII vias against 7 on rev C, and no lane is worse than on rev C.

| Lane | Rev C vias | Rev D vias |
|---|---|---|
| RD0, RD1, RD2, RD3, RX_CTRL, RX_CLK | 0 | 0 |
| TD0, TD1, TD2, TD3 | 1 | 1 |
| TX_CTRL | 2 | 1 |
| TX_CLK | 1 | 0 |

## 2. Why rotating the chip does not help, and what does

The pin order round a package keeps its direction under any rotation. Only mounting the chip on the back would
reverse it, and the back is excluded. Seen from the chip, the receive pins run RXD3, RXD2, RXD1, RXD0, RXCTL, RXC
(pins 22 to 27); the header, entered from the PHY side, wants the opposite order for the four data lanes.

| Rotation (as seen on the front) | MDI pins | RX pins | Effect |
|---|---|---|---|
| 0°, datasheet figure 4 as printed | south, facing the jack | north | the only one that meets rule 1. Pairs like rev C |
| 90° clockwise | west | east, facing J2 | data order still reversed against J2. All four pairs turn 90° round the chip corner, about 5 to 8 mm longer and unequal |
| 90° counter-clockwise | east | west, away from J2 | RX must go round the chip. Pairs turn 90° |
| 180° | north | south, under the MDI exit | pairs wrap round the chip, about 10 mm longer, and close off the RGMII side |
| 45° | south-west or south-east | — | same pin order, asymmetric pairs, no gain |

What does solve it: header pins are points. A lane that reaches its pin from the far (board-edge) side sees the pin
row mirrored, which is exactly the RTL8211F order. RD0 to RD3 therefore go down past their pins, cross J2 between
pins, and come back up along the east edge. Two lanes are then left out of place:

- RX_CTRL is the outermost lane of the bundle and its pin (J2.19) is the first one reached, so it needs nothing.
- RX_CLK must become the innermost lane. It runs east under the bodies of the five other RX series resistors,
  between their pads. This is the only place the resistor trick is used.

## 3. Channel capacities used (checked against the real footprints)

| Channel | Copper gap | 0.15 mm lanes at 0.15 mm clearance |
|---|---|---|
| Between two header pads (1.7 mm pads, 2.54 mm pitch), also between the two columns | 0.84 mm | 2 (needs 0.75; pad clearance 0.195) |
| East edge strip, outer column pad to edge clearance (x 211.53 to 213.75) | 2.22 mm | 7 at 0.3 pitch; the plan uses 3 at 0.45 |
| Between the pads of `KL_Footprints:R_0402` (pads ±0.51, 0.54 long) | 0.48 mm | 1 (clearance 0.165) |
| 0603, IPC nominal (pads ±0.825, 0.8 long) | 0.85 mm | 2. Not used |
| `KL_Footprints:R_1206` | 1.80 mm | 5. Not used |

## 4. Placement

PHY U2, RTL8211F-CG, QFN-40 5 x 5: **centre (196.56, 87.00), orientation as datasheet figure 4** (pin 1 south-west,
pins 1 to 10 on the south side, west to east). Assumed land pattern: pads 0.2 x 0.85 centred 2.45 from the centre,
exposed pad 3.7 x 3.7. MDI pad row at y 89.45 (rev C: 89.24), centred on the jack as on rev C.

Pin positions used: RXC (195.96, 84.55), RXCTL 196.36, RXD0 196.76, RXD1 197.16, RXD2 197.56, RXD3 197.96,
DVDD10 198.36; east side x 199.01: TXC y 85.20, TXCTL 85.60, TXD0 86.00, TXD1 86.40, TXD2 86.80, TXD3 87.20,
MDIO 87.60, MDC 88.00, PHYRSTB 88.40, AVDD33 88.80.

Series resistors, all 22 Ω 0402 (same part as rev C):

| Part | Orientation | PHY-side pad | Header-side pad |
|---|---|---|---|
| R RX_CLK | north-south, half a body lower than the row | (195.80, 81.32) | (195.80, 80.30) |
| R RX_CTRL | north-south | (196.95, 80.81) | (196.95, 79.79) |
| R RD0 | north-south | (197.90, 80.81) | (197.90, 79.79) |
| R RD1 | north-south | (198.85, 80.81) | (198.85, 79.79) |
| R RD2 | north-south | (199.80, 80.81) | (199.80, 79.79) |
| R RD3 | north-south | (200.75, 80.81) | (200.75, 79.79) |
| R TX_CLK | east-west | (201.60, 83.83) | (202.62, 83.83) |
| R TX_CTRL | east-west | (201.60, 84.78) | (202.62, 84.78) |
| R TD0 | east-west | (201.60, 85.72) | (202.62, 85.72) |
| R TD1 | east-west | (201.60, 86.67) | (202.62, 86.67) |
| R TD2 | east-west | (201.60, 87.62) | (202.62, 87.62) |
| R TD3 | east-west | (201.60, 88.58) | (202.62, 88.58) |

RX resistors are 3.3 to 4.9 mm from the PHY pins (rev C: 3.4 to 4.2). TX resistors are 2.7 to 3.2 mm from the pins.

TX vias (0.45 / 0.2), one per lane, in a column at x 203.40: TX_CTRL y 84.78, TD0 85.72, TD2 87.62, TD3 88.58,
TD1 89.45. TD1 goes round the east of the TD2 and TD3 vias on F.Cu so that its via is the southernmost; this puts the
three west-bound lanes in the right order on B.Cu.

Other parts in the checker (boxes only): C DVDD10 (pin 21) pads (199.10, 84.35) / (200.06, 84.35); C AVDD33 (pin 11)
at (199.20, 89.24 / 90.20); slow-signal vias MDIO (200.90, 89.40), MDC (200.35, 89.95), PHYRSTB (199.90, 90.75).

## 5. Lanes

Lengths: cape copper (PHY pin to resistor, plus resistor to header pin) + PocketBeagle module length
(`documentation/handover_revb_respin.md`) + 1.02 per resistor + 1.6 per via, as on rev C.

| Lane | Layer | Vias | Cape copper | Module | Total | Path |
|---|---|---|---|---|---|---|
| RX_CLK | F | 0 | 34.78 | 56.00 | 91.80 | east at y 80.30 under the five RX resistors, down the corridor as its westmost RX lane, into J2.34 from the north-west |
| RX_CTRL | F | 0 | 56.48 | 34.31 | 91.81 | outermost loop (to y 61.79), down x 206.90, through the gap J2.18/J2.20 (y 82.71), into J2.19 |
| RD0 | F | 0 | 44.85 | 45.94 | 91.81 | loop to y 73.40, corridor, gap J2.28/J2.30 (y 95.26), into J2.27 from the south-west |
| RD1 | F | 0 | 52.17 | 38.61 | 91.80 | loop to y 73.70 with a 1.5 mm trombone, corridor, same gap (y 95.56), both columns, north on x 211.85, into J2.25 from the east |
| RD2 | F | 0 | 52.40 | 38.39 | 91.81 | loop to y 75.70, corridor, gap J2.30/J2.32 (y 97.80), both columns, north on x 212.30, into J2.23 from the east |
| RD3 | F | 0 | 53.70 | 37.08 | 91.80 | loop to y 76.71, corridor, same gap (y 98.10), north on x 212.75, into J2.21 from the east |
| TX_CLK | F | 0 | 43.16 | 62.03 | 106.21 | innermost corridor lane; 14.2 mm accordion in the pocket above the jack (x 201.4 to 205.2, y 91.50 to 92.85); gap J2.34/J2.36 (y 103.03), into J2.35 |
| TX_CTRL | F + B | 1 | 29.27 | 74.32 | 106.21 | B.Cu north on x 203.40, into J2.2. Sets the TX length |
| TD0 | F + B | 1 | 73.56 | 30.03 | 106.21 | B.Cu north on x 204.30, into J2.4. 45.8 mm meander, east of its trunk (x 204.6 to 206.9) |
| TD1 | F + B | 1 | 53.00 | 50.59 | 106.21 | B.Cu south of the PHY (y 93.10), west corridor x 186.45, into J3.31. 15.4 mm meander |
| TD2 | F + B | 1 | 83.64 | 19.95 | 106.21 | B.Cu north on x 202.40, diagonal north-west, gap J3.9/J3.11, into J3.10. 50.1 mm meander |
| TD3 | F + B | 1 | 95.24 | 8.35 | 106.21 | B.Cu north on x 201.80, west on y 79.20, into J3.19. 64.5 mm meander |

Matching: the six RX lanes are equal within 0.01 mm as drawn (rev C: data 86.28, clock 100.37, so rev D removes the
14 mm clock offset). TX is equal once the four B.Cu meanders (176 mm in all; rev C has about the same) are drawn in the
empty north half of B.Cu; they are not drawn here. The project rule is 5 mm. The timing budget is about 200 ps, 30 mm
(RTL8211F table 58: 1.2 ns setup and hold at its outputs with the internal 2 ns delay, 1.0 ns needed at the inputs).

Corridor west of J2 (lane centre x), 0.3 mm pitch:

| y range | RX_CTRL | RD0 | RD1 | RD2 | RD3 | RX_CLK | TX_CLK |
|---|---|---|---|---|---|---|---|
| to 82.4 | 206.90 | 206.60 | 206.30 | 206.00 | 205.70 | 205.40 | — |
| 85 to 95 | left | 206.90 | 206.60 | 206.30 | 206.00 | 205.70 | 205.40 |
| 96.5 to 97.5 | | left | left | 206.90 | 206.60 | 206.30 | 206.00 |
| 99 to 102 | | | | left | left | 206.90 | 206.60 |

### Centre-lines

F.Cu, PHY pin to resistor:

| Net | Points |
|---|---|
| RXC | (195.96, 84.55) → (195.96, 81.90) → (195.80, 81.74) → (195.80, 81.32) |
| RXCTL | (196.36, 84.55) → (196.36, 81.79) → (196.95, 81.20) → (196.95, 80.81) |
| RXD0 | (196.76, 84.55) → (196.76, 82.34) → (197.90, 81.20) → (197.90, 80.81) |
| RXD1 | (197.16, 84.55) → (197.16, 82.89) → (198.85, 81.20) → (198.85, 80.81) |
| RXD2 | (197.56, 84.55) → (197.56, 83.44) → (199.80, 81.20) → (199.80, 80.81) |
| RXD3 | (197.96, 84.55) → (197.96, 83.99) → (200.75, 81.20) → (200.75, 80.81) |
| TXC | (199.01, 85.20) → (200.15, 85.20) → (201.53, 83.83) → (201.60, 83.83) |
| TXCTL | (199.01, 85.60) → (200.40, 85.60) → (201.22, 84.78) → (201.60, 84.78) |
| TXD0 | (199.01, 86.00) → (200.90, 86.00) → (201.18, 85.72) → (201.60, 85.72) |
| TXD1 | (199.01, 86.40) → (200.90, 86.40) → (201.18, 86.67) → (201.60, 86.67) |
| TXD2 | (199.01, 86.80) → (200.40, 86.80) → (201.23, 87.62) → (201.60, 87.62) |
| TXD3 | (199.01, 87.20) → (200.15, 87.20) → (201.53, 88.58) → (201.60, 88.58) |

F.Cu, resistor to header (RX, TX_CLK) or to via (TX):

| Net | Points |
|---|---|
| RX_CLK | (195.80, 80.30) → (204.30, 80.30) → (205.40, 81.40) → (205.40, 84.50) → (205.70, 84.80) → (205.70, 96.50) → (206.30, 97.10) → (206.30, 98.30) → (206.90, 98.90) → (206.90, 100.67) → (207.99, 101.76) |
| RX_CTRL | (196.95, 79.79) → (196.95, 62.09) → (197.25, 61.79) → (206.60, 61.79) → (206.90, 62.09) → (206.90, 82.40) → (207.21, 82.71) → (209.26, 82.71) → (210.53, 83.98) |
| RD0 | (197.90, 79.79) → (197.90, 73.70) → (198.20, 73.40) → (206.30, 73.40) → (206.60, 73.70) → (206.60, 83.30) → (206.90, 83.60) → (206.90, 94.96) → (207.20, 95.26) → (209.41, 95.26) → (210.53, 94.14) |
| RD1 | (198.85, 79.79) → (198.85, 74.00) → (199.15, 73.70) → (201.60, 73.70) → (201.80, 73.90) → (201.80, 75.04) → (202.00, 75.24) → (202.40, 75.24) → (202.60, 75.04) → (202.60, 73.90) → (202.80, 73.70) → (206.00, 73.70) → (206.30, 74.00) → (206.30, 83.60) → (206.60, 83.90) → (206.60, 95.26) → (206.90, 95.56) → (211.55, 95.56) → (211.85, 95.26) → (211.85, 92.00) → (211.45, 91.60) → (210.53, 91.60) |
| RD2 | (199.80, 79.79) → (199.80, 76.00) → (200.10, 75.70) → (205.70, 75.70) → (206.00, 76.00) → (206.00, 83.90) → (206.30, 84.20) → (206.30, 95.90) → (206.90, 96.50) → (206.90, 97.50) → (207.20, 97.80) → (212.00, 97.80) → (212.30, 97.50) → (212.30, 89.46) → (211.90, 89.06) → (210.53, 89.06) |
| RD3 | (200.75, 79.79) → (200.75, 77.01) → (201.05, 76.71) → (205.40, 76.71) → (205.70, 77.01) → (205.70, 84.20) → (206.00, 84.50) → (206.00, 96.20) → (206.60, 96.80) → (206.60, 97.80) → (206.90, 98.10) → (212.45, 98.10) → (212.75, 97.80) → (212.75, 86.92) → (212.35, 86.52) → (210.53, 86.52) |
| TX_CLK | (202.62, 83.83) → (204.20, 83.83) → (205.40, 85.03) → (205.40, 91.30) → (205.20, 91.50) → (201.62, 91.50) → (201.42, 91.70) → (201.62, 91.95) → (204.80, 91.95) → (205.00, 92.17) → (204.80, 92.40) → (201.62, 92.40) → (201.42, 92.62) → (201.62, 92.85) → (205.20, 92.85) → (205.40, 93.05) → (205.40, 96.80) → (206.00, 97.40) → (206.00, 98.45) → (206.60, 99.05) → (206.60, 102.35) → (207.28, 103.03) → (209.26, 103.03) → (210.53, 104.30) |
| TX_CTRL, TD0, TD2, TD3 | straight east from the resistor pad to the via |
| TD1 | (202.62, 86.67) → (204.00, 86.67) → (204.30, 86.97) → (204.30, 89.20) → (204.05, 89.45) → (203.40, 89.45) |

B.Cu, shortest routes before meandering:

| Net | Points |
|---|---|
| TX_CTRL | (203.40, 84.78) → (203.40, 65.71) → (207.99, 61.12) |
| TD0 | (203.40, 85.72) → (204.00, 85.72) → (204.30, 85.42) → (204.30, 67.35) → (207.99, 63.66) |
| TD2 | (203.40, 87.62) → (202.70, 87.62) → (202.40, 87.33) → (202.40, 83.50) → (191.45, 72.55) → (183.86, 72.55) → (182.59, 71.28) |
| TD3 | (203.40, 88.58) → (202.40, 88.58) → (201.80, 87.98) → (201.80, 83.50) → (197.50, 79.20) → (189.91, 79.20) → (185.13, 83.98) |
| TD1 | (203.40, 89.45) → (203.40, 92.60) → (202.90, 93.10) → (193.60, 93.10) → (191.30, 90.80) → (187.00, 90.80) → (186.45, 91.35) → (186.45, 97.90) → (185.13, 99.22) |

The RX loop heights (61.79, 73.40, 73.70, 75.70, 76.71) are what makes the lengths equal; they are nested, so nothing
crosses. RX_CTRL can use a shorter loop plus an accordion in the free field x 197 to 205, y 62 to 73 instead.

## 6. Regulator and crystal

Pins 28 to 30 are at the north-west corner (x 195.56, 195.16, 194.76), next to RXC (195.96). RXC leaves straight north
and its resistor sits above it, so everything west of x 195.73 is free for the regulator. It fits:

| Part | Position | Note |
|---|---|---|
| REG_OUT copper | pin 30 leaves **west** at its outer end, pour x 192.90 to 194.66, y 83.97 to 84.87 | 0.9 mm wide, 1.8 mm long, no via |
| Lx 2.2 µH (2.5 x 2.0) | pads (192.50, 83.70) switch node, (190.80, 83.70) 1.0 V | 1.8 mm from pin 30 (limit 5 mm) |
| Cout1 4.7 µF 0603 | (189.60, 84.45) 1.0 V, (189.60, 82.90) GND; Cout2 beside it | within 1.5 mm of Lx; vias allowed only after Cout |
| Cin2 100 nF 0402 | (195.30, 83.45) 3.3 V over pins 28/29, (194.34, 83.45) GND | 0.4 mm from the pins |
| Cin1 4.7 µF 0603 | (195.25, 82.45) 3.3 V, (193.70, 82.45) GND | 1.5 mm from the pins (limit 5 mm) |
| 3.3 V feed | 1.0 mm wide, F.Cu only, no via: from J3.23 (185.13, 89.06) north on x about 187.6, east on y 79.6, down x 194.3 to 195.3 to Cin1 | DVDD_RG (pin 28) joins it for 3.3 V I/O |
| Crystal 3225 | centre about (191.0, 87.6), 1 mm west of pins 36/37 | 2.5 mm south of Lx; LED and INTB tracks pass between them |

Not met: the datasheet widths (40 mil on DVDD33, 60 mil on REG_OUT) in the last 2 mm, where the copper is 0.7 to
0.9 mm wide between neighbouring pins. The pins themselves are 0.2 mm wide, so this holds for any layout.

## 7. What was checked, and what was not

Checked by `plan_check.py` on the centre-lines above (result: all pass):

- no two lanes cross on a layer; smallest copper gap between lanes 0.150 mm (corridor, 0.3 mm pitch);
- smallest gap from a lane to a foreign pad or via 0.150 mm (PHY pads, all 12 resistors, header and jack pads, vias,
  regulator and crystal boxes, exposed-pad via field on B.Cu);
- 0.5 mm to the board edge; every lane stays 0.25 mm or more inside the In1/In2 ground outline of rev C and outside
  the jack body;
- lengths and matching;
- the checker itself: four deliberate faults (swapped gap lanes, RX_CLK without the resistor trick, a lane 0.2 mm
  nearer a pad, the accordion over the plane edge) are all reported.

Not checked, judgement only: MDI pairs (not drawn; expected as on rev C, pads 0.2 mm lower and 0.4 mm pitch),
decoupling of AVDD10 pins 3, 8, 38 and AVDD33 pin 40, strap resistors, LED and slow-signal routing, the B.Cu
meanders, the real RTL8211F footprint, KiCad DRC, and signal integrity by simulation.

## 8. Risks

1. **East edge strip.** RD1 to RD3 run 1.4 to 2.4 mm from the board edge for 4 to 11 mm. The rev C sleeve has a guide
   rib over the component side from x 211.5 outwards (`RIB_L`, 0.15 to 0.30 mm above the board), so these lanes lie
   under it. Narrow the rib for rev D, or accept plastic sliding over solder mask.
2. **Corridor.** Six RX lanes plus TX_CLK at 0.3 mm pitch for about 14 mm (rev C: five at 0.5 mm). North of y 93 it can
   be opened to 0.4 mm. TX_CLK runs beside RX_CLK there.
3. **Neck at J2.34.** TX_CLK is 0.25 mm inside the plane edge at (206.0 to 206.6, 98.5 to 99.1). Move the ground
   corner at (206.2, 98.9) west by 0.5 mm, or put TX_CLK on B.Cu with one via as on rev C.
4. **Header gaps.** Nine passes between header pads against seven on rev C. Each is about 2 mm over a 0.44 mm web of
   plane. Hand soldering of the headers happens 0.2 mm from these lanes, as on rev C.
5. **RX_CLK under five resistor bodies.** Estimated added coupling below 0.1 pF and below 15 mV; the plane is intact.
6. **Straps.** RXD0 to RXD3, RXCTL, RXC and LED0 to LED2 are strap pins. Up to nine 4.7 kΩ resistors are not placed
   here. Those on RX lanes can sit on either side of the 22 Ω, so anywhere along the loops. Internal defaults give
   PHY address 1, RX delay on, TX delay off, which is what the AM62x needs (`rgmii-rxid`).
7. **TD1 on B.Cu** shares the 4 mm strip between the PHY and the jack cut-out with the decoupling vias of pins 3, 8,
   11 and 40.
8. **Slow signals** (MDC, MDIO, PHYRSTB, INTB) need two vias in places.

## 9. Alternative kept in reserve

If the east edge strip is refused: cross J2 north of the RX pins instead (gaps at y 82.71, 80.17, 77.63) and run south
along the edge. That needs RX_CTRL to cross the data lanes as well, so the four RD resistors become 0603 (two lanes
between their pads), and it still uses the edge strip. It is not better. Without any far-side entry the four RD lanes
must be reversed near the chip, which costs six crossings; then RX needs vias.
