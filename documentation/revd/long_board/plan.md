# Rev D long board (jack past the PocketBeagle's edge): placement and lane plan

## 1. Verdict: GO

The board 17.5 mm longer, with normal headers, all parts on the component side (F.Cu) and the jack south of the PocketBeagle,
can be laid out with **no via on any of the 12 RGMII lanes** and no via on the cable pairs. The four user rules are met.
The complete geometry is in `inner_plan.json`; `inner_check.py` passes on it with 0 failures and catches 14 of 14 deliberate faults.
The outline given in the brief is used unchanged (x 178.9576..214.25, y 55.0..127.7725, radius 10.25); no extra length is needed.

RGMII vias per lane:

| lane | this plan | rev C | earlier study |
|---|---|---|---|
| RX_CLK | 0 | 0 | 0 |
| RX_CTRL | 0 | 0 | 0 |
| RD0 | 0 | 0 | 0 |
| RD1 | 0 | 0 | 0 |
| RD2 | 0 | 0 | 0 |
| RD3 | 0 | 0 | 0 |
| TX_CLK | 0 | 1 | 0 |
| TX_CTRL | 0 | 2 | 1 |
| TD0 | 0 | 1 | 1 |
| TD1 | 0 | 1 | 1 |
| TD2 | 0 | 1 | 1 |
| TD3 | 0 | 1 | 1 |
| **total** | **0** | **7** | **5** |

It is a GO with these compromises, none of which breaks a rule (details in section 9):

1. The PHY sits 0.40 mm east of the jack's centre line, to respect the crystal's 5 x 5 mm library courtyard.
2. TX_CLK and RX_CTRL reach their header pins from the board-edge side: TX_CLK runs 22.0 mm and RX_CTRL 11.8 mm on the west edge strip,
   and three lanes pass between header pads (TX_CLK and RX_CTRL through both J2 columns, TD2 through the inner J3 column).
3. All six RX straps move to the header side of the 22 ohm resistors (schematic change, section 4).
4. The 3.3 V pins J2.14 and J3.23 are not joined on the cape; each feeds its own part of the PHY.
5. The crystal's XI lane is 9.1 mm long; the LED and INT nets pass under the crystal on the back.
6. The switcher copper is narrower than the datasheet asks at the pins, and the 3.3 V feed passes two vias before the input capacitors.

## 2. PHY position

