# Enclosure: "bosphorus bridge", for the PB2 Ethernet cape

| Path | What |
|---|---|
| `cad/revc/`, `cad/revd/` | Both parts together as STEP, and the print files: `stl/` has the FDM fits, `stl_sls/` the nylon (SLS/MJF) fits. Rev C also has the fan variant (`*_fan`) |
| `renders/` | Pictures of both boxes |
| `tools/` | `enclosure_c.py` and `enclosure_d.py` (model, fit check, export), `render_c.py` and `render_d.py` (Blender), `wall_check.py` (thinnest walls of an STL) |
| `proposals/revd/` | Source of the rev D design page, with the notes on getting it printed in Poland |

## Rev D: the dark bezel (chosen 2026-12-24)

The rev D board is 17.5 mm longer than rev C, and everything is on the PocketBeagle side: the cape is at the bottom, and the jack sits in front of the PocketBeagle. The stack is 19 mm tall instead of 31, so the rev C sleeve does not fit. The rev D box is the **"dark bezel"**. It keeps the rev C look and parts, but opens at the front:

- **2 printed parts and 2 screws.** A one-piece white **sleeve**, closed at the rear, and a dark **bezel** in the front opening. The screws are countersunk M2.5 × 8, fitted from underneath at (±13.8, −46.4).
- **Assembly.** Slide the board stack in from the front, USB-C first. The cape's long edges run in a slot in both side walls; the slot mouths have a 0.8 mm lead-in. The stack stops when the cape meets the rear wall. Push the bezel in around the jack and drive the two screws.
- **Why the front.** The cape lies 2.3 mm above the floor, so there is no room for a screw under it. The cape's rounded front corners leave two free corners beside the jack. The bezel has a cheek in each, and the screws go there, with about 6 mm of thread.
- **Front.** The jack face sits flush in the bezel window, and its own LEDs show link and activity. The bezel sits flush in the sleeve with a 0.25 mm joint (SLS) round it.
- **Top.** The front is too low for the name, so "bosphorus / bridge" and the raised dot (paint it orange) are on top, over the jack. Behind them are the Rams dot grille and the two flexure buttons, as on rev C, and the LED slot and one LED window (see **LEDs** below).
  - The grille has 20 rows, two more than rev C. The two front rows are over the gap between the jack and the PocketBeagle, where the PHY is.
- **Sides:** one row of 20 vent slots per side (z 4.9…11.7), level with the gap between the boards. There is no layer under the cape any more.
- **Rear:** the USB-C opening and its surround are part of the sleeve, so the back has no joint. The receptacle is 1.5 mm (FDM) or 1.7 mm (SLS) inside the rear face. The opening has a 0.9 mm 45° lead-in.
  - Under it are seven vent slits in the style of the side ones (1.3 mm wide, z 3.0…8.5, about 50 mm²). The band between them and the USB-C opening stays solid for a microSD slot later.
- **Underneath:** "kebag logic", engraved.

| | |
|---|---|
| Closed size | 39.0 × 79.5 × 25.7 mm (FDM fits), 39.3 × 79.7 × 25.7 (SLS) |
| Colours | Two-tone, as rev C: warm-white sleeve, dark grey bezel |
| Material | sleeve 16.1 cm³ + bezel 2.8 cm³ ≈ 19.0 g of PA12. At the rev C rate of $0.275/g that is about **$5.23/unit**; get a quote |
| Walls | 1.6 mm (2.0 at the rear). `tools/wall_check.py` on the SLS files: bezel at least 1.53 mm; sleeve 0.8 mm at the LED window and round the LED slot, 1.0 mm at the button arms and between grille holes, and less only inside the 0.5 mm deep engraved lettering |
| Hardware | 2 × M2.5 × 8 countersunk (DIN 965), self-tapping in PA12/PETG; 4 optional bumpons; optional: 4 × 6.5 mm of 1 mm plastic optical fibre (PMMA) for the LED slot |

**Fit check** (`tools/enclosure_d.py` against the rev D KiCad STEP with the PocketBeagle on it, 1596 solids): 0 interferences. An insertion sweep moves the stack 2 to 82 mm out of the front and finds 0 collisions.

