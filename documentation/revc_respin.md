# Rev C respin — cost-down (review checkpoint)

Branch `revc-respin`, started 2026-12-17. Goal set by the user: **the finished cap must
cost less than $15 per unit at 10 units.** Rev B costs about $32.

State: **schematic done and verified, PCB not started.** Everything in section 3 is a
decision that needs your review before layout.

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
| Straps | RX_CTRL, LED_0, RX_D7 (R5) | RX_CTRL, LED_0 (the RGZ package has no RX_D7) |
| U4 | TPS7A2025PDBVR | TLV73325PDBVR (same SOT-23-5 pin-out) |
| Test points | TP2 on CLK_OUT, TP4 on the 25 MHz clock | both removed; TP1 and TP5–TP8 stay |
| Passive MPNs | Murata / Vishay | Samsung / UniOhm / FH, same values and packages |

Removed: D1, D2, D3, Q1, Q2, Q3, R5, R28, TP2, TP4, Y1. `C4` is reused as the jack
centre-tap capacitor. 74 components, 21 BOM lines.

Unchanged: `io` sheet, RGMII series resistors R8–R19, MDIO pull-ups, PHY decoupling
(the RGZ package has the same number of supply pins per rail), U3 TLV73311 1.1 V rail,
chassis network R29 ∥ C36.

Pin-out of the new PHY: [U2-DP83867CRRGZR_pin_out.md](U2-DP83867CRRGZR_pin_out.md).

## 3. Decisions to review

You approved the first six on 2026-12-17. The rest are engineering choices made while
drawing; **please confirm or correct each one.**

| # | Decision | Basis |
|---|---|---|
| 1 | PHY DP83867CRRGZR, QFN-48 | your choice; same Linux driver, straps and mirror mode as rev B |
| 2 | Magjack HanRun HR911130A | your choice |
| 3 | Board LEDs D1–D3 and FETs Q1–Q3 removed | your choice |
| 4 | 25 MHz crystal instead of the oscillator | your choice |
| 5 | Jack LEDs driven by the PHY: green = link (LED_0), yellow = activity (LED_2) | your choice |
| 6 | 2.5 V LDO TLV73325PDBVR | your choice |
| 7 | LEDs wired PHY pin → 470R → LED anode, cathode to GND, no FET | datasheet 7.5.2: with a strap in mode 1–3 the LED pin is an active-high driver. About 2.5 mA per LED |
| 8 | Mirror mode kept: LED_0 strap mode 3, R31 5K76 to 3V3, R32 2K49 to GND | the strap sits at about 1.0 V; the green LED (Vf about 2 V) does not conduct there, so it does not disturb the strap |
| 9 | LED_1 not used (no-connect) | the jack has two LEDs only; speed is not displayed |
| 10 | J1 pin 1 (common centre tap) → one 100n (C4) to GND | **deviation from the TI layout note**, which asks for one capacitor per centre tap. The HR911130A joins the four PHY-side centre taps inside the jack, so it cannot be done differently with this part |
| 11 | J1 pin 10 (internal 4 × 75R + 1 nF / 2 kV termination) → CHASSIS, with both shield tabs | CHASSIS is tied to GND through R29 1M ∥ C36 4n7, as in rev B |
| 12 | MDI mapping A↔D, B↔C with P/N swapped, jack still on the bottom side | same idea as rev B; mirror mode and automatic polarity correction undo it inside the PHY |
| 13 | Crystal X322525MOB4SI (12 pF, ±10 ppm) with C14 = C18 = 15 pF | CL = C/2 + Cstray, Cstray about 4.5 pF. No series resistor on XO, no test point |
| 14 | VDDA1P8 pins left open | two-supply mode, as rev B |
| 15 | Other straps left open (mode 1): PHY address 0, RGMII TX and RX internal delay 2.0 ns | the RGZ package has no RX_D7 strap, so R5 was removed. The device tree can override the delays |
| 16 | CLK_OUT left open, TP2 removed | the pin outputs 25 MHz by default and cannot be disabled by strap. Switch it off in the device tree (`ti,clk-output-sel`) |
| 17 | JTAG pins left open | internal pull-ups, as rev B |
| 18 | 1.1 V rail kept (TLV73311) on VDD1P0 | datasheet range 0.95–1.155 V |
| 19 | Passives switched to JLCPCB basic parts by overriding MPN / LCSC on the schematic instances | the library symbols still carry the Murata / Vishay numbers, see [library_additions.md](library_additions.md) |

## 4. Open questions for you

1. **"All components on the same side."** I kept the rev B arrangement: every SMD part
   and both headers on top, only the jack underneath. The jack is 13.5 mm tall and the gap
   under the PocketBeagle is 11 mm, so it does not fit on the top side inside the board
   outline. The alternative is a longer board with the jack on top next to the
   PocketBeagle; that removes mirror mode and changes the MDI wiring. **I need your
   choice before placement.**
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
| Netlist: MDI | MDI0 → J1.9/8, MDI1 → J1.6/5, MDI2 → J1.7/4, MDI3 → J1.3/2 |
| Netlist: crystal, LEDs, chassis, centre tap, straps | as described in section 3 |
| New footprints and symbols load in `kicad-cli` | yes |

Not checked: the HR911130A footprint against a physical part (drawn from the datasheet
drawing and compared with KiCad's `RJ45_Hanrun_HR911105A_Horizontal`).

## 6. Remaining work

1. Your review of sections 3 and 4.
2. PCB: update from the schematic, place the QFN-48, jack and crystal, route. Rules kept
   from rev B: 45° corners, In1 and In2 both GND, GND pours last, RGMII length-matched
   including the PocketBeagle side. One MDI pair (PHY port C, jack pins 7 and 4) crosses
   another at the jack and needs vias. This needs KiCad running with the IPC API enabled.
3. DRC, then regenerate `build/` with `tools/make_build.py`.
4. Rev D (later): audio codec with microphone and stereo output.