U2 is at (196.96, 105.00), rotation 90, pins 1-10 facing the jack. Its cable-pair pads are at y 107.45, 5.21 mm above the jack's first pin row
(y 112.66), which is as far south as it can go: the 100 nF capacitors of pins 3 and 8 and their vias need the 2.8 mm between the PHY's pads and the
jack courtyard (y 110.67). This position was chosen because every millimetre the PHY moves south removes about 10 mm of RX meander and adds only
about 4 mm of TX meander: RX_CLK has the longest module length and the southernmost header pin (J2.34), so with the PHY this far south the RX
group needs only 6 to 11 mm of extra copper per lane, drawn as small bumps. The cable pairs become 8.3 to 15.2 mm (rev C: 15.57 mm each).
TX_CLK's route round the header to J2.35 comes out equal to TX_CTRL's route to J2.2 without any meander, so only the four TX data lanes carry
accordions, and these sit 12 mm or more north of the jack. The nearest RGMII copper to the jack body is the TD3 pin escape, 5.8 mm away; the
PHY, crystal and switcher all remain under the PocketBeagle (its edge is at y 110.2, the PHY's south pad row ends at y 107.88).

## 3. Placement (every netlist part except U1, J1, J2, J3)

Rotation follows KiCad: for the 0402 parts rotation 0 puts pad 1 west, 90 pad 1 south, 180 pad 1 east, 270 pad 1 north.

| ref | value | x | y | rot | side | purpose |
|---|---|---|---|---|---|---|
| C2 | 100n | 195.300 | 101.100 | 180 | F | DVDD33/DVDD_RG pins 29, 28 (100n) |
| C3 | 100n | 195.800 | 109.080 | 270 | F | AVDD10 pin 3 |
| C4 | 100n | 190.950 | 110.030 | 0 | F | jack centre tap |
| C6 | 100n | 188.600 | 75.880 | 90 | F | 3.3 V at J2.14 (100n) |
| C7 | 100n | 198.140 | 109.080 | 270 | F | AVDD10 pin 8 |
| C9 | 100n | 201.210 | 107.450 | 0 | F | AVDD33 pin 11 |
| C10 | 100n | 193.280 | 106.610 | 270 | F | AVDD10 pin 38 |
| C12 | 1u | 187.600 | 76.840 | 270 | F | 3.3 V at J2.14 (1u) |
| C13 | 100n | 198.950 | 100.920 | 90 | F | DVDD10 pin 21 |
| C14 | 15p | 187.850 | 102.240 | 180 | F | XI load |
| C16 | 1u | 201.210 | 108.400 | 0 | F | 3.3 V bulk at pin 11 (1u) |
| C17 | 1u | 200.250 | 100.920 | 90 | F | 1.0 V bulk at pin 21 (1u) |
| C18 | 15p | 189.330 | 108.630 | 270 | F | XO load |
| C20 | 10u | 195.300 | 100.150 | 180 | F | switcher input (10u) |
| C21 | 10u | 191.260 | 98.950 | 0 | F | switcher output (10u) |
| C22 | 10u | 195.300 | 99.200 | 180 | F | switcher input (10u) |
| C23 | 10u | 191.260 | 98.000 | 0 | F | switcher output (10u) |
| C24 | 100n | 192.670 | 108.940 | 180 | F | AVDD33 pin 40 |
| C36 | 1n | 184.950 | 120.300 | 0 | F | chassis to ground |
| C37 | 1u | 201.210 | 109.350 | 0 | F | 3.3 V bulk at pin 11 (1u) |
| L1 | 2u2 | 191.850 | 100.800 | 180 | F | REG_OUT inductor, pad 1 east |
| R8 | 22R | 202.190 | 103.200 | 180 | F | TD0 22R |
| R9 | 22R | 202.650 | 104.150 | 180 | F | TD1 22R |
| R10 | 22R | 204.050 | 104.150 | 270 | F | TD2 22R |
| R11 | 22R | 205.000 | 104.150 | 270 | F | TD3 22R |
| R12 | 22R | 196.960 | 95.730 | 270 | F | RX_CTRL 22R |
| R13 | 22R | 202.700 | 102.250 | 180 | F | TX_CTRL 22R |
| R14 | 22R | 201.680 | 101.300 | 180 | F | TX_CLK 22R |
| R15 | 22R | 196.360 | 97.590 | 270 | F | RX_CLK 22R |
| R16 | 22R | 197.560 | 97.590 | 270 | F | RD0 22R |
| R17 | 22R | 198.160 | 95.730 | 270 | F | RD1 22R |
| R18 | 22R | 198.760 | 97.590 | 270 | F | RD2 22R |
| R19 | 22R | 199.360 | 95.730 | 270 | F | RD3 22R |
| R20 | 2K2 | 203.560 | 106.850 | 0 | F | MDC pull-up |
| R21 | 1K5 | 203.560 | 105.750 | 0 | F | MDIO pull-up |
| R22 | 1K5 | 192.870 | 108.000 | 180 | F | RSET, pin 39 |
| R23 | 470R | 185.900 | 109.920 | 180 | F | LED1 to jack LED |
| R24 | 2K2 | 187.900 | 66.200 | 180 | F | INT pull-up |
| R27 | 470R | 185.900 | 111.840 | 180 | F | LED2 to jack LED |
| R29 | 1M | 208.150 | 120.300 | 180 | F | chassis to ground |
| R31 | 4K7 | 185.900 | 108.000 | 0 | F | LED0 strap up |
| R32 | 4K7 | 188.300 | 84.740 | 270 | F | strap RD3 up, on the lane |
| R33 | 4K7 | 188.300 | 92.360 | 270 | F | strap RD0 up, on the lane |
| R34 | 4K7 | 187.900 | 68.740 | 180 | F | RESET pull-up |
| R35 | 4K7 | 185.900 | 108.960 | 180 | F | LED1 strap down |
| R36 | 4K7 | 185.900 | 110.880 | 180 | F | LED2 strap down |
| R37 | 4K7 | 188.210 | 98.200 | 0 | F | strap RX_CLK down, on the lane |
| R38 | 4K7 | 188.300 | 94.900 | 90 | F | strap RX_CTRL down, on the lane |
| R39 | 4K7 | 188.300 | 89.820 | 90 | F | strap RD1 down, on the lane |
| R40 | 4K7 | 188.300 | 87.280 | 90 | F | strap RD2 down, on the lane |
| R41 | 1K | 190.800 | 108.180 | 180 | F | RSET second half, to ground |
| TP1 | TestPoint_SMD | 195.550 | 88.000 | 0 | B | 3.3 V test point |
| TP5 | TestPoint_SMD | 192.200 | 99.600 | 0 | B | 1.0 V test point |
| U2 | RTL8211F-CG | 196.960 | 105.000 | 90 | F | PHY |
| X1 | 25M | 189.410 | 105.200 | 270 | F | crystal, pad 1 (XI) north-west, pad 3 (XO) south-east |

Decoupling, nearest capacitor pad to each supply pin (edge to edge, from the checker):

| pin | supply | capacitor | distance |
|---|---|---|---|
| 3 | AVDD10 | C3.1 (100n) | 0.44 mm |
| 8 | AVDD10 | C7.1 (100n) | 0.44 mm |
| 11 | AVDD33 | C9.1 (100n) | 0.66 mm |
| 21 | DVDD10 | C13.1 (100n) | 0.44 mm |
| 28 | DVDD_RG | C2.1 (100n) | 0.72 mm |
| 29 | DVDD33 | C2.1 (100n) | 0.72 mm |
| 38 | AVDD10 | C10.1 (100n) | 0.50 mm |
| 40 | AVDD33 | C24.1 (100n) | 1.85 mm |

Switcher (datasheet: each within 5 mm): L1 pad 1 to pin 30 1.53 mm; C20 to pin 29 1.66 mm; C22 to pin 29 2.61 mm;
C21 to L1 pad 2 0.44 mm; C23 to L1 pad 2 1.39 mm. L1, C2, C20, C22 are on the PHY's layer; REG_OUT has no via.
R22 (pad 1) joins pin 39 by a 2.7 mm lane; R41 follows in series and ends on a ground via.

## 4. Straps moved to the header side

All six RX straps move: **R32, R33, R37, R38, R39, R40**. Each has one pad on its lane between the 22 ohm resistor and the header pin, so no strap leaves a stub.
The schematic changes are:

| pad | from net | to net |
|---|---|---|
| R32.2 | /network/phy/RXD3_PHY | /RGMII_RD3_PHY_to_CPU |
| R33.2 | /network/phy/RXD0_PHY | /RGMII_RD0_PHY_to_CPU |
| R37.1 | /network/phy/RXC_PHY | /RGMII_RX_CLK_PHY_to_CPU |
| R38.1 | /network/phy/RXCTL_PHY | /RGMII_RX_CTRL_PHY_to_CPU |
| R39.1 | /network/phy/RXD1_PHY | /RGMII_RD1_PHY_to_CPU |
| R40.1 | /network/phy/RXD2_PHY | /RGMII_RD2_PHY_to_CPU |

The PHY then reads each strap through 22 ohm in series with 4.7 kohm, which does not change the strap level.
R31, R35 and R36 (LED straps) stay on the PHY side of their nets as in the schematic.

## 5. RGMII lanes

Width 0.15 mm, all on F.Cu over the In1 ground plane, no via. Total = cape copper pad centre to pad centre + 1.02 (resistor) + module length.

| lane | series R | header pin | cape copper | module | total |
|---|---|---|---|---|---|
| RX_CLK | R15 | J2.34 | 19.46 | 56.00 | 76.48 |
| RX_CTRL | R12 | J2.19 | 41.15 | 34.31 | 76.48 |
| RD0 | R16 | J2.27 | 29.52 | 45.94 | 76.48 |
| RD1 | R17 | J2.25 | 36.85 | 38.61 | 76.48 |
| RD2 | R18 | J2.23 | 37.07 | 38.39 | 76.48 |
| RD3 | R19 | J2.21 | 38.38 | 37.08 | 76.48 |
| TX_CLK | R14 | J2.35 | 65.72 | 62.03 | 128.77 |
| TX_CTRL | R13 | J2.2 | 53.43 | 74.32 | 128.77 |
| TD0 | R8 | J2.4 | 97.72 | 30.03 | 128.77 |
| TD1 | R9 | J3.31 | 77.16 | 50.59 | 128.77 |
| TD2 | R10 | J3.10 | 107.80 | 19.95 | 128.77 |
| TD3 | R11 | J3.19 | 119.40 | 8.35 | 128.77 |

RX group spread 0.000 mm, TX group spread 0.001 mm (limit 5 mm).

How the lanes run:

- **RX**: the six lanes leave pins 22-27 northwards into two staggered rows of series resistors (0.6 mm lane pitch, rows at y 97.59 and 95.73).
  North of the resistors each lane turns west on its own row between two header pin rows ("comb"): RD0 y 92.87, RD1 y 90.33, RD2 y 87.79, RD3 y 85.25,
  each ending with a 45 degree piece into its pin on the outer J2 column. RX_CTRL runs on y 95.41 through both J2 columns, north on the edge strip (x 181.00)
  and into J2.19 from the west. RX_CLK runs west on y 96.60, south on x 187.70 and at 45 degrees into J2.34. Length is made up by bumps 0.6 mm wide,
  1.2 to 1.5 mm deep, pointing north from each row (RX_CTRL 3, RD0 2, RD1 4, RD2 3, RD3 2); RX_CLK is the reference and has none.
- **TX**: the six series resistors sit east of pins 15-20. TD0 passes between the pads of R13, and TD1 between the pads of R10 and of R11
  (gap 0.48 mm, clearance 0.165 mm each side), which puts the lanes in the order their header pins need. Five lanes go north as a bundle at 0.45 mm pitch
  (x 200.60 TX_CLK, 201.05 TD0, 201.50 TX_CTRL, 201.95 TD2, 202.40 TD3).
  TX_CLK turns west on y 82.71 through both J2 columns, south on the edge strip (x 180.00) and into J2.35 from the west.
  TX_CTRL and TD0 run diagonally north-west to J2.2 and J2.4; TD0 has two fingers (y 81.50 and 80.60, reaching x 189.27).
  TD1, TD2 and TD3 each have an accordion (0.45 mm pitch, 0.30 mm gap) in the strip between the bundle and the J3 header and return south on x 206.85:
  TD1 16 legs y 91.55..98.30 into J3.31, TD3 21 legs y 75.00..84.00 into J3.19, TD2 15 legs y 65.80..72.10, then through the J3.9/J3.11 gap into J3.10.

Centre-lines (x, y in mm; first the piece from the PHY pin to pad 2 of the resistor, then from pad 1 of the resistor to the header pin):

**RX_CLK**, PHY side, net `/network/phy/RXC_PHY`, 4.450 mm:

```
    (196.360, 102.550) (196.360, 98.100)
```

**RX_CLK**, header side, net `/RGMII_RX_CLK_PHY_to_CPU`, 15.013 mm:

```
    (196.360, 97.080) (196.360, 96.900) (196.060, 96.600) (188.000, 96.600) (187.700, 96.900) (187.700, 99.190) (185.130, 101.760)
```

**RX_CTRL**, PHY side, net `/network/phy/RXCTL_PHY`, 6.393 mm:

```
    (196.760, 102.550) (196.760, 99.600) (196.960, 99.400) (196.960, 96.240)
```

**RX_CTRL**, header side, net `/RGMII_RX_CTRL_PHY_to_CPU`, 34.760 mm:

```
    (196.960, 95.220) (196.770, 95.410) (195.850, 95.410) (195.700, 95.260) (195.700, 94.347) (195.550, 94.197) (195.250, 94.197) (195.100, 94.347)
    (195.100, 95.260) (194.950, 95.410) (194.650, 95.410) (194.500, 95.260) (194.500, 94.347) (194.350, 94.197) (194.050, 94.197) (193.900, 94.347)
    (193.900, 95.260) (193.750, 95.410) (193.450, 95.410) (193.300, 95.260) (193.300, 94.347) (193.150, 94.197) (192.850, 94.197) (192.700, 94.347)
    (192.700, 95.260) (192.550, 95.410) (181.300, 95.410) (181.000, 95.110) (181.000, 84.570) (181.590, 83.980) (182.590, 83.980)
```

**RD0**, PHY side, net `/network/phy/RXD0_PHY`, 4.616 mm:

```
    (197.160, 102.550) (197.160, 99.700) (197.560, 99.300) (197.560, 98.100)
```

**RD0**, header side, net `/RGMII_RD0_PHY_to_CPU`, 24.907 mm:

```
    (197.560, 97.080) (197.560, 93.170) (197.260, 92.870) (195.850, 92.870) (195.700, 92.720) (195.700, 91.500) (195.550, 91.350) (195.250, 91.350)
    (195.100, 91.500) (195.100, 92.720) (194.950, 92.870) (194.650, 92.870) (194.500, 92.720) (194.500, 91.500) (194.350, 91.350) (194.050, 91.350)
    (193.900, 91.500) (193.900, 92.720) (193.750, 92.870) (183.860, 92.870) (182.590, 94.140)
```

**RD1**, PHY side, net `/network/phy/RXD1_PHY`, 6.559 mm:

```
    (197.560, 102.550) (197.560, 99.800) (198.160, 99.200) (198.160, 96.240)
```

**RD1**, header side, net `/RGMII_RD1_PHY_to_CPU`, 30.295 mm:

```
    (198.160, 95.220) (198.160, 90.630) (197.860, 90.330) (195.850, 90.330) (195.700, 90.180) (195.700, 89.119) (195.550, 88.969) (195.250, 88.969)
    (195.100, 89.119) (195.100, 90.180) (194.950, 90.330) (194.650, 90.330) (194.500, 90.180) (194.500, 89.119) (194.350, 88.969) (194.050, 88.969)
    (193.900, 89.119) (193.900, 90.180) (193.750, 90.330) (193.450, 90.330) (193.300, 90.180) (193.300, 89.119) (193.150, 88.969) (192.850, 88.969)
    (192.700, 89.119) (192.700, 90.180) (192.550, 90.330) (192.250, 90.330) (192.100, 90.180) (192.100, 89.119) (191.950, 88.969) (191.650, 88.969)
    (191.500, 89.119) (191.500, 90.180) (191.350, 90.330) (183.860, 90.330) (182.590, 91.600)
```

**RD2**, PHY side, net `/network/phy/RXD2_PHY`, 4.781 mm:

```
    (197.960, 102.550) (197.960, 99.900) (198.760, 99.100) (198.760, 98.100)
```

**RD2**, header side, net `/RGMII_RD2_PHY_to_CPU`, 32.292 mm:

```
    (198.760, 97.080) (198.760, 88.090) (198.460, 87.790) (195.850, 87.790) (195.700, 87.640) (195.700, 86.684) (195.550, 86.534) (195.250, 86.534)
    (195.100, 86.684) (195.100, 87.640) (194.950, 87.790) (194.650, 87.790) (194.500, 87.640) (194.500, 86.684) (194.350, 86.534) (194.050, 86.534)
    (193.900, 86.684) (193.900, 87.640) (193.750, 87.790) (193.450, 87.790) (193.300, 87.640) (193.300, 86.684) (193.150, 86.534) (192.850, 86.534)
    (192.700, 86.684) (192.700, 87.640) (192.550, 87.790) (183.860, 87.790) (182.590, 89.060)
```

**RD3**, PHY side, net `/network/phy/RXD3_PHY`, 6.724 mm:

```
    (198.360, 102.550) (198.360, 100.000) (199.360, 99.000) (199.360, 96.240)
```

**RD3**, header side, net `/RGMII_RD3_PHY_to_CPU`, 31.659 mm:

```
    (199.360, 95.220) (199.360, 85.550) (199.060, 85.250) (195.850, 85.250) (195.700, 85.100) (195.700, 84.082) (195.550, 83.932) (195.250, 83.932)
    (195.100, 84.082) (195.100, 85.100) (194.950, 85.250) (194.650, 85.250) (194.500, 85.100) (194.500, 84.082) (194.350, 83.932) (194.050, 83.932)
    (193.900, 84.082) (193.900, 85.100) (193.750, 85.250) (183.860, 85.250) (182.590, 86.520)
```

**TX_CLK**, PHY side, net `Net-(U2-TXC)`, 2.975 mm:

```
    (199.410, 103.200) (200.000, 103.200) (201.170, 102.030) (201.170, 101.300)
```

**TX_CLK**, header side, net `/RGMII_TX_CLK_CPU_to_PHY`, 62.746 mm:

```
    (202.190, 101.300) (202.190, 100.600) (200.600, 99.010) (200.600, 84.010) (199.300, 82.710) (180.300, 82.710) (180.000, 83.010) (180.000, 103.710)
    (180.590, 104.300) (182.590, 104.300)
```

**TX_CTRL**, PHY side, net `Net-(U2-TXCTL)`, 3.339 mm:

```
    (199.410, 103.600) (200.100, 103.600) (201.450, 102.250) (202.190, 102.250)
```

**TX_CTRL**, header side, net `/RGMII_TX_CTRL_CPU_to_PHY`, 50.091 mm:

```
    (203.210, 102.250) (203.210, 100.600) (201.500, 98.890) (201.500, 74.977) (187.643, 61.120) (185.130, 61.120)
```

**TD0**, PHY side, net `Net-(U2-TXD0)`, 2.601 mm:

```
    (199.410, 104.000) (200.200, 104.000) (201.000, 103.200) (201.680, 103.200)
```

**TD0**, header side, net `/RGMII_TD0_CPU_to_PHY`, 95.119 mm:

```
    (202.700, 103.200) (202.700, 100.600) (201.050, 98.950) (201.050, 81.650) (200.900, 81.500) (189.418, 81.500) (189.268, 81.350) (189.268, 81.200)
    (189.418, 81.050) (200.900, 81.050) (201.050, 80.900) (201.050, 80.750) (200.900, 80.600) (189.418, 80.600) (189.268, 80.450) (189.268, 80.300)
    (189.418, 80.150) (200.900, 80.150) (201.050, 80.000) (201.050, 76.377) (188.333, 63.660) (185.130, 63.660)
```

**TD1**, PHY side, net `Net-(U2-TXD1)`, 2.834 mm:

```
    (199.410, 104.400) (200.300, 104.400) (200.550, 104.150) (202.140, 104.150)
```

**TD1**, header side, net `/RGMII_TD1_CPU_to_PHY`, 74.326 mm:

```
    (203.160, 104.150) (205.600, 104.150) (205.850, 103.900) (205.850, 98.600) (205.550, 98.300) (203.173, 98.300) (203.023, 98.150) (203.023, 98.000)
    (203.173, 97.850) (206.250, 97.850) (206.400, 97.700) (206.400, 97.550) (206.250, 97.400) (203.173, 97.400) (203.023, 97.250) (203.023, 97.100)
    (203.173, 96.950) (206.250, 96.950) (206.400, 96.800) (206.400, 96.650) (206.250, 96.500) (203.173, 96.500) (203.023, 96.350) (203.023, 96.200)
    (203.173, 96.050) (206.250, 96.050) (206.400, 95.900) (206.400, 95.750) (206.250, 95.600) (203.173, 95.600) (203.023, 95.450) (203.023, 95.300)
    (203.173, 95.150) (206.250, 95.150) (206.400, 95.000) (206.400, 94.850) (206.250, 94.700) (203.173, 94.700) (203.023, 94.550) (203.023, 94.400)
    (203.173, 94.250) (206.250, 94.250) (206.400, 94.100) (206.400, 93.950) (206.250, 93.800) (203.173, 93.800) (203.023, 93.650) (203.023, 93.500)
    (203.173, 93.350) (206.250, 93.350) (206.400, 93.200) (206.400, 93.050) (206.250, 92.900) (203.173, 92.900) (203.023, 92.750) (203.023, 92.600)
    (203.173, 92.450) (206.250, 92.450) (206.400, 92.300) (206.400, 92.150) (206.250, 92.000) (203.173, 92.000) (203.023, 91.850) (203.023, 91.700)
    (203.173, 91.550) (206.700, 91.550) (206.850, 91.700) (206.850, 98.080) (207.990, 99.220)
```

**TD2**, PHY side, net `Net-(U2-TXD2)`, 4.698 mm:

```
    (199.410, 104.800) (203.910, 104.800) (204.050, 104.660)
```

**TD2**, header side, net `/RGMII_TD2_CPU_to_PHY`, 103.102 mm:

```
    (204.050, 103.640) (204.050, 100.600) (201.950, 98.500) (201.950, 72.400) (202.250, 72.100) (206.250, 72.100) (206.400, 71.950) (206.400, 71.800)
    (206.250, 71.650) (202.876, 71.650) (202.726, 71.500) (202.726, 71.350) (202.876, 71.200) (206.250, 71.200) (206.400, 71.050) (206.400, 70.900)
    (206.250, 70.750) (202.876, 70.750) (202.726, 70.600) (202.726, 70.450) (202.876, 70.300) (206.250, 70.300) (206.400, 70.150) (206.400, 70.000)
    (206.250, 69.850) (202.876, 69.850) (202.726, 69.700) (202.726, 69.550) (202.876, 69.400) (206.250, 69.400) (206.400, 69.250) (206.400, 69.100)
    (206.250, 68.950) (202.876, 68.950) (202.726, 68.800) (202.726, 68.650) (202.876, 68.500) (206.250, 68.500) (206.400, 68.350) (206.400, 68.200)
    (206.250, 68.050) (202.876, 68.050) (202.726, 67.900) (202.726, 67.750) (202.876, 67.600) (206.250, 67.600) (206.400, 67.450) (206.400, 67.300)
    (206.250, 67.150) (202.876, 67.150) (202.726, 67.000) (202.726, 66.850) (202.876, 66.700) (206.250, 66.700) (206.400, 66.550) (206.400, 66.400)
    (206.250, 66.250) (202.876, 66.250) (202.726, 66.100) (202.726, 65.950) (202.876, 65.800) (206.700, 65.800) (206.850, 65.950) (206.850, 72.250)
    (207.150, 72.550) (209.260, 72.550) (210.530, 71.280)
```

**TD3**, PHY side, net `Net-(U2-TXD3)`, 6.130 mm:

```
    (199.410, 105.200) (205.000, 105.200) (205.000, 104.660)
```

**TD3**, header side, net `/RGMII_TD3_CPU_to_PHY`, 113.271 mm:

```
    (205.000, 103.640) (205.000, 100.910) (202.400, 98.310) (202.400, 84.300) (202.700, 84.000) (206.250, 84.000) (206.400, 83.850) (206.400, 83.700)
    (206.250, 83.550) (202.879, 83.550) (202.728, 83.400) (202.728, 83.250) (202.879, 83.100) (206.250, 83.100) (206.400, 82.950) (206.400, 82.800)
    (206.250, 82.650) (202.879, 82.650) (202.728, 82.500) (202.728, 82.350) (202.879, 82.200) (206.250, 82.200) (206.400, 82.050) (206.400, 81.900)
    (206.250, 81.750) (202.879, 81.750) (202.728, 81.600) (202.728, 81.450) (202.879, 81.300) (206.250, 81.300) (206.400, 81.150) (206.400, 81.000)
    (206.250, 80.850) (202.879, 80.850) (202.728, 80.700) (202.728, 80.550) (202.879, 80.400) (206.250, 80.400) (206.400, 80.250) (206.400, 80.100)
    (206.250, 79.950) (202.879, 79.950) (202.728, 79.800) (202.728, 79.650) (202.879, 79.500) (206.250, 79.500) (206.400, 79.350) (206.400, 79.200)
    (206.250, 79.050) (202.879, 79.050) (202.728, 78.900) (202.728, 78.750) (202.879, 78.600) (206.250, 78.600) (206.400, 78.450) (206.400, 78.300)
    (206.250, 78.150) (202.879, 78.150) (202.728, 78.000) (202.728, 77.850) (202.879, 77.700) (206.250, 77.700) (206.400, 77.550) (206.400, 77.400)
    (206.250, 77.250) (202.879, 77.250) (202.728, 77.100) (202.728, 76.950) (202.879, 76.800) (206.250, 76.800) (206.400, 76.650) (206.400, 76.500)
    (206.250, 76.350) (202.879, 76.350) (202.728, 76.200) (202.728, 76.050) (202.879, 75.900) (206.250, 75.900) (206.400, 75.750) (206.400, 75.600)
    (206.250, 75.450) (202.879, 75.450) (202.728, 75.300) (202.728, 75.150) (202.879, 75.000) (206.700, 75.000) (206.850, 75.150) (206.850, 82.840)
    (207.990, 83.980)
```

## 6. Cable pairs

Width 0.13 mm, 0.33 mm centre spacing (0.20 mm gap), F.Cu, one piece from PHY pad centre to jack pad centre, no via.
The jack ends are the rev C shapes moved 17.5 mm south, including the loop that equalises pair 1.

| pair | PHY pins | jack pins | P | N | skew | over the plane void (P / N) |
|---|---|---|---|---|---|---|
| 0 | 1, 2 | J1.2, J1.3 | 9.010 | 9.039 | -0.028 | 4.06 / 4.06 mm |
| 1 | 4, 5 | J1.4, J1.7 | 15.220 | 15.249 | -0.029 | 11.03 / 11.08 mm |
| 2 | 6, 7 | J1.5, J1.6 | 8.726 | 8.755 | -0.029 | 4.91 / 4.91 mm |
| 3 | 9, 10 | J1.8, J1.9 | 8.320 | 8.290 | +0.030 | 4.06 / 4.06 mm |

`/network/phy/MDI0_PHY_RJ45_P`, 9.010 mm:

```
    (195.160, 107.450) (195.160, 107.833) (192.117, 110.876) (192.117, 115.200)
```

`/network/phy/MDI0_PHY_RJ45_N`, 9.039 mm:

```
    (195.560, 107.450) (195.560, 107.900) (192.447, 111.013) (192.447, 113.356) (192.697, 113.606) (193.137, 113.606) (193.387, 113.356) (193.387, 112.660)
```

`/network/phy/MDI1_PHY_RJ45_P`, 15.220 mm:

```
    (196.360, 107.450) (196.360, 109.920) (194.492, 111.788) (194.492, 113.460) (193.200, 114.752) (193.200, 116.470) (193.350, 116.620) (195.615, 116.620)
    (195.765, 116.470) (195.765, 116.370) (195.615, 116.220) (194.807, 116.220) (194.657, 116.070) (194.657, 115.200)
```

`/network/phy/MDI1_PHY_RJ45_N`, 15.249 mm:

```
    (196.760, 107.450) (196.760, 109.987) (194.822, 111.925) (194.822, 113.460) (196.132, 114.770) (196.132, 115.641) (196.756, 116.265) (197.638, 116.265)
    (198.467, 115.436) (198.467, 112.660)
```

`/network/phy/MDI2_PHY_RJ45_P`, 8.726 mm:

```
    (197.160, 107.450) (197.160, 110.200) (196.867, 110.493) (196.867, 113.801) (196.617, 114.051) (196.235, 114.051) (195.927, 113.743) (195.927, 112.660)
```

`/network/phy/MDI2_PHY_RJ45_N`, 8.755 mm:

```
    (197.560, 107.450) (197.560, 110.267) (197.197, 110.630) (197.197, 113.650) (197.297, 113.750) (197.784, 113.750) (197.884, 113.850) (197.884, 114.513)
    (197.197, 115.200)
```

`/network/phy/MDI3_PHY_RJ45_P`, 8.320 mm:

```
    (198.360, 107.450) (198.360, 107.900) (199.737, 109.277) (199.737, 115.200)
```

`/network/phy/MDI3_PHY_RJ45_N`, 8.290 mm:

```
    (198.760, 107.450) (198.760, 107.833) (200.067, 109.140) (200.067, 113.356) (200.317, 113.606) (200.757, 113.606) (201.007, 113.356) (201.007, 112.660)
```

## 7. Ground, chassis island, 3.3 V and 1.0 V copper

Zone outlines (the ground zones are drawn to past the board edge and clipped by the outline):

| zone | net | layer | outline |
|---|---|---|---|
| REG_OUT_F | Net-(U2-REG_OUT) | F.Cu | (192.9, 100.2) (194.3, 100.2) (194.3, 101.62) (195.26, 101.62) (195.26, 102.5) (195.06, 102.5) (195.06, 102.05) (192.9, 102.05) |
| V33_CIN_F | VDD_3V3 | F.Cu | (195.46, 98.85) (195.3, 98.85) (195.3, 97.5) (195.85, 97.5) (195.85, 98.85) (196.06, 98.85) (196.06, 102.6) (195.46, 102.6) |
| V10_COUT_F | VDD_1V0 | F.Cu | (189.6, 97.69) (191.06, 97.69) (191.06, 100.2) (189.6, 100.2) |
| GND_F | GND | F.Cu | (178.5, 54.5) (214.7, 54.5) (214.7, 128.3) (207.9, 128.3) (207.9, 116.4) (203.9, 116.4) (203.9, 111.14) (189.3, 111.14) (189.3, 116.4) (185.2, 116.4) (185.2, 128.3) (178.5, 128.3) |
| GND_F_south | GND | F.Cu | (185, 124.4) (208.1, 124.4) (208.1, 128.3) (185, 128.3) |
| CHASSIS_F | CHASSIS | F.Cu | (187.5, 117.2) (201.5, 117.2) (201.5, 114.4) (203.05, 114.4) (203.05, 117.2) (205.7, 117.2) (205.7, 119.3) (207.35, 119.3) (207.35, 121.3) (205.7, 121.3) (205.7, 123.4) (187.5, 123.4) (187.5, 121.3) (185.75, 121.3) (185.75, 119.3) (187.5, 119.3) |
| GND_In1 | GND | In1.Cu | (178.5, 54.5) (214.7, 54.5) (214.7, 128.3) (206.2, 128.3) (206.2, 116.4) (203.9, 116.4) (203.9, 111.14) (189.3, 111.14) (189.3, 116.4) (186.95, 116.4) (186.95, 128.3) (178.5, 128.3) |
| GND_In1_south | GND | In1.Cu | (186.75, 124.4) (206.4, 124.4) (206.4, 128.3) (186.75, 128.3) |
| CHASSIS_In1 | CHASSIS | In1.Cu | (187.5, 117.2) (201.5, 117.2) (201.5, 114.4) (203.05, 114.4) (203.05, 117.2) (205.7, 117.2) (205.7, 123.4) (187.5, 123.4) |
| GND_In2 | GND | In2.Cu | (178.5, 54.5) (214.7, 54.5) (214.7, 128.3) (206.2, 128.3) (206.2, 116.4) (203.9, 116.4) (203.9, 111.14) (189.3, 111.14) (189.3, 116.4) (186.95, 116.4) (186.95, 128.3) (178.5, 128.3) |
| GND_In2_south | GND | In2.Cu | (186.75, 124.4) (206.4, 124.4) (206.4, 128.3) (186.75, 128.3) |
| CHASSIS_In2 | CHASSIS | In2.Cu | (187.5, 117.2) (201.5, 117.2) (201.5, 114.4) (203.05, 114.4) (203.05, 117.2) (205.7, 117.2) (205.7, 123.4) (187.5, 123.4) |
| GND_B | GND | B.Cu | (178.5, 54.5) (214.7, 54.5) (214.7, 128.3) (206.2, 128.3) (206.2, 116.4) (203.9, 116.4) (203.9, 111.14) (189.3, 111.14) (189.3, 116.4) (186.95, 116.4) (186.95, 128.3) (178.5, 128.3) |
| GND_B_south | GND | B.Cu | (186.75, 124.4) (206.4, 124.4) (206.4, 128.3) (186.75, 128.3) |
| CHASSIS_B | CHASSIS | B.Cu | (187.5, 117.2) (201.5, 117.2) (201.5, 114.4) (203.05, 114.4) (203.05, 117.2) (205.7, 117.2) (205.7, 123.4) (187.5, 123.4) |

- **Ground**: solid on In1 and In2, poured on F.Cu and B.Cu. It ends at y 111.14 between x 189.30 and 203.90, so there is no plane on any layer under
  jack pins 1-9 (nearest ground edge to a signal pin: 0.77 mm, to the centre-tap pad J1.1 0.77 mm). The brief gave the west limit as x 190.76; that line would
  pass under the centre-tap pad, so the opening is drawn 1.46 mm wider. The opening widens at y 116.40 to x 186.95..206.20 (F.Cu: 185.20..207.90, for the
  tabs to C36 and R29) round the chassis island and closes again at y 124.40, so jack pins 12 and 13 and the LED pins stand on ground.
  The rev C shapes were redrawn for the new position, not mirrored.
- **Chassis island** on all four layers: x 187.50..205.70, y 117.20..123.40, with a lobe x 201.50..203.05 up to y 114.40 for J1.10. It holds the two shield
  pins. On F.Cu two tabs reach C36 (west) and R29 (east), which bridge to ground. Ground stays 0.50 mm or more away from it (0.50 mm at the east side, as in rev C).
- **3.3 V**: (a) from J2.14 east on F.Cu (0.8 mm wide, y 76.36) past C12 and C6 to two vias at (195.55, 76.36) and (194.85, 76.36), then south on B.Cu
  (0.8 mm, x 195.55, TP1 at y 88.00) to two vias at (195.55, 97.75) and (195.55, 98.35) at the top of the strip `V33_CIN_F`, which carries C22, C20, C2 and
  ends on pins 29 and 28. (b) from the J2.14 pin on B.Cu (0.5 mm) south on x 186.60: vias to R32 and R33, a branch to R31, then east on y 110.75 to a via
  at (192.40, 109.85) for C24 and pin 40. (c) from J3.23 on B.Cu (0.5 mm) south on x 206.60 to a via at (205.00, 106.30) for R20/R21 and on to a via at
  (199.80, 108.10) for C9, C16, C37 and pin 11. A short F.Cu track from the trunk feeds R24 and R34.
- **1.0 V**: REG_OUT copper `REG_OUT_F` from pin 30 into L1 pad 1; `V10_COUT_F` joins L1 pad 2, C21 and C23 and two vias. From there one B.Cu track
  (0.5 mm, y 99.60, TP5 at x 192.20) runs east to a via at (199.60, 101.40) between C13 and C17 (pin 21), continues (0.4 mm) south on x 199.00 under the
  PHY's east pad row to a via at (199.00, 109.20) for C7 (pin 8), west on y 109.40 to a via at (195.00, 109.40) for C3 (pin 3), and north-west to a via at
  (192.45, 106.20) for C10 (pin 38).

Supply and ground tracks and vias as drawn (net, layer, width, points):

```
GND F.Cu w0.5: (194.82, 101.1) (194.82, 98)
GND F.Cu w0.3: (194.82, 98.35) (194.15, 98.35)
GND F.Cu w0.3: (191.74, 98.95) (192.22, 98.47) (192.55, 98.47)
GND F.Cu w0.3: (191.74, 98) (192.21, 98.47) (192.55, 98.47)
VDD_3V3 F.Cu w0.8: (185.13, 76.36) (195.55, 76.36)
VDD_3V3 B.Cu w0.8: (195.55, 76.36) (195.55, 98.35)
VDD_3V3 F.Cu w0.25: (188.41, 66.2) (188.41, 68.74) (188.41, 69.2) (189.4, 70.19) (189.4, 76.36)
VDD_3V3 B.Cu w0.5: (185.13, 76.36) (186.36, 76.36) (186.6, 76.6) (186.6, 110.3) (187.05, 110.75) (191.5, 110.75) (192.4, 109.85)
VDD_3V3 F.Cu w0.25: (188.3, 84.23) (186.6, 84.23)
VDD_3V3 F.Cu w0.25: (188.3, 91.85) (186.6, 91.85)
VDD_3V3 F.Cu w0.25: (193.15, 108.94) (193.15, 109.15) (193, 109.3) (192.95, 109.3) (192.4, 109.85)
VDD_3V3 F.Cu w0.2: (194.51, 106.8) (194.25, 106.8) (194.25, 108.15) (193.46, 108.94) (193.15, 108.94)
VDD_3V3 F.Cu w0.25: (185.39, 108) (184.6, 108)
VDD_3V3 B.Cu w0.3: (186.6, 106.9) (185.7, 106.9) (184.6, 108)
VDD_3V3 B.Cu w0.5: (207.99, 89.06) (206.9, 89.06) (206.6, 89.36) (206.6, 104.7) (205, 106.3) (205, 109.6) (204.5, 110.1) (200.3, 110.1) (199.8, 109.6) (199.8, 108.1)
VDD_3V3 F.Cu w0.25: (204.07, 105.75) (204.07, 106.3) (204.07, 106.85)
VDD_3V3 F.Cu w0.25: (204.07, 106.3) (205, 106.3)
VDD_3V3 F.Cu w0.2: (199.41, 106.8) (199.75, 106.8) (200.4, 107.45) (200.73, 107.45)
VDD_3V3 F.Cu w0.3: (200.73, 107.45) (200.73, 108.4) (200.73, 109.35)
VDD_3V3 F.Cu w0.25: (199.8, 108.1) (200.1, 108.4) (200.73, 108.4)
VDD_1V0 B.Cu w0.5: (189.95, 98) (189.95, 98.9) (190.65, 99.6) (198.7, 99.6) (199.6, 100.5) (199.6, 101.4)
VDD_1V0 F.Cu w0.3: (198.95, 101.4) (200.25, 101.4)
GND F.Cu w0.3: (198.95, 100.44) (200.25, 100.44)
GND F.Cu w0.25: (199.6, 100.44) (199.6, 99.6)
VDD_1V0 F.Cu w0.2: (198.76, 102.55) (198.76, 101.4)
VDD_1V0 B.Cu w0.4: (199.6, 101.4) (199, 102) (199, 109.2) (198.8, 109.4) (194, 109.4) (192.45, 107.85) (192.45, 106.2)
VDD_1V0 F.Cu w0.2: (195.96, 107.45) (195.96, 108.44) (195.8, 108.6)
VDD_1V0 F.Cu w0.2: (197.96, 107.45) (197.96, 108.42) (198.14, 108.6)
VDD_1V0 F.Cu w0.25: (195.8, 108.6) (195.49, 108.6) (195, 109.09) (195, 109.4)
VDD_1V0 F.Cu w0.25: (198.14, 108.6) (198.4, 108.6) (199, 109.2)
VDD_1V0 F.Cu w0.2: (194.51, 106) (193.28, 106)
VDD_1V0 F.Cu w0.25: (193.28, 106.13) (192.45, 106.13)
GND F.Cu w0.25: (195.8, 109.56) (195.79, 109.56) (195.2, 110.15)
GND F.Cu w0.25: (198.14, 109.56) (198.14, 109.89) (198.6, 110.35)
Net-(U2-RSET) F.Cu w0.15: (194.51, 106.4) (193.85, 106.4) (193.85, 108) (193.38, 108)
Net-(R22-~-Pad2) F.Cu w0.2: (192.36, 108) (191.49, 108) (191.31, 108.18)
GND F.Cu w0.3: (190.36, 104.05) (190.36, 102.85)
GND F.Cu w0.3: (188.46, 106.35) (189.41, 106.35)
GND F.Cu w0.25: (188.3, 94.39) (188.3, 93.6)
GND F.Cu w0.25: (188.3, 89.31) (188.3, 88.6)
GND F.Cu w0.25: (188.3, 86.77) (188.3, 86.05)
GND F.Cu w0.25: (188.72, 98.2) (188.72, 97.4)
GND F.Cu w0.25: (185.39, 108.96) (184.55, 108.96)
GND F.Cu w0.25: (185.39, 110.88) (184.55, 110.88)
GND F.Cu w0.25: (190.47, 110.03) (189.62, 110.03)
GND F.Cu w0.25: (187.37, 102.24) (187.37, 101.45)
Net-(J1-CT) F.Cu w0.2: (191.43, 110.03) (191.43, 111) (190.847, 111.583) (190.847, 112.66)
GND F.Cu w0.25: (193.28, 107.09) (191.68, 107.09)
GND F.Cu w0.25: (192.19, 108.94) (190.79, 108.94)
GND F.Cu w0.25: (201.69, 109.35) (202.39, 109.35)
GND F.Cu w0.25: (201.69, 107.45) (202.39, 107.45)
GND F.Cu w0.25: (201.69, 108.4) (202.39, 108.4)
GND F.Cu w0.25: (187.6, 77.32) (188.3, 77.32)
GND F.Cu w0.25: (188.6, 75.4) (187.9, 75.4)
GND F.Cu w0.25: (189.33, 109.11) (190.03, 109.11)
GND F.Cu w0.25: (190.29, 108.18) (190.29, 107.48)
GND F.Cu w0.25: (183.475, 120.3) (184.475, 120.3)
GND F.Cu w0.25: (209.613, 120.3) (210.613, 120.3)
vias VDD_3V3: (195.55, 97.75) (195.55, 98.35) (195.55, 76.36) (194.85, 76.36) (186.6, 84.23) (186.6, 91.85) (192.4, 109.85) (184.6, 108) (205, 106.3) (199.8, 108.1)
vias VDD_1V0: (189.95, 98) (189.95, 98.9) (199.6, 101.4) (199, 109.2) (195, 109.4) (192.45, 106.2)
vias GND: (194.7, 98) (194.15, 98.35) (192.55, 98.47) (199.6, 99.6) (195.2, 110.15) (198.6, 110.35) (190.36, 102.85) (189.41, 106.35) (188.3, 93.6) (188.3, 88.6) (188.3, 86.05) (188.72, 97.4) (184.55, 108.96) (184.55, 110.88) (189.62, 110.03) (187.37, 101.45) (191.68, 107.09) (190.79, 108.94) (202.39, 109.35) (202.39, 107.45) (202.39, 108.4) (188.3, 77.32) (187.9, 75.4) (190.03, 109.11) (190.29, 107.48) (184.475, 120.3) (210.613, 120.3)
```

Every ground pad of an SMD part has its own via or a track to one, so nothing depends on the F.Cu pour reaching it. The PHY's exposed pad uses the nine
vias of its footprint.

## 8. Crystal and slow nets

All of these are drawn and checked like the lanes (0.15 mm wide). They can be re-routed freely; the paths below show that a free path exists.

- **XI** 9.06 mm: pin 36 west on y 105.20 between the crystal's pads into X1 pad 1, then north to C14. **XO** 4.61 mm: pin 37 west on y 105.60 into X1 pad 3,
  plus 2.23 mm on to C18. Both crystal ground pads have a via.
- **MDIO, MDC**: pins 14, 13 east to a via each with the pull-up R21, R20 right behind it; B.Cu north on x 202.20 and 201.55 to J3.3 and J3.1.
- **RESET**: pin 12 to a via at (200.75, 106.65); B.Cu north on x 200.75, west on y 67.47 to J2.8. R34 at the pin.
- **INT**: pin 31 to a via at (193.40, 102.55); B.Cu west and north on x 189.30, west on y 70.01 between the J2 pin rows, north between the two J2 columns
  and into J2.6. R24 at the pin.
- **LED0, LED1, LED2**: pins 32-34 to a via each in the pocket west of the PHY; B.Cu west under the crystal and south; a second via each at
  (187.45, 108.00 / 108.70 / 109.40); F.Cu to R31, R35+R23, R36+R27. From R23 and R27 two F.Cu tracks run round the west and south of the jack to J1.11 and J1.14.
- **Centre tap**: C4 pad 2 to J1.1 by 2.9 mm of F.Cu.

```
XI_PHY_XTAL F.Cu: (194.51, 105.2) (188.46, 105.2) (188.46, 104.05) (188.46, 102.37) (188.33, 102.24)
XO_PHY_XTAL F.Cu: (194.51, 105.6) (191.45, 105.6) (190.95, 106.1) (190.36, 106.1) (190.36, 106.35)
XO_PHY_XTAL F.Cu: (190.36, 106.35) (190.36, 106.52) (189.33, 107.55) (189.33, 108.15)
INT_PWDN_N_CPU_PHY F.Cu: (185.13, 66.2) (187.39, 66.2)
RESET_N_CPU_to_PHY F.Cu: (185.13, 68.74) (187.39, 68.74)
INT_PWDN_N_CPU_PHY F.Cu: (194.51, 103.2) (193.95, 103.2) (193.4, 102.65) (193.4, 102.55)
INT_PWDN_N_CPU_PHY B.Cu: (193.4, 102.55) (192.45, 101.6) (189.6, 101.6) (189.3, 101.3) (189.3, 70.31) (189, 70.01) (184.16, 70.01) (183.86, 69.71) (183.86, 67.47) (185.13, 66.2)
RESET_N_CPU_to_PHY F.Cu: (199.41, 106.4) (200.5, 106.4) (200.75, 106.65)
RESET_N_CPU_to_PHY B.Cu: (200.75, 106.65) (200.75, 67.77) (200.45, 67.47) (186.4, 67.47) (185.13, 68.74)
MDIO_DIO_CPU_PHY F.Cu: (199.41, 105.6) (202.1, 105.6) (202.2, 105.7)
MDIO_DIO_CPU_PHY F.Cu: (202.2, 105.7) (203, 105.7) (203.05, 105.75)
MDIO_MDC_CPU_PHY F.Cu: (199.41, 106) (201.2, 106) (201.55, 106.35)
MDIO_MDC_CPU_PHY F.Cu: (201.55, 106.35) (202.55, 106.35) (203.05, 106.85)
MDIO_DIO_CPU_PHY B.Cu: (202.2, 105.7) (202.2, 63.96) (202.5, 63.66) (207.99, 63.66)
MDIO_MDC_CPU_PHY B.Cu: (201.55, 106.35) (201.55, 61.42) (201.85, 61.12) (207.99, 61.12)
LED0_PHY F.Cu: (194.51, 103.6) (193.05, 103.6) (192.9, 103.45)
LED1_PHY F.Cu: (194.51, 104) (192.8, 104) (192.55, 104.25)
LED2_PHY F.Cu: (194.51, 104.4) (193.5, 104.4) (193.35, 104.55)
LED0_PHY B.Cu: (192.9, 103.45) (187.75, 103.45) (187.45, 103.75) (187.45, 108)
LED1_PHY B.Cu: (192.55, 104.25) (188.4, 104.25) (188.1, 104.55) (188.1, 108.4) (187.8, 108.7) (187.45, 108.7)
LED2_PHY B.Cu: (193.35, 104.55) (192.9, 105) (189.05, 105) (188.75, 105.3) (188.75, 109.1) (188.45, 109.4) (187.45, 109.4)
LED0_PHY F.Cu: (187.45, 108) (186.41, 108)
LED1_PHY F.Cu: (187.45, 108.7) (186.67, 108.7) (186.41, 108.96) (186.41, 109.92)
LED2_PHY F.Cu: (187.45, 109.4) (187.45, 110.33) (186.9, 110.88) (186.41, 110.88) (186.41, 111.84)
LED_LINK_PHY_to_RJ45 F.Cu: (185.39, 109.92) (182.5, 109.92) (182.1, 110.32) (182.1, 121.45) (185.95, 125.3) (188.787, 125.3) (189.937, 126.45)
LED_ACT_PHY_to_RJ45 F.Cu: (185.39, 111.84) (182.85, 111.84) (182.45, 112.24) (182.45, 121.3) (186, 124.85) (201.587, 124.85) (203.187, 126.45)
vias: INT_PWDN_N_CPU_PHY (193.4, 102.55) RESET_N_CPU_to_PHY (200.75, 106.65) MDIO_DIO_CPU_PHY (202.2, 105.7) MDIO_MDC_CPU_PHY (201.55, 106.35) LED0_PHY (192.9, 103.45) LED1_PHY (192.55, 104.25) LED2_PHY (193.35, 104.55) LED0_PHY (187.45, 108) LED1_PHY (187.45, 108.7) LED2_PHY (187.45, 109.4)
```

## 9. EMI judgement

### Checked (numbers from the geometry)

- No RGMII lane has a via or changes layer; every lane centre-line is at least 0.25 mm inside the In1 ground plane; none passes under the jack.
- Nearest RGMII copper to a jack signal pin: 6.63 mm. To the jack body: 5.77 mm. To a cable pair: 2.20 mm (TD3 leaving pin 15, pair 3 leaving pin 10;
  the package sets this, pins 11-14 lie between them). All RGMII copper is north of y 105.2.
- South of the PocketBeagle's edge (y 110.2) there is: the jack, the cable pairs, C4 and the centre-tap track, C36 and R29, the LED resistors R23, R36, R27
  and the two jack-LED tracks (behind 470 ohm), 6 mm of the 3.3 V branch on B.Cu, and ground vias. There is no RGMII, crystal, switcher or 1.0 V copper there.
- Cable pairs: 8.3 to 15.2 mm, skew 0.03 mm or less in each pair, over ground until y 111.14, then 4.1 mm (pairs 0, 3), 4.9 mm (pair 2) and 11.1 mm (pair 1)
  over the opening, under the jack body.
- Crystal centre: 5.85 mm from the jack body, 6.75 mm from the nearest jack signal pin. L1 centre: 10.25 mm from the jack body. Input capacitors: 10 to 12 mm.
- TX_CLK's centre-line is 1.04 mm from the board edge for 22.0 mm; RX_CTRL's is 2.04 mm from it for 11.8 mm.
- Lane-to-lane gaps: 0.30 mm in the TX bundle and inside the accordions, 0.45 mm between RX lanes near the PHY, 2.4 mm between RX rows.
  Smallest gap between two different RGMII lanes anywhere: 0.20 mm (fan-out at the PHY pins).

### Judgement (not measured, not simulated)

- **Against rev C, better**: rev C had 7 RGMII vias, each one a place where the return current must change plane; here there are none and the lanes stay over
  one unbroken plane. All four cable pairs are shorter, three of them by about 7 mm. The noisy parts no longer sit on an outer face: they are between the cape's planes and the
  PocketBeagle, and the outer face (B.Cu) carries only supplies, slow nets and two test points. The space between the boards is open at the sides, so this
  is not a shield, but it is no worse than rev C's open face.
- **Against rev C, worse or new**: the TX_CLK run along the west edge is the main risk of this plan: a 125 MHz clock 1 mm from the board edge for 22 mm.
  It is over the plane and 0.1 mm above it, so the field is tightly held, but an edge is where it leaks. If a scan shows 125 MHz at that edge, the fallback is
  to give TX_CLK one via pair (as many as rev C) and cross on B.Cu instead; the plan does not need it otherwise.
- **Uncovered front 17.5 mm**: the choice of PHY position keeps everything that switches fast under the PocketBeagle. What is exposed is the shielded jack
  and the pairs under its body, which is the normal situation for any board with a jack at its edge. The pairs cross the ground edge at right angles or at
  45 degrees and only the centre-tap track runs beside them over the opening. I expect the cable's common-mode noise to be set by the PHY and its supply filtering, not by the
  position of the jack.
- **Switcher and crystal**: both are 3 mm or more inside the PocketBeagle's edge and on the far side of the PHY from the TX lanes. The switcher's loop is
  small (input capacitors 0.7 to 2.6 mm from pin 29, inductor 1.5 mm from pin 30, output capacitors against the inductor with their ground via 0.9 mm away).
  L1 should be a shielded type: an open inductor would face the PocketBeagle's underside 10 mm away. The 9 mm XI lane picks up more than a short one;
  the nearest fast lane is RX_CLK, 2.1 mm from the C14 end of it, which I judge acceptable for 25 MHz.
- **Facing the PocketBeagle**: microstrip 0.1 mm above its plane does not couple noticeably into a board 11 mm away. The PocketBeagle's own noise onto the
  cable pairs is the more likely direction, and the pairs are almost entirely outside its outline.
- **PHY heat**: the exposed pad has nine vias into three ground layers, as before, and the back of the board under the PHY is nearly unbroken pour.
  The PHY now sits in the 11 mm gap under the PocketBeagle instead of in free air, so it will run somewhat warmer than rev C. With well under 1 W and a
  125 degC junction limit I expect a large margin, but I have not calculated it.

## 10. The checker

`inner_check.py inner_plan.json --faults --draw` loads the real pads of every placed part from the library footprints (copies in `inputs/`), the netlist
`inputs/revd2.net` and the fixed pads `inputs/long_pads.json`, and checks:

- every netlist part placed, on the right side (test points on B.Cu, all others on F.Cu);
- copper clearance 0.15 mm between all pads, tracks, vias and copper zones of different nets on each layer (0.30 mm to the chassis island and to the jack's
  unplated holes), crossings, 0.50 mm to the board edge, track angles 0/45/90;
- courtyard overlap between all parts, including the jack and both headers;
- gaps between the legs of each meander;
- rule 4: no ground on any layer within 0.5 mm of jack pins 1-9; ground at least 0.5 mm from the chassis island;
- every RGMII lane over the In1 plane with 0.25 mm margin and not under the jack;
- connectivity of every net (opens, dangling copper), with each ground pad needing copper to a via inside the plane;
- per lane: one chain from PHY pin through the series resistor to the header pin, via count against rev C (rule 2), length, group spread;
- per cable pair: one F.Cu piece pad centre to pad centre, no via (rule 1), skew below 0.5 mm;
- switcher distances from the datasheet and no via on REG_OUT; nearest capacitor to each supply pin.

Result on the final geometry: **0 failures** (output in `check_output.txt`). Smallest gaps found: pad to track 0.155 mm (R21 pad to the TD3 escape),
track to via 0.161 mm, pad to via 0.175 mm, pad to pad 0.30 mm.

Deliberate faults, each applied to a copy of the plan: lanes swapped in a header gap, R13 moved 0.25 mm, a via next to a lane, C20 pushed into C2,
TX_CLK 0.6 mm nearer the edge, a meander leg removed from TD3, ground plane cut at y 99, ground poured under the jack pins, R39 not placed, the 1.0 V track
moved onto the INT track, a ground via left out, L1 moved 6 mm, pair 0 without its compensation loop, a via on RD2. **All 14 are caught.**

`xcheck.py` is a second, independent check that shares no code with the first (plain segment geometry): it recomputes the twelve lane lengths and eight
pair lengths, counts vias on those nets and looks for centre-line crossings on each layer. It gives the same lengths, 0 vias and 0 crossings
(`xcheck_output.txt`).

## 11. Not verified

- Nothing was drawn in KiCad and no KiCad DRC was run; the plan exists only as `inner_plan.json`.
- The header pin positions and nets come from `long_pads.json` as given; I did not re-derive the mirrored pin map.
- Track impedances (0.15 mm = 50 ohm, 0.13/0.20 mm = 100 ohm) and the module lengths are taken from the brief. The pairs are not 100 ohm over the opening.
- The pours are modelled as solid areas: thermal reliefs, pour islands and the F.Cu pour between lanes were not evaluated.
- No signal-integrity or EMI simulation; crosstalk is judged from spacing only.
- Part heights under the PocketBeagle were not checked in 3D; all parts there are below 1.5 mm, against 7 mm allowed.
- JLCPCB assembly rules were not checked. The closest SMD pad to the jack body is C4 at 0.71 mm; the closest pads of two parts are 0.30 mm apart.
- The crystal's load capacitors were not recalculated for the 9 mm XI lane.
- PHY temperature was not calculated.

## 12. Compromises in detail

1. **PHY 0.40 mm off the jack's centre line.** The crystal footprint's courtyard is 5 x 5 mm for a 3.2 x 2.5 mm part. Centred, the pocket between it and
   the PHY is too narrow for C10 and the lanes of pins 36-40. Shrinking that courtyard in the library would allow a centred PHY.
2. **Edge-strip lanes and header-gap passes.** TX_CLK and RX_CTRL enter their pins from the board-edge side because the pin order on J2 cannot be reached
   from the inside without a crossing. The gap between two header pads is 0.84 mm; a 0.15 mm lane has 0.345 mm to each pad. The headers are soldered from
   the back, so the iron does not touch these lanes.
3. **Six straps moved** (section 4): a schematic edit of six pads.
4. **Two 3.3 V entries.** J2.14 feeds the switcher, pins 28, 29 and 40 and the straps; J3.23 feeds pin 11 and the MDIO/MDC pull-ups. Joining them on the
   cape would need a B.Cu link across the MDC, MDIO and RESET tracks. A link is possible along y 110.95 on B.Cu if wanted; it is not drawn or checked.
   The checker treats the two pins as joined on the PocketBeagle and says so in its output.
5. **Long accordions on TX.** TX_CTRL's module length (74.32 mm) sets a group total of 128.8 mm, so TD3 carries 119 mm of cape copper. This follows from
   matching to the module lengths, not from this geometry.
6. **Crystal.** XI 9.1 mm, XO 4.6 mm. INT and the three LED nets cross under the crystal on B.Cu, with both ground planes between.
7. **Switcher copper against the datasheet.** The datasheet asks for more than 40 mil to DVDD33 and more than 60 mil on REG_OUT, and no via on either.
   Here the 3.3 V strip is 0.60 mm (24 mil) and REG_OUT is 0.2 mm on the pin, 0.43 mm for the next 1 mm, then 1.4 mm wide; both are limited by the 0.2 mm pins and the 0.4 mm
   pitch. REG_OUT has no via. The 3.3 V feed has vias, but before the input capacitors, not between them and the pin.
8. **1.0 V on the back.** Pins 3, 8, 21 and 38 are on three sides of the package, so the 1.0 V rail reaches them on B.Cu through one via per pin group,
   each next to its capacitor.
9. **Ground opening** drawn 1.46 mm wider to the west than the brief's line, to clear the centre-tap pad.

## Appendix: raised-header version

Not planned and not checked after the change of geometry, so no verdict. What carries over is the routing method (RX comb, edge-side entry for TX_CLK and
RX_CTRL, lanes between resistor pads). With the PHY about 17.5 mm further north, each of the five RX data and control lanes would need roughly 35 mm more
meander, in less free area because the jack would sit between the headers.

## Files

All in the working folder of the study (only the files kept here are in the repository):

- `plan.md` this report
- `inner_plan.json` placement, tracks (real net names), vias, zones, netlist changes
- `inner_check.py` the checker; `check_output.txt` its output on the final plan, with the fault tests
- `build_plan.py` generates `inner_plan.json` (lengths solved by bisection); `gen_plan_md.py` writes the tables of this report
- `xcheck.py`, `xcheck_output.txt` the independent cross-check
- `all.png` whole board, `phy.png` PHY and jack area (B.Cu tracks dashed)
- `inputs/` read-only copies of the footprints, netlist and fixed pads used