| Gap | FDM | SLS |
|---|---|---|
| Cape in its slot | 0.15 | 0.30 |
| Cape to the rear wall and to the bezel cheeks | 0.15 | 0.30 |
| PocketBeagle to the sleeve | 0.30 | 0.45 |
| Jack to the bezel window | 0.30 | 0.45 |
| Button nubs to switches | 0.25 | 0.40 |
| Max-size USB-C overmold, sideways | 0.40 | 0.45 |
| LED slot guide (and the fibre ends) above the user LEDs | 0.75 | 0.75 |

**Print**

- **SLS/MJF:** any orientation. Files: `cad/revd/stl_sls/sleeve.stl` and `bezel.stl`.
- **FDM:** `cad/revd/stl/`. The sleeve is exported standing on its closed rear wall, open end up, so the walls, ribs and slots are vertical. The bezel lies on its front face. This has not been run through a slicer.
- Flexure buttons need PA12 or PETG, not brittle resin. The sleeve must be white for the LED window: in nylon that means SLS PA12 (PA2200), which is white as printed. MJF PA12 is grey as printed, so it suits only the bezel.
- `cad/revd/enclosure_d[_sls].step` is both parts together, in the board frame.

**LEDs** (2026-12-25)

- **The four user LEDs** are 0402s in a row, 0.91 mm apart and 7.25 mm under the top surface. Four holes would need 0.4 mm webs, and no printed wall fits between the LEDs, so they share one open slot, 1.2 × 4.2 mm (SLS), beside the buttons.
  - Four pieces of 1 mm plastic optical fibre (PMMA, bare), each 6.5 mm long, stand side by side in the slot, one over each LED. Each carries its LED's light to the surface: four dots, 1 mm apart, seen from any side.
  - Fit them before the boards go in: push each one in from the top until it is flush with the top surface (press with something flat), then fix it with a drop of glue. The slot is 0.1 mm wider than the fibres all round (SLS), so they are loose without glue.
  - The fibre ends then stop 0.75 mm above the LEDs, level with the printed guide under the ceiling. In the model each fibre is within 0.13 mm of its LED sideways.
  - Estimate, not tested: a lit LED also puts about a sixth of its light into the fibre next to it, so the neighbours glow faintly.
  - Without fibres the slot is a peephole: the LEDs show only from straight above, within about 5°.
- **The other two LEDs**, right of the USB-C, keep the rev C dead-front window: a 0.8 mm skin that glows. Its brightness is untested.
- **FDM:** the guide has no wall in front of the slot (it would print as an unsupported roof), so glue the fibres to the rear face of the slot.

**Two button fixes compared with rev C.** `enclosure_c.py` builds the button arms the same way, so check rev C for both:
- The pocket that thins each arm ran under the rounded top edge and left 0.73 mm at the arm's root. It now follows the edge, and the arm is 1.0 mm all the way.
- FDM only: the pocket overlapped the well round the flush cap and left a 0.3 mm neck between the arm and the pad. It now stops 0.2 mm before the well.

**Airflow** (estimate, not measured). It is weak, about as on rev C; most heat leaves through the walls.
- The PHY is now in the open gap between the jack and the headers, which reaches both side walls. The two regulators are gone.
- 14 of the 20 slots per side face the header plastic, 2.8 mm behind the wall. Only the front 6 per side open into free space, about 100 mm² in total.
- The two header rows make a channel between the boards, about 20 mm wide, 11 mm tall and 46 mm long, with the PHY at its front end. In the board model nothing on the cape stands in it; only the microSD socket hangs into it. The seven rear slits open its rear end, so air has a way through: in at the front side slots, past the PHY, out at the back.
- Those openings are at the same height, so without a fan the gain is small: a few degrees at best around the PHY, nothing for the processor.
- The slots and the grille are only about 13 mm apart in height, so little air moves without a fan.
- The box has about 93 cm² of surface off the table, against about 100 cm² on rev C.
- Heatsink (not modelled): nothing has to slide under the button nubs, so it is not held to rev C's 11 × 11 mm. The height limit is the same: 5.2 mm between the processor and the ceiling, so about 4 mm plus tape.
- Measure before deciding on a heatsink or a fan: `iperf3` plus `stress-ng`, then read `/sys/class/thermal/thermal_zone*/temp`.

