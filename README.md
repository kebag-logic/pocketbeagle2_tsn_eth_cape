# PocketBeagle 2 TSN Ethernet cape

TSN Ethernet cape for the PocketBeagle 2, exposing the TSN features of the AM62x through a
DP83867 gigabit PHY (RGMII), with full IO pass-through headers for stacking additional modules.

## Getting started

```sh
git clone https://github.com/kebag-logic/pocketbeagle2_tsn_eth_cape.git
cd pocketbeagle2_tsn_eth_cape
git submodule update --init     # pulls kebag_logic_kicad_library
```

Open `pocketbeagle2_ethernet_cap.kicad_pro` with KiCad ≥ 9. All symbols/footprints
resolve project-locally through `sym-lib-table` / `fp-lib-table` into the
[kebag_logic_kicad_library](https://github.com/kebag-logic/kebag_logic_kicad_library)
submodule — no global library setup needed.

## Schematic structure

```
pocketbeagle2_ethernet_cap.kicad_sch   root: pure block diagram (sheet symbols only)
├── io.kicad_sch                       U1 PocketBeagle 2 + J2/J3 IO pass-through headers
├── network.kicad_sch                  network domain top
│   ├── phy.kicad_sch                  U2 DP83867 PHY, straps, decoupling, LED resistors
│   ├── rj45_connector_port0.kicad_sch J1 RJ45 magjack (integrated magnetics and LEDs)
│   └── oscillator.kicad_sch           X1 25 MHz crystal + load capacitors
├── ldo_2v5.kicad_sch                  U4 TLV73325 -> VDD_2V5
└── ldo_1v1.kicad_sch                  U3 TLV73311 -> VDD_1V1
```

The design is fully hierarchical (shish-lan house style): **no global labels**. `GND`
is distributed via `power:GND` symbols; every other inter-sheet net crosses through
**hierarchical sheet-pin ports**, so signal flow is traceable through the hierarchy.
The root is a block diagram: `io` sources the RGMII/MDIO/reset/interrupt signals and
`VDD_3V3`, `network` consumes them, and the `ldo_*` sheets feed `VDD_2V5`/`VDD_1V1`.
Inside `io`, the PocketBeagle IOs fan out to the stacking headers as sheet-local nets;
only the 17 signals the cape uses leave the sheet as ports.

## Documentation

- [documentation/connections.md](documentation/connections.md) — RGMII, MDI, MDIO,
  clocking, straps, audio, power tree, and the rev A → current net rename map
- [documentation/naming_convention.md](documentation/naming_convention.md) — mandatory
  signal naming rules
- [documentation/review_checklist.md](documentation/review_checklist.md) — everything
  awaiting user review after the restructure
- [documentation/library_additions.md](documentation/library_additions.md) — every
  part added to the KL library for this design (review checkpoint)
- [documentation/revc_respin.md](documentation/revc_respin.md) — rev C cost-down: cost
  table, changes against rev B, decisions and open questions awaiting review
- [documentation/U2-DP83867CRRGZR_pin_out.md](documentation/U2-DP83867CRRGZR_pin_out.md)
  (rev C, VQFN-48) and
  [documentation/U2-DP83867IRPAPR_pin_out.md](documentation/U2-DP83867IRPAPR_pin_out.md)
  (rev B, HTQFP-64)
- [documentation/current_consumption.md](documentation/current_consumption.md)

## Board state

**Rev C** (not ordered yet) is a cost-down respin: target below $15 per unit at
10 units, against about $32 for rev B. DP83867CRRGZR (QFN-48), HanRun HR911130A magjack whose two LEDs
are driven by the PHY, 25 MHz crystal, JLCPCB basic passives. **Schematic and PCB are done** (ERC clean; the only
DRC error is VOUT, left open on purpose). All SMD parts, the RJ45 and the test pads are on the front; the headers are on the
back, so the PocketBeagle 2 plugs in from behind. The four MDI pairs are 15.57 mm each, on the front, without vias; the RGMII
groups are matched including the PocketBeagle 2 side. Details and the points awaiting review:
[documentation/revc_respin.md](documentation/revc_respin.md).

**Rev B** (branch `revb-respin`) is manufactured and assembled by JLCPCB. All SMD parts are on the
top side; the RJ45 magjack J1 (TE 5-2301994-7, pin 1 left unsoldered) is hand-soldered on the bottom
and runs through the DP83867 RJ45 mirror mode. RGMII lengths are matched including the PocketBeagle 2
module side. Design and order details: [documentation/handover_revb_respin.md](documentation/handover_revb_respin.md).

Bring-up status (2026-10-07):

| Step | Result |
|------|--------|
| Visual inspection, rail-to-GND shorts | OK |
| Bench 3.3 V on P1.14, cape alone: VDD_2V5 / VDD_1V1 | OK |
| PocketBeagle 2 on USB-C, no SD card: rails | OK |
| Ethernet link LED on cable plug/unplug (PHY out of reset, auto-negotiation) | OK |
| Link speed on the switch side: 1000 Mb/s (all 4 pairs and mirror mode work) | OK |
| In use, extensively tested (reported 2026-12-17) | OK |

### Software

A Linux image for the PocketBeagle 2 with this cape is built from the
[ti-am62xx-tsn-bsp](https://github.com/kebag-logic/ti-am62xx-tsn-bsp/). The device tree needs the PHY at `reg = <0>` and
`phy-mode = "rgmii-rxid"` (start with a 1.75 ns RX delay); see section 2.4 of the handover.

### Manufacturing files

One folder per revision, see [build/README.md](build/README.md):

| Revision | Folder | State |
|---|---|---|
| Rev B | [build/rev.B/](build/rev.B/README.md) | ordered and built, files unchanged since the order |
| Rev C | [build/rev.C/](build/rev.C/README.md) | ready for review, not ordered |
| Rev D | [build/rev.D/](build/rev.D/README.md) | prototype files, not ordered |

`python tools/make_build.py` rebuilds the rev D folder on this branch; `python tools/make_pictures.py revC <date>` makes the rev C pictures.

### Ordering rev C at JLCPCB: what to select

Names on the order form can differ slightly. Leave everything not listed at its default.

**1. PCB.** Upload `build/rev.C/fabrication/pocketbeagle2_ethernet_cap_gerber.zip`.

| Option | Select |
|---|---|
| Base material / layers | FR-4, **4 layers** |
| Dimensions | 35.3 × 55.3 mm (read from the Gerbers) |
| PCB quantity | 10 |
| Delivery format | Single PCB |
| PCB thickness | **1.6 mm** |
| PCB color / silkscreen | Green / white |
| Surface finish | **ENIG** (flat pads for the 0.5 mm pitch PHY) |
| Outer / inner copper | 1 oz / 0.5 oz |
| Impedance control | **Yes**, stackup **JLC04161H-3313** |
| Via covering | Tented |
| Min via hole size / diameter | **0.2 mm / 0.45 mm** |
| Castellated holes, gold fingers, edge plating | No |
| Electrical test | Flying probe, fully tested |
| Mark on PCB | Remove mark |
| Confirm production file | **Yes** |

PCB remark to paste:

> Impedance control, F.Cu and B.Cu, reference planes In1/In2 (GND): 0.15 mm tracks = 50 ohm single-ended.
> F.Cu only: 0.13 mm tracks with 0.2 mm gap = 100 ohm differential. Please adjust the track widths to your stackup and send the production file for approval.

**2. Assembly (PCBA).** Upload `*_bom_jlcpcb.csv` and `*_cpl_jlcpcb.csv` from `build/rev.C/assembly/`.

| Option | Select |
|---|---|
| PCBA type | **Economic** |
| Assembly side | **Top side** |
| PCBA quantity | 10 |
| Tooling holes | Added by JLCPCB |
| Confirm parts placement | **Yes** |
| J1 (RJ45 jack, C54408) | in the files, JLCPCB solders it on the front |
| J2, J3 (headers, C41376109) | not in the files: buy them separately and solder them by hand on the back |

- **Why not let JLC solder the headers?** They are on the back, which makes the order double-sided. That needs Standard assembly: about
  $5.60 more per board, plus a panel, because Standard takes nothing smaller than 70 × 70 mm.
- **If the form refuses Economic together with the 3313 stackup**, ask JLCPCB. Economic allows "standard" stackups only, and their
  pages don't say whether 3313 counts. Don't switch to another stackup: the impedances would be wrong.

**3. Before paying**

- In the placement preview, pin 1 (the dot) of **U2** must be at the bottom left, next to C7. Then check X1, U3 and U4: the dot
  belongs at the small triangle.
- In the same preview, check that **J1** has its plug opening over the board edge, away from U2. It sticks out 4.6 mm past the edge;
  if JLCPCB objects, set it to "do not place" and solder it by hand, before the headers.
- Check that U2 (DP83867CRRGZR, C544766) and J1 (HR911130A, C54408) are in stock for all 10 boards.
- In the production file, check that the board outline, the holes and the 0.13 mm pairs between U2 and J1 are still there.

### Rev C pictures

3D views (the jack is a simplified model) and routing, front copper left, back copper right, both seen from the front:

![Rev C 3D angled](res/images/pocketbeagle2_revC_20261217_front_angled_PCB.png)
![Rev C 3D side](res/images/pocketbeagle2_revC_20261217_side_PCB.png)
![Rev C 3D front](res/images/pocketbeagle2_revC_20261217_front_PCB.png)
![Rev C 3D back, PocketBeagle 2](res/images/pocketbeagle2_revC_20261217_back_PCB.png)
![Rev C routing](res/images/pocketbeagle2_revC_20261217_route_PCB.png)

### Rev B pictures

Assembled board on the PocketBeagle 2:

![Rev B assembled, side](res/images/pocketbeagle2_revB_20261007_real_00.jpg)
![Rev B assembled, RJ45 side](res/images/pocketbeagle2_revB_20261007_real_01.jpg)
![Rev B assembled, PocketBeagle 2 on top](res/images/pocketbeagle2_revB_20261007_real_02.jpg)

Layout and 3D views:

![Rev B routing](res/images/pocketbeagle2_revB_20261007_route_PCB.png)
![Rev B 3D front](res/images/pocketbeagle2_revB_20261007_font_angled_PCB.png)
![Rev B 3D side](res/images/pocketbeagle2_revB_20261007_side_PCB.png)
![Rev B 3D bottom](res/images/pocketbeagle2_revB_20261007_bot_PCB.png)

### Rev A

The **rev A** routed board is preserved at git tag `revA-routed` (flight-time matching on the RGMII was
still open there).

![PCB layout](res/images/pocketbeagle2_revA_241205_PCB.png)
![3D front](res/images/pocketbeagle2_revA_241205.png)
![3D back](res/images/pocketbeagle2_revA_241205_back.png)
