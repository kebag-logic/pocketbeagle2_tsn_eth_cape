# Cost of building our own PocketBeagle 2 equivalent (small run)

Date of all prices: 2026-12-21. Tags: **[S]** = read from a source today, **[E]** = my estimate, **[U]** = seen but could not verify.

## Verdict

Building does not pay at 10, 20 or 100 units. A self-built PB2 equivalent costs about **$169 / $139 / $110 per unit at 10 / 20 / 100**, against **$39.53** to buy one from DigiKey US today (10,271 in stock) [S]. There is no break-even quantity in this range: the DDR4 chip alone ($45–54 at DigiKey) now costs more than a finished PB2, and the SoC alone costs $29–41. On top of the per-unit cost there is roughly $1,000–20,000 of one-time work, because the design files are Cadence Allegro/OrCAD with no Gerbers and the board is 10-layer HDI.

## (a) Per-unit cost, PB2 equivalent without eMMC

| Qty | Parts | Bare PCB | Assembly | **Most likely** | Low | High |
|---|---|---|---|---|---|---|
| 10 | $101 | $45 | $23 | **$169** | $139 | $202 |
| 20 | $100 | $26 | $13 | **$139** | $115 | $164 |
| 100 | $93 | $11 | $5.4 | **$110** | $62 | $121 |

- Parts are priced from distributor price breaks [S] plus a lumped estimate for passives and connectors [E].
- Bare PCB is entirely [E]: JLCPCB publishes no HDI price and quotes only after engineering review.
- Assembly is JLCPCB's published Standard PCBA fee table [S] applied to my joint and BOM-line counts from the board file.
- Not included: shipping (about $30–60 per order [E]), import VAT (about 20 %, country dependent, and it applies equally to bought PB2s), spare BGAs for yield loss, and the one-time costs in section (d).
- The low case at 100 needs two things I could not confirm: the SoC at LCSC's price ($20.34, stock is 0 today [S]) and the DDR4 at a Future Electronics tray price ($11.64, MOQ 209 [U]).

How the parts figure is built (per board):

| Block | 10 | 20 | 100 | Basis |
|---|---|---|---|---|
| SoC AM6254 | $33.16 | $33.16 | $31.28 | DigiKey 10+ and 25+ breaks [S] |
| DDR4 4 Gbit | $49.59 | $49.59 | $46.47 | DigiKey 10+ and 60+ breaks [S] |
| PMIC | $3.77 | $3.60 | $3.15 | DigiKey breaks [S] |
| Everything else (about 63 lines) | $14.8 | $14.0 | $12.3 | itemised below, partly [E] |

How the assembly figure is built (JLCPCB Standard, double-sided) [S for fees, E for counts]:

- Fixed per order: setup $51.12, stencils $16.42, fixtures $16.42 (under 30 pcs) or $41.04 (100–199 pcs), feeder loading $1.53 × about 65 part types ≈ $101, hand-solder labour $3.58, placement check $0.45. Total about $189 (10 or 20 pcs) or $214 (100 pcs).
- Per board: about 1,440 joints × $0.0016 = $2.30; X-ray $1.64 (1–10 pcs), $0.82 (11–50), $0.49 (51–200); single-board surcharge $0.48 on bulk orders.
- I read the X-ray fee as per board. If JLCPCB charges it per BGA component, add $1–3 per board.

## (b) Top BOM lines

