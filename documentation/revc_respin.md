# Rev C respin — cost-down (review checkpoint)

Branch `revc-respin`, started 2026-12-17. Goal set by the user: **the finished cap must
cost less than $15 per unit at 10 units.** Rev B costs about $32.

State: **schematic done and verified; PCB placed, routed and poured** (section 6). The decisions
in sections 3 and 6 need your review.

On 2026-12-17 you changed the arrangement: **every part, including the RJ45, sits on the
front (F.Cu), with the jack at the south edge; the two 2 x 18 headers are on the back
(B.Cu)**, so the PocketBeagle plugs in from behind and the front shows all components.
Test points go on the front as well. See decisions 8, 12 and 20 to 22.

## 1. Cost at 10 units

Prices are the JLCPCB parts listing on 2026-12-17 at the quantity needed for 10 boards.
Fees are JLCPCB economic assembly: setup $8.18, stencil $1.53, $3.07 per extended part
type, $0.0016 per SMT joint, hand soldering $3.58 per order plus $0.0164 per joint.
Shipping, VAT and customs are not included. The bare-PCB price ($1.40) is a third-party
estimate, not a JLCPCB quote.

| | Rev B | Rev C |
|---|---|---|
| Parts per board | about $20 for PHY, jack, oscillator and 2.5 V LDO alone | **$6.66** for everything |
| Extended part types | 19 | **9** |
| JLC solders the SMD parts, you solder jack and headers | — | **$12.09** |
| **JLC solders the SMD parts and the jack, you solder the headers (chosen on 2026-12-17)** | — | about **$12.70** |
| JLC solders everything | about $32 | about **$19.50**, plus a panel |

