# Rev D board review (RTL8211F cape, 4 layers) and power-copper fix

Reviewed: `board/pocketbeagle2_ethernet_cap.kicad_pcb` as drawn (691 track segments, 230 vias, 18 zones), the netlist `revd3.net`,
the schematic sheets, both datasheets. All numbers below come from the board file unless marked *judgement* or *from memory*.
Tools: my own geometry scripts (shapely) and `kicad-cli 10.0.9` DRC with zone refill on copies.

## Verdict

**Ready for a two-board prototype after the changes in `changes.json` (M1) and the two order checks in M2.**
I found no electrical error that would stop the board from working: netlist and board agree on every pad, every PHY pin is wired
as the datasheet asks, the straps give the right mode, the jack wiring matches the manufacturer's drawing.

---

## Must fix before ordering

### M1. Switcher copper against datasheet 9.1.1 (the agreed Part B change)

The datasheet closes the list with "Violation of the above rules will damage the IC".
*Judgement:* the board as drawn would most likely work (input capacitors 0.7 to 2.6 mm from the pin on the PHY's layer, vias only
upstream of them), but the fix is small and checked, so do it before paying for boards.

| rule (9.1.1) | as drawn (measured) | after the change (measured on the refilled copy) |
|---|---|---|
| REG_OUT copper wider than 1.52 mm | 1.04 mm | **1.75 mm** |
| 3.3 V to DVDD33 wider than 1.02 mm | 0.59 mm | **0.72 mm** (limit, see below) |
| no via on the DVDD33 trace | 2 vias into a 0.8 mm B.Cu track 22 mm long, 2 more at J2.14 | 3 vias from an In2 area into the capacitor copper, J2.14 touches the area directly; none between capacitors and pins |
| input capacitors within 5 mm | C2 0.72, C20 1.67, C22 2.62 mm | C20 1.02, C22 1.97, C2 (100 nF) 4.37 mm |
| inductor within 5 mm of REG_OUT, same layer, no via | 1.5 mm, yes, none | unchanged |

- "Width" is the largest circle that can travel inside the copper from one pad to the other. The pin pads themselves are 0.20 mm wide;
  that part cannot be widened by any layout.
- The 3.3 V strip cannot reach 1.02 mm without moving RGMII lanes: pads 28 and 29 together span 0.60 mm, pin 30 (REG_OUT) is 0.2 mm
  to the west and the RXC lane 0.4 mm to the east. 0.72 mm is everything between them at 0.15 mm clearance.
- Details, reasons and checks are in "Part B" below. Exact edits: `changes.json`.

### M2. Order data (process, not copper)

1. **Placement rotation of U2 is unchecked.** `tools/make_build.py` corrects rotations by footprint name (`ROT_FIX`); it has entries for
   `HTQFP-`, `SOT-23` and the header, none for `QFN-40_5x5mm_P0.4mm`, `L_2.5x2.0mm` or `VXM7`. Rev C's PHY needed 270 degrees.
   A PHY placed one corner round is a dead board. Check pin 1 of U2 in the JLC placement preview (or add the entry) before confirming.
   *Verified:* the script text. *Not verified:* what JLC's model needs.
2. `REV = "rev.C"` in `make_build.py` (the build would overwrite the rev C folder) and the title blocks of the board and all sheets
   still say REV.C. The silkscreen says REV.D with the logo under it.
3. Order with ENIG. The board file has no finish set; U2 has 0.20 mm pads at 0.4 mm pitch. *Judgement.*

---

## Should fix (none of these stops a prototype)

### S1. Ground-pin thermal reliefs open the reference plane under three RGMII lanes
- J2.22 (GND, 185.13/86.52): its relief gap on In1 lies under RD3 (y 85.25) and RD2 (y 87.79), 0.92 mm of each lane has no plane below.
- J3.15 (GND, 207.99/78.90): the same under TD3 (x 206.85), 0.96 mm.
- The reliefs also merge with the neighbours' clearance holes into openings 7 mm long along the header columns (In1 and In2).
- Effect (*judgement*): a small inductive step and shared return for RD2/RD3; not a failure, easy to remove.
- Fix, tested on the copy: one custom rule that makes the ground header pins solid on In1 only, spokes stay on the other three
  layers for hand soldering. Text in `changes.json` (`custom_rule`). After it, the three lanes are off the plane only for the last
  1.25 mm into their own header pin, like all others.