| # | Part | Qty | Source | Unit price | Stock |
|---|---|---|---|---|---|
| 1 | Kingston D2516AN9EXGXN-TU, DDR4 4 Gbit x16, 96-FBGA | 1 | DigiKey | $53.68 @1, $49.59 @10, $47.67 @30, $46.47 @60, $45.30 @120 [S] | 212, constrained, no backorders, purchase limit [S] |
| 2 | TI AM6254ATCGGAALW (orderable equivalent) | 1 | DigiKey | $40.67 @1, $33.16 @10, $31.28 @25, $29.01 @119 [S] | 1,160, lead time 26 weeks [S] |
| 2b | same part | | LCSC C6120421 | $21.56 @1, $20.34 @30 [S] | 0 [S] |
| 2c | TI AM6254ATCGHIALWR (the part the PCN names for rev A1) | | DigiKey | $28.52 @1,000, reel only [S] | not stocked, 26 weeks [S] |
| 2d | same part | | Mouser; JLCPCB parts C38719810 | $35.27 @1 [U]; $36.74 [S, mirror] | 136 [U]; 3 [S, mirror] |
| 3 | TI TPS6521903RHBR PMIC | 1 | DigiKey | $4.95 @1, $3.77 @10, $3.47 @25, $3.15 @100 [S] | 0; 3,000 due 2027-05-06 [S]. Mouser about 2,091 at $2.82 [U] |
| 4 | TI LM73100RPWR ideal diode | 3 | DigiKey; JLCPCB C3210761 | $0.896 @10, $0.810 @25, $0.716 @100 [S]; $1.11 [S, mirror] | 35,528; 11,264 |
| 5 | TI TPD1E1B04DPYR ESD diode | 11 | DigiKey | $0.293 @10, $0.185 @100, $0.138 @500 [S] | 243,208 |
| 6 | TI MSPM0L1105TRGER MCU | 1 | DigiKey; JLCPCB C19189328 | $1.139 @10, $0.969 @50, $0.917 @100 [S]; $1.16 [S, mirror] | 1,034; 367 |
| 7 | 2x18 female header, SMD with pegs | 2 | none found | about $0.45 each [E] | not checked |
| 8 | TI BQ21040DBVR charger | 1 | DigiKey | $0.858 @10, $0.684 @100 [S] | 10,514 |
| 9 | TI SN74LVC2G241YZPR buffer | 1 | JLCPCB C2879466 | $0.81 [S, mirror] | 3,000 |
| 10 | TI TVS0500DRVR | 1 | DigiKey | $0.688 @10, $0.449 @100 [S] | 50,138 |
| 11 | TI TLV62595DMQR 3.3 V buck | 1 | DigiKey | $0.679 @10, $0.538 @100 [S] | 2,500 |

Remaining lines:

- Read from the JLCPCB parts mirror [S]: TPS22918DBVR $0.35 (C131941, 7,075); SN74LV1T125DBVR $0.16 (C473338, 72,632); SKRPABE010 button $0.076 × 2 (C115360, 36,198); JST SM03B-SRSS-TB $0.19 (C160403, 32,023); BLM15PD121SN1D bead $0.011 × 12 (C76891).
- My estimates [E]: 25 MHz and 32.768 kHz crystals $0.45 together; USB-C 16-pin $0.25; microSD socket $0.25; four 0.47 µH inductors $0.32; common-mode choke $0.20; six LEDs, ten diodes and two P-FETs $0.32 together.
- Passives, lumped [E]: 180 capacitors and 109 resistors, 216 of them 0201, about $2.2 per board at 10–20 and $1.6 at 100.

Sourcing notes:

- "Mirror" means jlcsearch.tscircuit.com, a public copy of the JLCPCB parts list that can lag the live site.
- The SoC, DDR4 and PMIC are not available in quantity from JLCPCB's own stock, so they need JLCPCB global sourcing (pre-order, 2–3 weeks [E]) or consignment.
- I could not search LCSC for the DDR4, the PMIC or a cheaper DDR4 substitute: the LCSC site does not render for a fetch, and my attempt to query its search endpoint directly was blocked by the permission system. Cheaper DDR4 sources are therefore unverified.
- The two SoC part numbers differ in feature and temperature letters. I did not check TI's nomenclature table; the schematic history says the "H" variant was chosen because it has PRU.
- There is no ID EEPROM on the board. The schematic history says "Replace EEPROM and ADC with MSPM0", so the MSPM0 emulates it.

## (c) PCB technology found in the design files

The design files were read from a temporary clone of the PocketBeagle 2 design files (commit be5f0a4, 2025-06-26); the clone was not kept.

| Fact | Value | Where |
|---|---|---|
| File formats | Cadence Allegro `.brd` and OrCAD `.DSN` only; no Gerbers, ODB++ or pick-and-place | `design/` |
| Revision | Board "Rev A" dated 2024-12-05; schematic v1.0 dated 2024-12-20 | `design/pocketbeagle2 revA_241205.brd`, `pocketbeagle2_sch.pdf`, `design/POCKETBEAGLE2 V10_241220.DSN` |
| Rev A1 | Not a separate file set. The PCN of 2025-02-26 changes only the SoC, AM6232ASCGHAALWR to AM6254ATCGHIALWR, so I infer A1 is the same PCB | `docs/pcn/PCN_PocketBeagle_2_20250226.pdf` |
| Size | 55 × 35 mm | `design/pocketbeagle2 revA_dimension.pdf`, board outline |
| Layers | 10 copper: TOP, LYR2_GND, LYR3, LAY4_G, LAY5_PWR1, LAY6_PWR2, LYR7, LAY8, LYR9_GND, BOTTOM | `.brd` layer table |
| Via technology | HDI 1+8+1. Four drill charts: TOP–LYR2 (laser microvia), LYR2–LYR9 (buried), LYR9–BOTTOM (laser microvia), TOP–BOTTOM (through) | `.brd` drill-chart text |
| Via sizes | 931 vias at 16 mil pad / 8 mil drill (0.406 / 0.203 mm); 215 vias at 10 mil pad / 4 mil hole (0.254 / 0.102 mm) | `.brd` |
| Via-in-pad | Yes, widely: about 150 of the 16/8 vias and about 50 microvias sit inside same-net SMD pads | my geometric test on the converted board |
| Track width | Most routing 3.2–4 mil; minimum 3.0 mil (two segments). Routing mainly on LYR3 and LAY8, plus both outer layers | `.brd` |
| Impedance | Controlled: 40 and 50 Ω single-ended, 80, 90 and 100 Ω differential, ±10 % | `.brd` fab-note text |
| BGAs | SoC 425 balls at 0.5 mm pitch with 0.254 mm pads; DDR4 96 balls at 0.8 mm; optional eMMC 153 balls at 0.5 mm | `.brd` |
| Placement | Double-sided. SoC, DDR4, PMIC, MCU and USB-C on the bottom; headers and microSD on top. 386 footprints, 1,644 pads | `.brd` |
| BOM | 66 lines, 358 placements. It is the older V07 list (AM6232, Samsung DDR4, MSPM0L1306); no rev A BOM is published | `design/old/POCKETBEAGLE2 V07 ebom.csv` |

