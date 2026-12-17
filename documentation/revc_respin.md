# Rev C respin — cost-down (review checkpoint)

Branch `revc-respin`, started 2026-12-17. Goal set by the user: **the finished cap must
cost less than $15 per unit at 10 units.** Rev B costs about $32.

State: **schematic done and verified; PCB re-layout in progress** (rev B copper removed,
jack, headers and PHY placed, nothing routed). Everything in section 3 is a decision that
needs your review.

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
| JLC solders everything | about $32 | **$13.89** |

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
2. **Temperature range.** DP83867CR and HR911130A are both 0–70 °C parts. Rev B used the
   industrial PHY (−40–85 °C).
3. **Centre tap** (decision 10): acceptable, or do you want a jack with separate taps?
4. **TLV733 on VDDA2P5.** Its supply-noise rejection is lower than the TPS7A20's. The
   1.1 V rail already uses the same family on rev B, and that board links at 1 Gb/s.
5. **Library conventions.** The new symbols are standalone (not derived from the
   template with `extends`) and carry only Reference, Value and Datasheet; the crystal
   uses the prefix `X`. Details in [library_additions.md](library_additions.md).
6. **Enclosure.** The HR911130A footprint has no 3D model yet, and its body is not
   the rev B jack's. The enclosure in `mechanical/` must be checked again.
7. **Title blocks** still say "REV.A" / "V0.1" on some sheets (already wrong on rev B).
8. Rev B was never validated under Linux (RGMII data path, delays). Rev C keeps the same
   RGMII circuit, so a rev B test before ordering rev C would remove that risk.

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

Not checked: the HR911130A footprint against a physical part (drawn from the datasheet
drawing and compared with KiCad's `RJ45_Hanrun_HR911105A_Horizontal`).

## 6. Remaining work

1. Your review of sections 3 and 4.
2. PCB: place the remaining parts on the front and route. Rules kept from rev B: 45°
   corners, In1 and In2 both GND, GND pours last, RGMII length-matched including the
   PocketBeagle side. One MDI pair (MDI1, jack pins 4 and 7) straddles another at the
   jack and needs one via pair. This needs KiCad running with the IPC API enabled.
3. DRC, then regenerate `build/` with `tools/make_build.py`.
4. Rev D (later): audio codec with microphone and stereo output.