Correction: an earlier version said $13.89 for the last line. That used Economic fees, but the headers are on the back and JLCPCB
does double-sided boards only with Standard assembly: setup $51.12, stencil $16.42, $1.53 per part type, and at least
70 × 70 mm, so a panel. To stay below $15, solder the headers by hand. What to select on the order form:
[README](../README.md#ordering-rev-c-at-jlcpcb-what-to-select).

Where the money went:

| Line | Rev B | Rev C |
|---|---|---|
| PHY | DP83867IRPAPR $7.64 | DP83867CRRGZR $3.39 |
| Magjack | TE 5-2301994-7 about $9.82 | HanRun HR911130A $2.10 |
| Clock | ECS oscillator $1.36 | crystal X322525MOB4SI $0.09 |
| 2.5 V LDO | TPS7A2025 $1.22 (no stock) | TLV73325 $0.12 |
| Board LEDs and FETs | 3 LEDs, 3 BSS138, 3 resistors | removed, the jack LEDs are used |
| Passives | Murata, Vishay (all extended) | Samsung, UniOhm, FH (mostly basic) |

Possible further savings, **not applied** (each needs your approval):

- C36 4n7 2 kV 1210 (extended) → 1 nF 2 kV 1206 `C9196` (basic): about $0.45 per unit.
  Value and footprint change.
- R22 11K, R30/R31 5K76, R7/R32 2K49 are extended 0402 parts ($0.92 per unit in fees
  for three lines). The 0402 parts I found for these E96 values are all extended.

Stock risk: JLCPCB had **121** DP83867CRRGZR on 2026-12-17. Check again before ordering.

## 2. What changed against rev B

| Item | Rev B | Rev C |
|---|---|---|
| U2 | DP83867IRPAPR, HTQFP-64 | DP83867CRRGZR, VQFN-48 (RGMII only) |
| J1 | Bel 1840888-1 footprint, TE 5-2301994-7 fitted | HanRun HR911130A (2 LEDs) |
| Clock | Y1 oscillator, C4 100n, C14 27p, C18 22p, TP4 | X1 25 MHz crystal, C14 = C18 = 15 pF |
| Status LEDs | D1–D3, Q1–Q3, R23/R27/R28 200R | jack LEDs, R23/R27 470R |
| Straps | RX_CTRL, LED_0, RX_D7 (R5) | RX_CTRL only. LED_0 is left open (mirror mode off), the RGZ package has no RX_D7 |
| U4 | TPS7A2025PDBVR | TLV73325PDBVR (same SOT-23-5 pin-out) |
| Test points | TP2 on CLK_OUT, TP4 on the 25 MHz clock | both removed; TP1 and TP5–TP8 stay |
| Passive MPNs | Murata / Vishay | Samsung / UniOhm / FH, same values and packages |

Removed: D1, D2, D3, Q1, Q2, Q3, R5, R28, R31, R32, TP2, TP4, Y1. `C4` is reused as the
jack centre-tap capacitor. 72 components, 21 BOM lines.

Unchanged: `io` sheet, RGMII series resistors R8–R19, MDIO pull-ups, PHY decoupling
(the RGZ package has the same number of supply pins per rail), U3 TLV73311 1.1 V rail,
chassis network R29 ∥ C36.

Pin-out of the new PHY: [U2-DP83867CRRGZR_pin_out.md](U2-DP83867CRRGZR_pin_out.md).

## 3. Decisions to review

You approved the first six, and 8, 12, 20 and 21, on 2026-12-17. The rest are
engineering choices made while drawing; **please confirm or correct each one.**

| # | Decision | Basis |
|---|---|---|
| 1 | PHY DP83867CRRGZR, QFN-48 | your choice; same Linux driver, straps and mirror mode as rev B |
| 2 | Magjack HanRun HR911130A | your choice |
| 3 | Board LEDs D1–D3 and FETs Q1–Q3 removed | your choice |
| 4 | 25 MHz crystal instead of the oscillator | your choice |
| 5 | Jack LEDs driven by the PHY: green = link (LED_0), yellow = activity (LED_2) | your choice |
| 6 | 2.5 V LDO TLV73325PDBVR | your choice |
| 7 | LEDs wired PHY pin → 470R → LED anode, cathode to GND, no FET | datasheet 7.5.2: with a strap in mode 1–3 the LED pin is an active-high driver. About 2.5 mA per LED |
| 8 | Mirror mode **off**: LED_0 strap left open (mode 1), R31 and R32 removed | your approval. Jack and PHY are on the same side, so the pin order no longer needs mirroring. The LED and its 470R can only pull the pin towards GND, which is mode 1 |
| 9 | LED_1 not used (no-connect) | the jack has two LEDs only; speed is not displayed |
| 10 | J1 pin 1 (common centre tap) → one 100n (C4) to GND | **deviation from the TI layout note**, which asks for one capacitor per centre tap. The HR911130A joins the four PHY-side centre taps inside the jack, so it cannot be done differently with this part |
| 11 | J1 pin 10 (internal 4 × 75R + 1 nF / 2 kV termination) → CHASSIS, with both shield tabs | CHASSIS is tied to GND through R29 1M ∥ C36 4n7, as in rev B |
| 12 | MDI wired straight: MDI0 → J1 2/3, MDI1 → 4/7, MDI2 → 5/6, MDI3 → 8/9, P to +, N to − | your approval. Follows the jack's own pin names (MD0+ … MD3−) |
| 13 | Crystal X322525MOB4SI (12 pF, ±10 ppm) with C14 = C18 = 15 pF | CL = C/2 + Cstray, Cstray about 4.5 pF. No series resistor on XO, no test point |
| 14 | VDDA1P8 pins left open | two-supply mode, as rev B |
| 15 | Other straps left open (mode 1): PHY address 0, RGMII TX and RX internal delay 2.0 ns | the RGZ package has no RX_D7 strap, so R5 was removed. The device tree can override the delays |
| 16 | CLK_OUT left open, TP2 removed | the pin outputs 25 MHz by default and cannot be disabled by strap. Switch it off in the device tree (`ti,clk-output-sel`) |
| 17 | JTAG pins left open | internal pull-ups, as rev B |
| 18 | 1.1 V rail kept (TLV73311) on VDD1P0 | datasheet range 0.95–1.155 V |
| 19 | Passives switched to JLCPCB basic parts by overriding MPN / LCSC on the schematic instances | the library symbols still carry the Murata / Vishay numbers, see [library_additions.md](library_additions.md) |
| 20 | All parts on the front, RJ45 at the south edge; both headers on the back | your instruction. The board outline is unchanged. Seen from the front, the PocketBeagle is behind the board, so its pin pattern is the left-right mirror of rev B: all 72 pads keep their row and their net (checked against the rev B board) |
| 21 | Test points TP1, TP6, TP8 move to the front | your instruction ("the side that is accessible"); the back is covered by the PocketBeagle |
| 22 | J1 sits 1.96 mm further in than on rev B (centre at y = 104.05 mm) | the HR911130A LED pins would otherwise be 0.64 mm outside the board edge. The jack front overhangs the south edge by about 5 mm |

## 4. Open questions for you

1. **"All components on the same side."** Settled by you on 2026-12-17: everything on
   the front, headers on the back (decision 20). The stack is physically the rev B one
   (PocketBeagle on one face, jack on the other), only the SMD parts changed face.
2. **Temperature range.** Settled: 0–70 °C is enough (your answer, 2026-12-17). Rev B used the
   industrial PHY (−40–85 °C).
3. **Centre tap** (decision 10). Accepted by you on 2026-12-17. TI's rule is strict (datasheet figure 9-2, note A: the
   taps "must be isolated from one another"), and TI's forum answers don't support joined taps with the DP83867. Rev B's
   jack (TE 5-2301994-7) joins them too, on its pin 1, and rev B has been used and extensively tested. Difference: the TE
   jack has 4 × 0.1 µF inside, rev C has one (C4). Test gigabit on the first board, also over a long cable.