### S2. The custom rule file is dead from its second rule on
`pocketbeagle2_ethernet_cap.kicad_dru`, rule "via and thermal-via annular ring", uses `A.Parent.Reference`. KiCad 10.0.9 drops that
rule and every rule after it without a message, so "MDI differential pairs" and "RGMII RX group skew" have never run
(verified with a probe rule; `A.memberOfFootprint('U2')` works). With the rule repaired, DRC reports:
- pair gap 0.27 mm (limit 0.25) for the first 2.5 to 2.8 mm at the PHY pads of pairs 1 and 2 (the pads are 0.4 mm apart, the pair 0.33);
- uncoupled length 11.2 mm (pair 1) and 5.5 mm (pair 2) against 4 mm: the split under the jack to pins 4/7 and 5/6;
- skew errors that come from the rule itself (it compares all eight MDI nets, and RX lanes on cape copper only although they are matched
  against module lengths). Rewrite or drop those two skew constraints.
None of these is a fault of the copper; they are what the jack's pin pattern forces. *Judgement.*

### S3. U2 exposed-pad vias have thermal spokes on In1, In2 and B.Cu
Nine 0.5/0.2 mm pads, four 0.5 mm spokes each. Set them to solid (`changes.json`, `pad_zone_connection`); tested: ground under the pad
goes from 73-80 % to 100 % on the three layers. Better heat path, and no ring of holes in the In1 plane under the PHY.

### S4. Crystal load capacitors (*estimate*)
X1 is a 12 pF part, C14/C18 are 15 pF. With 1.5 to 1.7 pF of track per node (from the copper) and 2 to 3 pF per PHY pin (assumed),
the load is about 9.5 to 10.8 pF, so the clock runs roughly 12 to 25 ppm fast; the PHY allows 50 ppm in total.
Fit 18 or 20 pF C0G, or measure the 25 MHz on the first board and then decide.

### S5. Jack shield pins are weakly tied to the chassis island
J1.10 has no zone connection on any layer (one 0.8 mm F.Cu track only); S1 has one spoke per layer, S2 two or three.
Set the three pads to solid (`changes.json`). The island is small, soldering stays easy. Tested, DRC clean.

### S6. X1 has no SMD attribute on the board (library footprint has it)
The project's own build script is not affected (it filters by BOM), but any "SMD only" position export drops the crystal.
Update the footprint from the library.

### S7. South ground strips (zones `GND_*_south`) in my copy only butt against the main ground zones
The fills touch along a line with zero overlap and there is no stitching via between x 187 and 206 south of y 124.4
(only jack pins 12 and 13 tie the four layers there). You have already changed these zones in the live board, which I cannot see:
make sure the strips overlap the main zones by 0.5 mm or more, and add two or three ground vias in the strip.

---

## Notes and measurements (Part A)

### 1. Electrical (verified against datasheet and netlist unless marked)
- **Board against netlist:** 0 differences (pads, parts, values). 0 unconnected except VOUT.
- **Supplies:** pins 11, 40 (AVDD33), 29 (DVDD33), 28 (DVDD_RG) on 3.3 V; 3, 8, 38 (AVDD10), 21 (DVDD10) on the 1.0 V rail;
  REG_OUT goes only to L1; exposed pad on ground with nine vias.
- **Straps** (all 4.7 k): address 001 (R32 up, R37 down, R38 down), PLL on (R40 down), TX delay off (R39 down), RX delay on (R33 up),
  external I/O supply (R31 up), 3.3 V I/O (R35, R36 down). This matches the AM62x: its TX clock delay is always on and RX must be delayed
  by the PHY. All six RX straps sit on the header side of the 22 ohm resistors, confirmed in board and netlist.
- **Not checked, worth one measurement:** the five RX strap nets on P1.19/21/23/25/27 also reach the PocketBeagle's ADC inputs.
  On the first board measure during reset: RD3 and RD0 above 2.0 V, RXC, RXCTL, RD1, RD2 below 0.8 V. If a strap reads wrong the PHY
  still answers at address 0 and the Linux driver sets the delays from `phy-mode`.
- **RSET** 1.5 k + 1.0 k = 2.50 k. **Reset:** pull-up only; the device tree should hold reset low 10 ms and wait 30 ms.
  **INT:** open drain, 2.2 k. **MDIO** 1.5 k, **MDC** 2.2 k.
- **CLKOUT (pin 35)** is open but outputs 125 MHz by default: disable it in the device tree (`realtek,clkout-disable`).
- **LEDs:** LED1/LED2 are active high (straps down), 470 ohm into the jack LED anodes (11 green, 14 yellow), cathodes 12/13 on ground:
  they light, dim (1 to 2.7 mA). Default functions: green = 100M, yellow = 1000M.