**Not done**

- **microSD slot.** To change the card, the boards come out of the front. A slot in the rear wall would avoid that, but the card's position is not in the 3D model: measure it on a real board first.
- **Fan variant.** Not modelled for rev D. The USB-C connector would have to pass under the fan, so expect about 4 mm more height.
- **Jack.** The HR911130A in the model is a simplified shape made from its drawing.

**To check on the first unit:** the header stack height, how the cape slides along 73 mm of slot, how bright the LED window glows, whether the four fibre dots can be told apart, and the RJ45 latch in the flush window.

**Measure the header stack before the first insertion.** In the model the PocketBeagle's top face is 14.1 mm above the cape's underside. The button nubs have 0.4 mm of room and the LED slot guide 0.75 mm. If the PocketBeagle sits more than 0.7 mm higher, the guide hits the four LEDs in the last 2 mm of travel.

**History.** Three layouts were modelled, and the owner chose this one (then called D2) on 2026-12-24. The other two were removed on 2026-12-25 at the owner's request: D1 "long sleeve" (rev C stretched, with a dark rear cap) and D3 "plinth" (a white shell on a dark base).

Design page (private, on claude.ai): https://claude.ai/artifact/8iv9wXfKrnPwUF762FZbnE. Its source is in `proposals/revd/`.

```sh
cd mechanical/enclosure/tools                       # cadenv: see "Setup" below
D="-D KL_LIB=$PWD/../../../kebag_logic_kicad_library --user-origin 196.6x82.64mm -f"
kicad-cli pcb export step $D -o board_revd.step ../../../pocketbeagle2_ethernet_cap.kicad_pcb
kicad-cli pcb export glb $D --include-silkscreen --include-soldermask --include-pads -o board_revd.glb ../../../pocketbeagle2_ethernet_cap.kicad_pcb
cadenv/bin/python enclosure_d.py [--profile=sls]     # build, fit check, export
cadenv/bin/python wall_check.py ../cad/revd/stl_sls/sleeve.stl 0.98
ASM=_asm/revd_sls blender -b -P render_d.py -- closed out.png 64    # closed | back | top | exploded | cut_x | leds
```

The rev D frame is the KiCad export as it is, not turned over: +Z is the PocketBeagle side, −Y is the RJ45 end.

---

## Rev C: the sleeve (for the rev C board, 2026-12-18)

Name: **bosphorus bridge**, engraved on the front in two lines. It is an Ethernet bridge, named in the kebag-logic style, like shish-lan. The rev B box was called "baguette beagle" (see **History**).


Rev C turned the stack over: the PocketBeagle plugs in from behind, and the RJ45 sits on the front side. The rev B box no longer fits. The rev C board also has no D1–D3 LEDs, so the light pipes are gone too. The new box is built for low cost:

- **2 printed parts and 2 screws.** The parts are a one-piece **sleeve** and a **rear cap**. The screws are countersunk M2.5 × 6, fitted from underneath, so none show.
- **Assembly.** The cape's long edges run in a slot moulded into both side walls. Slide the board stack in from the rear, jack first. Its front corners stop on two lugs behind the front wall. The cap then closes the rear and holds the stack in. The cap's tongue lies on the floor, and the 2 screws go up through the floor into it.
- **Front.** The magjack face sits flush in a window. Its own green and yellow LEDs show link and activity, so no light pipes are needed. The name is engraved above it, with the raised dot (paint it orange).
- **Top** (the PocketBeagle is on top): the Rams dot grille and the two flexure user buttons (see **The two user buttons** below). The PB2's user LEDs show through the grille.
- **Sides:** two rows of 15 pill-shaped vent slots on each side, 1.3 mm wide with 1.6 mm webs. The cape and the PB2 each fill the width, so the box is three separate air layers. The top one has the grille. The slots open the other two:
  - the lower row (z -13.6…-7.2) is the layer under the cape, with the PHY and the regulators (the 0–70 °C parts);
  - the upper row (z 3.4…10.2) is the layer between the boards. The rib above the cape is only 2.5 mm tall, to leave room for it.