4. **TLV733 on VDDA2P5.** Its supply-noise rejection is lower than the TPS7A20's. The
   1.1 V rail already uses the same family on rev B, and that board links at 1 Gb/s.
5. **Library conventions.** The new symbols are standalone (not derived from the
   template with `extends`) and carry only Reference, Value and Datasheet; the crystal
   uses the prefix `X`. Details in [library_additions.md](library_additions.md).
6. **Enclosure.** The HR911130A has only a simplified 3D model (own work, from the drawing), and its body is not
   the rev B jack's. The enclosure in `mechanical/` was made for rev B and does not fit rev C: its light pipes start at
   D1 and D2, which are gone, and the jack sits 1.5 mm further in, where it meets the rib in the base.
7. **Title blocks.** Settled: all 8 sheets say "REV.C" since 2026-12-17. Konnect has no tool for this, so the revision
   lines were edited directly, with your permission; netlist and ERC are unchanged.
8. **Rev B test.** Settled: rev B has been used and extensively tested (your answer, 2026-12-17). Rev C keeps the same
   RGMII circuit.

## 5. Checks run on the schematic

| Check | Result |
|---|---|
| ERC, whole hierarchy | 0 errors, 1 warning (`lib_symbol_mismatch` on U1, already present on rev B) |
| Sheet pins against hierarchical labels | 0 issues |
| Reference designators | no duplicates, netlist export no longer warns about annotation. Rev B had `#PWR001` twice (io and phy); the phy one is now `#PWR015` |
| Netlist: all 49 U2 pads | match the pin-out document |
| Netlist: MDI | MDI0 P/N → J1.2/3, MDI1 → J1.4/7, MDI2 → J1.5/6, MDI3 → J1.8/9 |
| ERC after the mirror-mode change | 0 errors, same single warning |
| Header pins after moving the headers to the back | all 72 PocketBeagle pads: mirrored about the board centre line, same row, same net as rev B (0 mismatches) |
| PocketBeagle clearance, from KiCad's 3D export of the flipped board | PocketBeagle board 11.1 mm behind the cap. Nearest PocketBeagle part to the cap is the microSD socket, 8.1 mm away; nothing else is closer than 9.6 mm. The USB-C connector is on the PocketBeagle's far face, at the north end. The cap has no parts on its back, only the headers and the jack's solder pins (the jack model is missing, its pins are assumed to stick out 2 mm or less) |
| Netlist: crystal, LEDs, chassis, centre tap, straps | as described in section 3 |
| New footprints and symbols load in `kicad-cli` | yes |

Jack footprint, checked on 2026-12-17 against HanRun's drawing, by me and independently by Codex (gpt-6.3-astra) and Fable.
Result: it fits. All 18 holes in the fab drill file have the drawing's position and diameter (error 0.000 mm); LCSC's own footprint
agrees within 0.104 mm. Orientation, pin numbers, pair polarity and LED polarity are correct. The body clears the nearest pad
(C4) by 0.69 mm, and the face overhangs the board edge by 4.58 mm. Only a physical part can still show the real pin and peg
sizes: in its bottom view, HanRun draws pin 10 0.40 mm and pins 12/13 0.27 mm away from its own hole pattern.

## 6. Layout

PHY directly above the jack with its MDI pins facing it, all parts on the front, RX on F.Cu, TX on B.Cu, In1 and
In2 both ground. The scripts are in `tools/respin/revc/`: `place.py` (positions), `route.py` (routes and length
solver), `kpush.py` and `kzones.py` (write to the board through Konnect).

Lengths in mm: cape copper + PocketBeagle module (mils table in
[handover_revb_respin.md](handover_revb_respin.md), confirmed by you on 2026-12-17) + 1.6 per via + 1.02 per resistor.

| Group | Lines | Total | Clock |
|---|---|---|---|
| RX | RD0–RD3, RX_CTRL | 86.28 | RX_CLK 100.37 (+14.09, as on rev B) |
| TX | TD0–TD3, TX_CTRL | 113.19 | TX_CLK 113.19 |

| MDI pair | Length | P/N difference | Vias per wire |
|---|---|---|---|
| 0 | 15.57 | 0.00 | 0 |
| 1 | 15.57 | 0.00 | 0 |
| 2 | 15.57 | 0.00 | 0 |
| 3 | 15.57 | 0.00 | 0 |

Layout decisions to review:

