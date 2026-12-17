# PocketBeagle 2 Ethernet Cap

Ethernet cap for the PocketBeagle 2, exposing the TSN features of the AM62x through a
DP83867 gigabit PHY (RGMII), with full IO pass-through headers for stacking additional modules.

## Getting started

```sh
git clone <this repo>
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
only the 17 cap-used signals leave the sheet as ports.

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

**Rev C** (branch `revc-respin`, not ordered yet) is a cost-down respin: target below $15 per unit at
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
| Linux: PHY detected over MDIO, 1000/Full, iperf3, RGMII delay tuning | to do (needs SD card) |

### Software

A Linux image for the PocketBeagle 2 with this cape is built from the
[ti-sitara-am65x-bsp](https://github.com/kebag-logic/ti-sitara-am65x-bsp). The device tree needs the PHY at `reg = <0>` and
`phy-mode = "rgmii-rxid"` (start with a 1.75 ns RX delay); see section 2.4 of the handover.

### Manufacturing files

One folder per revision, see [build/README.md](build/README.md):

| Revision | Folder | State |
|---|---|---|
| Rev B | [build/rev.B/](build/rev.B/README.md) | ordered and built, files unchanged since the order |
| Rev C | [build/rev.C/](build/rev.C/README.md) | ready for review, not ordered |

`python tools/make_build.py` rebuilds the rev C folder, `python tools/make_pictures.py revC <date>` its pictures.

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