- **Rear:** the USB-C opening in the cap. The receptacle is 1.5 mm (FDM) or 1.7 mm (SLS) inside the rear face, so standard cables fit. The opening has a 0.9 mm 45° lead-in. The box is 1 mm taller than the first draft, so 2.5 mm of cap remains above the opening. A port surround 1.7 mm thick hugs the connector shell above and beside it. Nothing covers the PB2's board edge below the connector, so it shows in the opening: only 0.68 mm is free between it and a mated plug, and JLC prints nothing thinner than 0.8 mm. The microSD card is only reachable with the cap off.

| | |
|---|---|
| Closed size | 39.0 × 62.0 × 37.1 mm (FDM fits), 39.3 × 62.1 × 37.1 (SLS) |
| Colours | Two-tone: warm-white sleeve, **dark grey cap**. At JLC3DP the cap can be MJF PA12-HP in natural grey (a dark grey) or dyed black; the sleeve is white SLS 3301PA |
| Material | sleeve 16.1 cm³ + cap 3.3 cm³ ≈ 19.5 g of PA12. At JLC3DP's MJF PA12 rate of $0.275/g (Aug 2025, they changed prices again in July 2026) that is about **$5.40/unit**; get a quote. FDM PETG: about $0.50 of filament |
| Walls | 1.6 mm (2.0 at the front and the cap). This meets the SLS minimum of 1.5 and JLC's 1.2. `tools/wall_check.py` on the SLS files: cap at least 1.68 mm; sleeve 0.8 mm at the LED windows, and less only inside the 0.5 mm deep engraved lettering |
| Hardware | 2 × M2.5 × 6 countersunk (DIN 965), self-tapping in PA12/PETG; 4 optional bumpons |

**Fit check** (`tools/enclosure_c.py` against the rev C KiCad STEP, 1605 solids): 0 interferences. An insertion sweep moves the stack 2 to 64 mm out of the rear and finds 0 collisions.

| Gap | FDM | SLS |
|---|---|---|
| Cape in its slot | 0.15 | 0.30 |
| Cape to cap and to the front stops | 0.15 | 0.30 |
| Jack to window | 0.30 | 0.35 |
| Button nubs to switches | 0.25 | 0.40 |
| Max-size USB-C overmold, sideways | 0.35 | 0.45 |

**Print**

- **SLS/MJF:** any orientation.
- **FDM:** the raised dot (0.5 mm) is on the sleeve's front face, so it lifts that face off the bed: cut it off in the slicer (sink the part 0.5 mm) or use supports. Otherwise stand the sleeve on its front face; then the walls and slots are vertical and need no supports. Print the cap flat on its outer face.
- `cad/revc/stl/` has the FDM/resin fits; `cad/revc/stl_sls/` has the SLS/MJF fits. Flexure buttons need PA12 or PETG, not brittle resin.

Renders are in `renders/revc/`: `C_closed`, `C_back`, `C_side` (vents), `C_usb` (port surround), `C_exploded` (stack half slid out), `C_cut_y` (cross-section through the board slot and the vents).

```sh
cd mechanical/enclosure/tools
D="-D KL_LIB=$PWD/../../../kebag_logic_kicad_library --user-origin 196.6x82.64mm -f"
kicad-cli pcb export step $D -o board_revc.step ../../../pocketbeagle2_ethernet_cap.kicad_pcb
kicad-cli pcb export glb $D --include-silkscreen --include-soldermask --include-pads -o board_revc.glb ../../../pocketbeagle2_ethernet_cap.kicad_pcb
cadenv/bin/python enclosure_c.py [--profile=sls]                     # build, fit check, export
ASM=_asm/revc_sls blender -b -P render_c.py -- closed out.png 64      # closed | back | side | usb | exploded | cut_y
```