Not verified: board thickness and surface finish. The fab-note text contains "1.6mm+/-10%" and stale 8-layer and 10-layer stack tables side by side, so I could not tell which applies. Minimum spacing was not measured.

How I read the board: KiCad 10's Allegro importer. The converted file was temporary and was not kept. The import flattens every via to top–bottom, so the converted file is good for inspection only, not for fabrication.

Can JLCPCB build it? On paper yes [S]: its HDI service covers 4–24 layers, up to third order, 0.1 mm laser vias, buried vias from 0.15 mm, 3/3 mil track and space, ±10 % impedance, minimum order 3 pieces, and assembly on HDI boards. The 10 mil pad on a 4 mil laser via is exactly at JLCPCB's minimum (via + 0.15 mm). No re-layout is needed for capability reasons.

Bare PCB price [E], anchored on JLCPCB's ordinary 10-layer price of about $137 for 5 pieces (2022 figure) and a 2–3× HDI multiplier:

| Qty | Order total | Per board |
|---|---|---|
| 5 | $300–500 | $60–100 |
| 10 | $350–550 | $35–55 |
| 20 | $400–650 | $20–32 |
| 100 | $800–1,400 | $8–14 |

## (d) One-time costs and risks (not in the per-unit figures)

- **Fabrication outputs: $200–600 or $6,000–20,000 [E].** Someone with an Allegro licence must export Gerbers, drill files and placement data (the cheap route), or the board is re-laid out in KiCad, which for a 10-layer HDI DDR4 design is 3–6 engineer-weeks.
- **First-article risk [E].** The layout is proven, so design risk is low. The risk is in HDI registration, soldering a 0.5 mm 425-ball BGA with 0201 parts on both sides, and errors in exported files. Expect 1–3 dead boards in the first 10, and about a one-in-three chance that the first batch needs a respin if the outputs come from a conversion and not from native Allegro.
- **Cost of a failed batch of 10: about $1,500 [E]**, because the BGA parts (about $85 per board) cannot be recovered.
- **Bring-up: 3–10 days [E].** The DDR4 configuration is published (`sysconfig/ddr4-1600MTs_beagleplay_pocketbeagle_2.dtsi`, `sysconfig/pocketbeagle-2.syscfg`). The MSPM0L1105 must be flashed with firmware that emulates the board-ID EEPROM and the ADC; that firmware and the ID contents are not in this repo, and I did not confirm they are published elsewhere.
- **Test: 1–2 days [E]** for a boot and I/O test, plus a programming step for the MSPM0.
- **Supply.** SoC and PMIC lead time is 26 weeks at DigiKey; the PMIC is out of stock there until May 2027; the DDR4 is on allocation [S].
- **Licence.** The design is CC-BY-SA 4.0, so a derivative must be shared alike with attribution [S]. The BeagleBoard and PocketBeagle names cannot be used on a copy.

## (e) Buy versus build

| Qty | Buy (DigiKey US, $39.53 each, single price tier) [S] | Build, most likely |
|---|---|---|
| 1 | $39.53 | not sensible |
| 10 | $395 | $1,690 |
| 20 | $791 | $2,780 |
| 100 | $3,953 | $11,000 |

- DigiKey US: $39.53, 10,271 in stock, no volume breaks listed [S].
- Mouser: $51.87 with 2,050 in stock on a regional page [U]; the Mouser site did not answer a direct fetch.
- Seeed's own product page returned 404, so I have no Seeed price.
- The launch price was about $27–29 [U], so retail has risen about 40 %.
- Buying is 2.8–4.3 times cheaper per unit. PB2 retail is below what the SoC plus DDR4 cost us at distribution, because Seeed buys on volume contracts.