| # | Decision | Basis |
|---|---|---|
| 23 | No copper plane on any layer under the jack's signal pins; ground ends 1.52 mm before the first pin row | your instruction, same distance as rev B |
| 24 | Chassis copper under the jack body only, on all four layers, with a tab to C36 (west) and R29 (south-east corner) | TI: shell separate from ground, bridged by 1 MΩ and a capacitor |
| 25 | RGMII vias: RX none, TD0–TD3 and TX_CLK one each, TX_CTRL two | you asked for none. TD1–TD3 go to the west header and must cross the RX lines |
| 26 | MDI pair 1 stays on the front without vias: N goes round jack pin 6 to pin 7, P gets the same extra length below pin 4 | your instruction. The HR911130A wraps pins 4/7 around 5/6, so one wire has to go round. About 9 mm of each wire runs uncoupled, against about 5 mm with vias |
| 27 | Pairs 0, 2 and 3 meander to the length of pair 1, all four 15.57 mm | your instruction. Both reviewers would leave them unmatched: the PHY aligns the pairs itself (datasheet 7.3.2.1) and 42 ps is far below what it corrects. Cost: pairs 0.45 mm apart instead of 0.73, about 3 dB more crosstalk (estimated -53 dB; the jack guarantees -24 dB). Commit 961bdf4 holds the unmatched version |
| 28 | Every PHY supply pin has a capacitor at the pin: 100 nF, except C1 (pin 3) and C5 (pin 9), which are 1 µF | TI asks for both values at each pin. Pins 3 and 9 have no room for a second capacitor, and their other 1 µF are 13 to 17 mm away. You approved the change; recommended by the Fable review |
| 29 | Regulators U3 (1.1 V) and U4 (2.5 V): input, output and ground are polygons with solid pads, as in TI's SOT-23-5 layout example, instead of 0.3 mm tracks only; three more ground vias (two at U4, one at U3) | your question of 2026-12-17. Pin 4 stays open: the TLV733P datasheet says it has no internal connection. U3 drops 2.2 V at about 108 mA (0.24 W, about 55 °C rise by the datasheet figure): measure it on the first board. The RGMII loops on the back leave no room for a ground via closer than 3.3 mm to its ground pin |
| 30 | Front silkscreen: the kebag logic logo (`KL_Footprints:logo-kebag-logic`, as on shish-lan, full size) with "REV.C" below it, between U3 and the RGMII resistors | your instruction. Reference `LOGO1` is hidden and board-only, so it is not in the parts list or placement file |

Cannot be met with these parts, or only in part:

- TI's recommended RGMII length (under 2 in): the PocketBeagle alone uses up to 74 mm. The 6 in limit is met.
- TI's 5 × track-width spacing: met only where there is room, not between the header pads or at the PHY pins.
- One common centre tap in the jack (decision 10), and LEDs inside the jack, which TI advises against for EMI.
- 50 Ω and 100 Ω are formula values; they were not checked against the fab's stack-up. No EMI test or simulation was run.

`/io/VOUT` (J2.24 to J3.13) is not joined on the cape, as on rev B. It is the only DRC error.

A second reviewer (Codex, gpt-6.3-astra, 2026-12-17) also found no must-fix fault. Its points were checked by Fable and
measured again. Fixed: chassis to ground (0.494 mm) is back to 0.50 mm, and the drill file lists every hole once. C1 and C5 are now
1 µF (decision 28). Open: the jack's common centre tap (decision 10), which only a gigabit test on hardware can settle.

Codex also reviewed the PHY-to-jack connection alone: wiring, polarity, terminations and chassis network are correct, and it
expects a reliable 1 Gb/s link over normal Cat5e, with fairly high confidence. Its reservations: the common centre tap may add
emissions or cost noise margin on long cables (keep C4 at 100 nF), pair 1's loop round jack pin 6 is the weakest part of the
routing, and there is no ESD protection on the MDI lines, acceptable for indoor use only. First-board test: negotiate gigabit with
several switches over short and 100 m Cat5e, run traffic both ways, and watch CRC errors, PHY register 0x15 and link drops.

An independent review of the saved board (Fable, 2026-12-17) found no must-fix fault. Applied from it: 0.25 mm thermal gap on the inner
ground planes, so that the header pins no longer break the plane under five RGMII lanes; the 3V3 via beside RX_CTRL
moved away; second ground via for C36 and for C6/C10/C20/C21; chassis to ground now at least 0.50 mm on all four layers
(1 mm moat on rev B, 0.5 mm guideline). Accepted as they are: seven supply vias sit 0.25 to 0.45 mm from RGMII lanes (target 0.45 mm), RX_CLK passes 0.63 mm from the crystal pad, lanes are 0.35 mm apart for up to 8 mm
near the PHY, and the separate 1 µF capacitors of PHY pins 3 and 9 are 13 to 17 mm away.

## 7. Remaining work

1. Your review of sections 3, 4 and 6.
2. Before ordering: the JLC points in [build/rev.C/README.md](../build/rev.C/README.md) (rotations, headers on the back, stock,
   impedance control).
3. Optional: try a physical HR911130A on a 1:1 print. The enclosure needs a rev C version.
4. Rev D (later): audio codec with microphone and stereo output.