**Cooling** (estimate, not measured):
- **Layout.** The AM62x processor (13 × 13 mm BGA) is on the PocketBeagle's top face, at x -7.3…5.9, y -6.5…6.6. It sits 5.2 mm under the ceiling, and about 30 grille holes (about 60 mm²) are directly over it. The whole grille has about 380 mm² open.
- **Heat out.** Most of the heat leaves through the walls. The box has about 121 cm² of surface. At about 10 W/m²K (still air, convection plus radiation), the inside runs about **17 K above room at 2 W** and **25 K above at 3 W**.
- **Junction.** On top of that, the SoC junction might run another 20–30 K above the inside air. That gives roughly 70–80 °C at a 25 °C room. That is within the AM62x commercial limit of 105 °C, but not by a lot.
- **PHY.** The DP83867CR and the other 0–70 °C parts treat the box air as their "ambient". At 25 °C room that air is about 45–50 °C. A 35 °C room pushes it to about 55–60 °C.
- **The side vents** let air through the two lower layers, which had been sealed. Small slots without a fan move little air, so expect a few K at best, mostly for the PHY layer.
- **Measure it.** Close the box, run `iperf3` plus `stress-ng`, and read `/sys/class/thermal/thermal_zone*/temp`.

**Heatsink (fanless).** A stick-on aluminium heatsink fits the current box with no changes, but only a small one:
- **Footprint:** at most about 11 × 11 mm, centred on the SoC. Its left edge must stay right of x -7.0, because it slides under the two button nubs on the way in.
- **Height:** at most about 4 mm, plus 0.25 mm thermal tape. That leaves about 1 mm under the grille.
- **Limit:** these numbers are worked out from the board model, not run through the CAD fit check. A bigger heatsink would need a taller box. It would also mostly warm the air inside the box, and the walls are what limit cooling (+17–25 K).

### LED windows (fanless box only)

The PocketBeagle's LEDs are on its top face on both sides of the USB-C: seen from the USB-C end, four in a row on the right and two on the left. The top is thinned to 0.8 mm from the inside above them, so they glow through the white nylon. When they are off, the top looks plain. No extra parts.

- **Right window (button side):** 4.3 × 1.2 mm over the four user LEDs. They are only 0.9 mm apart and 6.5 mm below the window, so they blend into one glow.
- **Left window:** 1.5 × 2.2 mm over the other two, which should be power and charging (the BeagleBoard docs list "U, P and C" LEDs; not checked against the schematic).
- **Light shield:** fins around the four-LED window stop light leaking out of the button slots. The FDM version has no front wall there, because it would print as an unsupported shelf.
- **Material:** the sleeve must be white (SLS PA12 or white PETG). Grey or dyed nylon blocks the light.
- **Not tested:** how bright the glow is through 0.8 mm. If it is too dim, lower `LEDWIN['skin']`, or drill the windows through.
- The render `C_leds` only paints the glow on, with made-up colours; it does not simulate it.

### Fan variant (`--fan`)

`cadenv/bin/python enclosure_c.py --fan [--profile=sls]` gives `cad/revc/enclosure_c[_sls]_fan.step` and `stl[_sls]_fan/`. The renders are in `renders/revc_fan/`: `F_top`, `F_closed`, `F_cut_y` and `F_exploded`.

- **Fan:** 20 × 20 × 6 mm, 5 V (Sunon MF20060V1 series or any "2006" fan), about $2–4. It sits under the ceiling, centred over the SoC at (0.3, 0.1), and blows down onto it.
- **Box:** 2.3 mm taller (top at z 22.6, **39.4 mm**). The fan bottom is 0.96 mm above the tallest PocketBeagle part that slides under it (an inductor at 13.79), and 1.27 mm above the SoC. No heatsink fits under it; a fan and a heatsink together would need about 5 mm more height.
- **Top:** the grille becomes a circle of the same dots over the fan (37 holes, about 74 mm²), and it is the only opening in the top. The fan pressurises the box, and the air leaves through the side vents. The air path is down the 2.6 mm gap in front of the PocketBeagle and along the cape. This flushes the PHY layer as well, not just the SoC.
- **Holding the fan:** four locating tabs at the middle of its sides (2 mm deep, 0.25 mm clearance) and a square of VHB tape on the corners of its intake face. The tabs leave the corners free for the lead.
- **Power:** the lead is soldered to the header pin tails on the PocketBeagle's top face: **P1.24 VOUT 5 V** (J2 pin 24, at x -11.4, y -6.4) and **P1.22 GND** (J2 pin 22, at y -3.9). These are neighbours 1.4 mm left of the fan's edge. The fan's x range of -9.7…10.3 clears the pin tails (|x| ≥ 11.07). The fan always runs. If it is too loud, try 3.3 V; most 2006 fans start at it.
- **Fit check:** 0 interferences and 0 insertion-sweep collisions on both profiles, with the fan body included.
- **Mass and cost:** about 21 g, about $5.70 per unit in MJF, plus the fan.
- **Cooling (rough):** the fan moves about 0.3 L/s through the restricted grille. That is about 0.36 W/K of air exchange on top of the walls' 0.12 W/K, so the inside air rises about **+7 K at 3 W instead of +25 K**.

