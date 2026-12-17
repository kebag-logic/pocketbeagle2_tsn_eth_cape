# Build outputs: PocketBeagle 2 Ethernet cape, rev C

Everything needed to fabricate and assemble the board, generated from the committed schematic and PCB with:

```
python tools/make_build.py            # needs kicad-cli (KiCad 10); drawing needs shapely + rsvg-convert
python tools/make_build.py --no-step  # skip the 3D STEP export
```

Regenerate after every design change. Don't edit these files by hand.

```
build/rev.C/
├── fabrication/
│   ├── pocketbeagle2_ethernet_cap_gerber.zip   ← upload this to JLCPCB (PCB order)
│   ├── gerber/                                 Gerber X2 layers + Excellon PTH/NPTH drill + drill maps + job file
│   └── pocketbeagle2_ethernet_cap.ipc          IPC-D-356 netlist (bare-board electrical test)
├── assembly/
│   ├── pocketbeagle2_ethernet_cap_bom_jlcpcb.csv   ← JLCPCB SMT assembly BOM (Comment, Designator, Footprint, LCSC #)
│   ├── pocketbeagle2_ethernet_cap_cpl_jlcpcb.csv   ← JLCPCB pick & place (Designator, Mid X/Y, Layer, Rotation)
│   ├── pocketbeagle2_ethernet_cap_bom_full.csv     every part, with MPN, LCSC, DigiKey, Mouser, assembled yes/no
│   └── pocketbeagle2_ethernet_cap_assembly.pdf     assembly drawing, every reference on its part (vector, zoom in)
└── docs/
    ├── pocketbeagle2_ethernet_cap_schematic.pdf
    ├── pocketbeagle2_ethernet_cap_cape.step        3D of the assembled cape (without the PocketBeagle 2)
    └── pocketbeagle2_ethernet_cap_drc.rpt          DRC report: 1 expected error (VOUT), warnings listed below
```

## PCB order (JLCPCB)

The options to select, step by step: [main README](../../README.md#ordering-rev-c-at-jlcpcb-what-to-select).

- **4 layers, 1.6 mm, JLC04161H-3313 stackup.**
  - Layers: F / 0.1 mm prepreg / In1 GND / core / In2 GND / 0.1 mm prepreg / B.
  - Board size: 35.3 × 55.3 mm, with rounded corners.
- **Order impedance control**, and let JLC adjust the trace widths to their stackup:
  - RGMII: 50 Ω single-ended, drawn at 0.15 mm. Their 3313 calculator gives about 0.17–0.19 mm.
  - MDI: 100 Ω differential, drawn at 0.13 mm width with a 0.2 mm gap.
- Design limits, all within JLC standard capability:
  - Track 0.1 mm, space 0.15 mm.
  - Vias 0.45 mm with a 0.2 mm drill (0.125 mm ring).
  - Copper to edge ≥ 0.5 mm.
  - Legend text 1.0 mm high with a 0.15 mm stroke.
- J1 (the magjack) overhangs the south board edge by about 5 mm, by design.
- The drill file lists every hole once. KiCad repeats the 72 header holes (U1 and J2/J3 share them); `make_build.py` removes the repeats.

## Assembly (JLCPCB)

- **Every SMD part, the RJ45 and the test pads are on the front.** The back has only the headers J2/J3.
- J1 (HanRun HR911130A, C54408) is in the BOM and CPL: JLC solders it on the front. Their part page allows it in Economic assembly.
  If you have to solder it yourself, do it **before** the headers (J3 ends up about 1.2 mm from the shield pin) and don't scrape the
  solder mask at pins 11–13, a track passes there.
- **Not in the JLC BOM/CPL** (all are in `bom_full.csv`):
  - U1: the PocketBeagle 2 plugs onto J2/J3 from behind.
  - J2/J3: HC-PZ254-11.5L-2x18PZ (C41376109), through-hole, soldered by hand **on the back**. Having JLC fit them makes the order
    double-sided, which needs Standard assembly.
  - TP1, TP5–TP8: test pads only.
- Check LCSC stock again before ordering, above all U2 DP83867CRRGZR (C544766).
- **Check rotations in JLC's placement preview.** U2 (VQFN-48), X1 and J1 are new on rev C and their rotation in
  the CPL is not confirmed (J1's is derived from LCSC's footprint: plug opening over the board edge). U3/U4 use the correction that worked on rev B.

## Silkscreen

- 21 references on densely packed parts are hidden for lack of room. Use the assembly drawing for those.

## DRC result (expected)

- 1 error: VOUT is not connected on the cape, because the PocketBeagle 2 joins U1.24/U1.49 internally.
- 72 co-located holes: J2/J3 share the PocketBeagle 2 (U1) holes by design.
- 72 symbol/footprint field mismatches, 3 library mismatches (U1, U2, X1): text fields and library copies, no copper.
- 4 silkscreen notices: J1 legend past the board edge (the overhang) and clipped by solder mask.