## (g) Combined board (PB2 circuit plus PHY and jack, no headers)

All figures here are [E].

- Removed: four 2x18 headers (about $1.70), the separate cape PCB ($1.40) and the cape's own assembly order.
- Added to the HDI board: RTL8211F, jack, crystal and passives (about $3.6), about 200 joints and 10 feeder loads, and about 45 % more HDI board area (about $3–4 per board at 100, more at small quantity).
- Net: the combined board costs about $5–7 more than the PB2 equivalent alone, against $8–9 for a separate cape. That saves about **$2–4 per unit**, and the stack gets about 10 mm lower.
- It needs a real re-layout of the HDI board ($5,000–15,000), because the Allegro layout cannot be reused as it is.
- Combined board: about $115–175 per unit. Bought PB2 plus our cape: about $48.

## (f) URLs used

- https://openbeagle.org/pocketbeagle/pocketbeagle-2 (cloned)
- https://www.digikey.com/en/products/detail/beagleboard/102110780/25927193
- https://www.digikey.com/en/products/detail/kingston-technology/D2516AN9EXGXN-TU/25666381
- https://www.digikey.com/en/products/detail/texas-instruments/AM6254ATCGGAALW/17748322
- https://www.digikey.com/en/products/result?keywords=AM6254ATCGHIALWR
- https://www.digikey.com/en/products/detail/texas-instruments/TPS6521903RHBR/18724271
- https://www.digikey.com/en/products/result?keywords=MSPM0L1105TRGER
- https://www.digikey.com/en/products/result?keywords=TLV62595DMQR
- https://www.digikey.com/en/products/result?keywords=LM73100RPWR
- https://www.digikey.com/en/products/result?keywords=BQ21040DBVR
- https://www.digikey.com/en/products/result?keywords=TPD1E1B04DPYR
- https://www.digikey.com/en/products/result?keywords=TVS0500DRVR
- https://www.digikey.com/en/products/result?keywords=MT40A256M16TB-062E (Micron alternative: obsolete)
- https://jlcpcb.com/pcb-fabrication/hdi-pcb
- https://jlcpcb.com/help/article/hdi-pcb-capabilities-faq
- https://jlcpcb.com/help/article/pcb-assembly-price
- https://jlcpcb.com/news/hdi-pcb-manufacturing-services (search snippet only)
- https://jlcsearch.tscircuit.com/api/search (JLCPCB parts mirror)
- https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=C6120421 (LCSC product data for the SoC)
- https://www.ti.com/product/AM625/part-details/AM6254ATCGHIALWR (package and status only; price needs a login)
- https://www.futureelectronics.com/p/semiconductors--memory--RAM--dram--component-dram/d2516an9exgxn-tu-kingston-6208460 (403; search snippet only)
- https://www.mouser.in/newsroom/publicrelations-beagleboard-pocketbeagle2-2025final/ and Mouser regional listings (search snippets only)
- https://forum.beagleboard.org/t/stock-alert-pocketbeagle-2/40958 (search snippet only)

## (h) Low end, ignoring availability (added 2026-12-21)

Cheapest price listed by a regular distributor for each main part, whether or not it is in stock. Bare PCB at the bottom of its estimated range. Assembly unchanged (published JLCPCB fees).

| Qty | SoC | DDR4 | PMIC | Other parts | Parts | Bare PCB | Assembly | **Total** |
|---|---|---|---|---|---|---|---|---|
| 10 | $21.56 | $12.05 | $2.82 | $14.8 | $51.2 | $35 | $23 | **$109** |
| 20 | $21.56 | $12.05 | $2.82 | $14.0 | $50.4 | $20 | $13 | **$83** |
| 100 | $20.34 | $12.05 | $2.82 | $12.3 | $47.5 | $8 | $5.4 | **$61** |

- SoC: LCSC C6120421, $21.56 @1 and $20.34 @30, stock 0.
- DDR4: LCSC C43963639 (D2516AN9EXGXN-TU), "from $12.05", out of stock; read from a search result, lowest tier, quantity for that tier not seen. A second search showed Future Electronics at $33.58 @209+ (50,160 in stock), not the $11.64 noted above, so $11.64 is not confirmed.
- PMIC: Mouser $2.82, seen in a search snippet only.
- Not used: broker listings (Ampheo $7.51 for the Kingston part; $2-5 for Samsung K4A4G165WF-BCTD on Octopart/Digipart, undated).
- Buying a PocketBeagle 2 is $39.53 (DigiKey US), so even this case is 1.5 to 2.8 times dearer; the parts alone ($48-51) exceed the retail price.