**Fitting the fan:**
1. Solder the fan's leads to P1.24 (red) and P1.22 (black) on the PocketBeagle's top face. Keep about 60 mm of lead.
2. Stick VHB on the four corners of the fan's intake side. The intake is the side without the label; the label side faces down, towards the SoC.
3. With the stack still outside, reach through the rear opening and press the fan up between its four tabs, under the dot circle. Put the lead at the front-left corner.
4. Slide the stack in. The spare lead folds into the space left of the fan, about 8 mm wide by 6 mm tall.
5. Fit the cap and its two screws.

**To check on the first unit:**

- Whether the header stack height matches the nominal 11.08 mm between the boards; the button nub gap depends on it.
- How the RJ45 latch feels in the flush window.
- Cooling, which is through the top grille only.

---

## The two user buttons (rev C and rev D)

The PocketBeagle's two user buttons are top-push switches just left of its USB-C, 4.4 mm apart. Both boxes press them through the top with two **flexure buttons**, built the same way in `enclosure_c.py` and `enclosure_d.py` (`BTN`):

- **Shape.** Each button is a Ø2.7 mm domed cap on a Ø3.2 mm pad, at the end of an arm 2.0 mm wide and 1.0 mm thick (JLC's minimum wall). A 0.5 mm slot cuts it free from the top, and it is hinged toward the left edge.
  - SLS: the cap stands 0.7 mm proud, so you can find it by touch.
  - FDM: the cap is flush, in a 0.7 mm well.
- **Nubs.** A nub under each pad stops 0.40 mm above its switch (0.25 mm in FDM).
- **Spacing.** The pads sit 0.5 / 0.3 mm away from the switch centres, which leaves about 1 mm of top between the two slots. The nubs stay exactly over the switches. The grille holes near the slots are filled in.
- **Force** (cantilever estimate, `button_mechanics()` in `enclosure_c.py`): about 0.9 N in PA12 to bend the arm onto the switch, plus the switch's own click, typically 1.6–2.6 N; the PocketBeagle's exact switch is unknown.
- **Material.** PA12, or PETG for FDM (about 0.8 N). PLA is brittle at this stress, and so is SLA resin: do not print the sleeve in either.

## Where to print

- **[JLC3DP](https://jlc3dp.com/)** (nylon, `stl_sls/`):
  - Sleeve: SLS **3301PA, white** ([page](https://jlc3dp.com/help/article/3301pa-nylon)). JLC's MJF nylons only come in grey or black.
  - Cap (rev C) or bezel (rev D): SLS **3201PA-F**, grey-black ([page](https://jlc3dp.com/help/article/3201pa-f-nylon)), or MJF **PA12-HP**, natural grey ([page](https://jlc3dp.com/help/article/pa12-hp-nylon)).
  - JLC recommends walls of at least 1.0 mm; the button arms are 1.0 mm. Its white SLS is natural white, not dyed. It announced price changes on 24 July 2026, so get a quote.
- **In Poland:** the choices and a list of services (looked up on 2026-12-25) are in `proposals/revd/index.html`, section "Getting it made in Poland".
- **FDM** (`stl/`): white PETG for the sleeve, dark PETG for the cap or bezel.

## Setup

```sh
cd mechanical/enclosure/tools
python3 -m venv cadenv && cadenv/bin/pip install build123d            # 0.13.0 tested
```

The renders need Blender, and the board exports need `kicad-cli`. The board exports (`board_rev*.step`, `board_rev*.glb`), the virtual environment and `_asm/` are regenerated, not committed.

## History

The rev B box ("baguette beagle": a white shell on a grey base, with two printed light pipes) and the first concept studies were removed from this folder on 2026-12-25. They are in the git history, up to the commit "Enclosure: remove the rev B CAD and print files".