- **Jack:** pin functions, pair order and polarity match the HanRun drawing (downloaded by my helper, in `work/a1/dl/`); footprint hole pattern
  matches. Centre tap: one 100 nF (C4), forced by the jack's common tap. Shield and pin 10 to chassis, C36 1 nF/2 kV and R29 1 M to ground.
  Not proven on hardware (rev B had another jack).
- **Footprints:** U2 pad geometry, pin 1 position and numbering direction, exposed pad 3.7 mm: match the package table. X1 pads 1/3 crystal,
  2/4 ground. L1 two pads.
- **Decoupling** (edge to edge): pin 3 C3 0.44, pin 8 C7 0.44, pin 38 C10 0.49, pin 21 C13 0.44 / C17 1.17, pin 11 C9 0.66 / C16 1.34 / C37 2.23,
  pin 40 C24 1.85 mm. Pin 40 was the weak one (40 mm of 0.5 mm track from J2.14); after M1 its via lands in the In2 area.
- **Inductor** 2.2 uH moulded, 85-98 mOhm, Isat 2.7 A (need 0.6 A, below 0.8 ohm). 2 x 10 uF X5R 0402 in and out
  (*from memory:* 3-4 uF each at 3.3 V).

### 2. Signal integrity (from the real copper)
- **Layer and vias:** all 12 RGMII lanes and all 8 cable-pair tracks are on F.Cu only, 0 vias. Width 0.15 mm (RGMII), 0.13 mm (pairs).
- **Lengths** (pad centre to pad centre through the copper graph; cape + 1.02 resistor + module length from the plan):
  RX group 76.483 mm each, spread 0.000; TX group 128.770 to 128.771 mm, spread 0.001. Pairs: 9.010/9.039, 15.220/15.249, 8.726/8.755, 8.320/8.290.
- **Reference plane:** every lane lies fully over In1 ground except the last 1.0 to 1.25 mm into its header pin and the three places in S1.
  The return legs of TD1, TD2, TD3 on x 206.85 run 0.015 mm inside the edge of the J3 pin clearance holes (three pins each, about 1 mm long):
  a small impedance bump, no gap. TD3 passes 0.3 mm of the MDIO via's clearance hole at (202.2, 105.2) with half its width.
- **Spacing:** 0.30 mm gaps (3 x the dielectric height) in the TX bundle for 17 to 26 mm and inside the accordions, 0.45 mm in the RX bumps,
  0.20 mm only in the first millimetres at the PHY pins. *Judgement:* 2 to 3 % crosstalk, fine at 3.3 V swing.
- **Impedance** (*calculated with the IPC formula, not JLC's calculator*): 0.15 mm over 0.0994 mm prepreg, er 4.1: about 49 ohm;
  0.13/0.20 mm pair: about 100 ohm. The board file's stackup (0.1 mm, er 4.5, 35 um inner copper) differs slightly from JLC04161H-3313
  (0.0994, about 4.1, 15 um inner); this only affects KiCad's own numbers.
- **Length is matched, delay is only as good as three things I cannot verify** (*judgement*):
  1. Module lengths are lengths. If the PocketBeagle routes RGMII on inner layers (about 7 ps/mm) and the cape on outer (about 6 ps/mm),
     TD3 (8 mm module, 119 mm cape) and TX_CTRL (74 mm module, 53 mm cape) differ by up to about 65 ps although the lengths agree.
  2. The module table is matched to +/-3.5 mm (about 20 ps).
  3. Tight accordions arrive early: TD0-TD3 have 46 to 72 mm in 0.30 mm-gap meanders, I estimate 10 to 20 ps early against TX_CLK, which has none.
  The AM62x condition is 50 ps (table 6-35). The timing itself has 0.2 ns per side (1.2 ns given, 1.0 ns needed, both directions),
  so I expect it to work; it is not inside TI's condition with certainty.
- **Series resistors R8-R11, R13, R14** sit at the PHY, which is the receiving end of the TX lanes: they do not terminate. Harmless.
- **Cable pairs** over the opening under the jack (no plane, by your rule): 4.3 to 5.1 mm, pair 1 11.3 mm. At 125 MHz this is short. *Judgement.*
- **TX_CLK** runs 22 mm with its edge 0.97 mm from the board edge, 0.54 mm inside the In1 plane edge; five ground vias along that strip.

### 3. Return paths, islands
- In1 is one piece; the only large opening is the jack area (231 mm2, intended). Other holes above 3.5 mm2 are the merged header
  clearances of S1.
- F.Cu ground pour: 11 pieces. Four small ones hang on a single via: (182.4..185.4, 110.2..111.8), (190.6..193.3, 105.9..107.7),
  (203.2..203.8, 102.6..103.6), (203.2..205.6, 98.6..103.3). The four fingers between the RX rows have 2 to 4 vias each. Acceptable.
- B.Cu ground under the PHY was an island of 74 mm2 held by 8 vias; after M1 the B.Cu pour is one piece.

### 4. Manufacturing (JLC limits *from memory*)
- Vias: all 0.45/0.2 mm (ring 0.125); exposed-pad vias 0.5/0.2. Through-hole rings 0.24 to 0.435 mm. The 0.2 mm drill may cost extra.
- Tightest: copper to copper 0.155 mm (R21 pad to TD3); holes of different nets 0.50 mm (LED vias); copper to edge 0.50 mm;
  jack peg holes to chassis copper 0.20 mm.
- Courtyards: no overlaps (many abut at 0.01 to 0.02 mm). Pad to pad between parts 0.31 mm or more.
- U2 paste: four 1.35 mm windows = 52 % of the exposed pad; four of the nine vias sit inside paste windows (0.2 mm holes, tented on the back).
  Mask web 0.2 mm between pins.
- Heights under the PocketBeagle: L1 1.2, U2 0.9, X1 0.8, 0402 0.6, header plastic 2.5 mm, against 8.07 mm.
- Jack overhangs the south edge by 4.7 mm (process rails east/west); it is taller than the gap, its rear face clears the PocketBeagle edge by 0.97 mm.
- Header ground pins have reliefs on all layers (see S1 for In1). The comment "headers sit on the back" in `make_build.py` and the README is stale:
  J2/J3 are on the front now.
- BOM: 17 LCSC numbers present; U2, J1, L1 are extended parts.
- DRC categories in `drc5.json` besides the known ones: 59 field mismatches (cosmetic), 4 library mismatches (L1, U1, U2, X1), 2 silk at edge.

### 5. EMI and heat (*judgement*)
- EMI: no lane changes layer, the planes under them are whole, the switcher and crystal are under the PocketBeagle, B.Cu carries only supplies
  and slow nets. The points I would watch on a scan: 125 MHz along the west edge (TX_CLK), 125 MHz from CLKOUT if not disabled, and the
  switcher's 1 to 2 MHz on the 3.3 V rail back into the PocketBeagle. M1 helps the last one (plane feed, three vias, tighter 10 uF).
- Heat: datasheet has no active-power figure. Assuming 0.4 to 0.6 W and 35 to 45 K/W (*from memory*): 15 to 25 K above the air in the gap,
  roughly 55 to 65 C junction at 25 C room. Fine. S3 improves it slightly.

---

## Part B: the In2 3.3 V area

### Is the agreed proposal sound? Yes, with five adjustments.
1. **Two areas, not one.** `V33_In2_W` (350 mm2) from J2.14 down to the PHY, `V33_In2_E` (76 mm2) from J3.23 down the east side.
   MDC, MDIO and RESET run on B.Cu on x 200.75 to 202.2 from y 61 to 106.7; one joined area would put a plane boundary under them twice.
   As drawn, **no MDC/MDIO/RESET track crosses a 3.3 V boundary** (measured: 0 crossings). Only INT (open drain), the three LED nets and
   the 1.0 V rail cross, all static.
2. **The two areas stay joined by a piece of B.Cu track that already exists** (R20/R21 via to the pin 11 via, 0.5 mm), so the net is one
   piece and DRC stays clean. The thin link along y 110.95 at the ground edge by the jack goes.
3. **A strip of the west area runs under the PHY's south pin row to the pin 11 via**, so all four 3.3 V pins of the PHY (11, 28, 29, 40),
   the strap pull-ups and TP1 land in the area with one via each. All 3.3 V tracks on B.Cu except the link and a 1 mm stub to TP1 are deleted.
4. **Ground stays on In2 under the exposed pad** (the area stops at y 101.9 north and x 192.0 west of the PHY, the strip starts at y 107.45),
   and around and under the jack: the area ends at y 110.45, the jack opening starts at 111.14.
5. **J2.14 and J3.23 join solid**, not with spokes: between their neighbours only one or two spokes would land (tried). One inner layer
   of solid copper is easy to solder.

Effects, as asked:
- **B.Cu tracks:** see 1. The B.Cu ground pour becomes one piece (it was two).
- **Stitching vias:** 37 of the 204 ground vias pass through the areas and now tie F.Cu, In1 and B.Cu only. In1 is the reference of every
  fast lane and is untouched. In2 ground shrinks from 1865 to 1406 mm2 and stays one piece.
- **Heat path:** unchanged or better: In2 ground under the pad is kept and the pad vias become solid (S3).
- **EMI:** the area lies 0.1 mm above the B.Cu ground pour (about 150 pF of plane capacitance) and between two ground layers; its edges
  are inside the board. The 3.3 V no longer runs 34 mm beside the J2 pins and 6 mm along the jack-side ground edge on the outer face.
  *Judgement:* better than before.

### Parts and copper at the PHY
- **No lane moves, L1 does not move, C21/C23 do not move.** 511 lane, pair and crystal segments are identical before and after (compared).
- **C20 and C22 (10 uF) become the two capacitors at pins 28/29**, 0.3 mm north of where C2/C20 were; this opens a 1.75 mm channel for REG_OUT
  between C20's ground pad and pin 31. C2 (100 nF) turns upright at the north end of the strip. A 10 uF 0402 has the same package
  inductance as a 100 nF 0402, so nothing is lost at the pins; both bulk capacitors are now closer than before (1.02 and 1.97 mm).
- **Three 3.3 V vias** at the north end, beyond the capacitors: (195.55, 97.25), (195.55, 97.90), (193.95, 97.40). The current path is
  area, vias, C2, C22, C20, pins; no via between a capacitor and the pins.
- **Two ground vias** beside the capacitors: (194.05, 100.80) 0.5 mm from C20's ground pad, (194.05, 98.60) at C2.
- **The INT via moves 0.5 mm** from (193.40, 102.55) to (193.50, 103.05); it stood in the REG_OUT channel. INT is a slow open-drain line.
- **REG_OUT copper** is one zone from L1 pad 1 to pin 30, 1.62 to 1.77 mm high (y 101.2 to 102.95), embedding the pin pad on its west side.
  As in the drawn board, part of it lies under the corner of the package, under solder mask.

### Crystal: not worthwhile
XI is 9.06 mm, XO 4.6 mm (+2.2 mm to C18). The crystal sits 4 mm west of the PHY because C10, R22, C24 and the INT/LED vias fill the pocket
between them; turning the crystal only swaps which of the two nets is long. A shorter XI would save about 0.1 pF per mm, which is small
against S4. Leave it.

### How the changes were checked
- Applied to a copy by script (`work/apply.py`, input `changes.json`), result `mod/pocketbeagle2_ethernet_cap.kicad_pcb`.
- `kicad-cli pcb drc --refill-zones`: 0 clearance, hole, edge or courtyard errors (U1's courtyard excluded as in the project), 1 unconnected (VOUT, known).
  Remaining messages are the known silkscreen, co-located holes and the four south-zone intersects of my copy.
- Independent shapely check of the 42 new or changed copper items: smallest gap to another net 0.150 mm (zone clearance); new via holes
  0.52 mm or more from holes of other nets, 0.45 mm from each other (same net).
- Silkscreen: the moved C2, C20, C22 add 4 silkscreen warnings (38 overlap, 35 over copper, were 35 and 34); tidy them with the others.
- Pitfall met on the way, relevant when applying: KiCad changed two new 3.3 V vias to GND on load because old ground fill was still under
  them. Refill the zones before adding the vias, then check the via nets (`_apply_order` in `changes.json`).

---

## Could not check
- JLC's part-model rotations, current capability limits and the 0.2 mm drill surcharge; whether Economic assembly accepts the overhanging jack.
- The PocketBeagle 2 layer and delay of its RGMII traces, its ADC front end on the strap pins, and its 3.3 V rise time (must be above 0.5 ms).
- PHY XI/XO pin capacitance, PHY power at gigabit, the datasheet's regulator figure (not in the text).
- A physical HR911130A; LED brightness.
- The device tree (address 1, `rgmii-rxid`-style mode, reset timing, CLKOUT off).
- The live board: this review is of the copy in `board/`; your later zone-priority fix is not in it.
- No field solver, no simulation: impedance, crosstalk, delay, EMI and temperature are calculations or judgement as marked.

## Files
- `changes.json` exact edits; `changed_area.png` before/after picture
- `mod/pocketbeagle2_ethernet_cap.kicad_pcb` the changed copy, `mod/drc.json` its DRC, `mod/pocketbeagle2_ethernet_cap.kicad_dru` the tested rule
- `work/` scripts (`extract.py`, `geo.py`, `si.py`, `width.py`, `apply.py`, `mkchanges.py`, `run.sh`), `work/a1/` electrical, `work/a4/` manufacturing
