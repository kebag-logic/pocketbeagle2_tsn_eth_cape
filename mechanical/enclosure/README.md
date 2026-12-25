# Enclosure: "bosphorus bridge", for the PB2 Ethernet cape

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
cd mechanical/enclosure/tools                       # cadenv: see "Regenerating" below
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

Name: **bosphorus bridge**, engraved on the front in two lines. It is an Ethernet bridge, named in the kebag-logic style, like shish-lan. The rev B box below was called "baguette beagle".


Rev C turned the stack over: the PocketBeagle plugs in from behind, and the RJ45 sits on the front side. The rev B box no longer fits. The rev C board also has no D1–D3 LEDs, so the light pipes are gone too. The new box is built for low cost:

- **2 printed parts and 2 screws.** The parts are a one-piece **sleeve** and a **rear cap**. The screws are countersunk M2.5 × 6, fitted from underneath, so none show.
- **Assembly.** The cape's long edges run in a slot moulded into both side walls. Slide the board stack in from the rear, jack first. Its front corners stop on two lugs behind the front wall. The cap then closes the rear and holds the stack in. The cap's tongue lies on the floor, and the 2 screws go up through the floor into it.
- **Front.** The magjack face sits flush in a window. Its own green and yellow LEDs show link and activity, so no light pipes are needed. The name is engraved above it, with the raised dot (paint it orange).
- **Top** (the PocketBeagle is on top): the Rams dot grille and the two flexure user buttons, as on rev B. The PB2's user LEDs show through the grille.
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

## Rev B design (concept B "Rams", for the rev B board, kept for reference)

State on 2026-10-08: the printable model is done and fit-checked against the board's KiCad STEP export. It hasn't been printed yet.

- **Name.** It follows the kebag-logic naming (the switch is *shish-lan*): a French loaf for the PocketBeagle. Two status lights, each a light pipe from one of the cape's LEDs:
  - the **b** of "beagle" glows green for **link** (LED D1, PHY LED_0);
  - the **orange dot** glows orange for **activity** (LED D2, PHY LED_1).
- **Look.** Concept B "Rams", 1960s Braun style: a warm-white shell with a 4.5 mm radius and a 198-hole dot grille on top, a grey plinth, and an orange dot. The dot is the head of the activity light pipe.
  - Chosen from three retro concepts. The backup is A "Modem"; C "Woodgrain" was dropped.
- **Concept canvas** (private, on claude.ai): https://claude.ai/artifact/XWKX3qpGaqTRveZdRpKHRt. The source of its boards is in `canvas_source/`.

| Path | What |
|------|------|
| `cad/stl/` | Print-ready STLs for FDM or SLA resin (±0.2 mm fits), in print orientation: `shell`, `base`, `pipe_link` (the "b" pipe), `pipe_act` (the dot pipe). `shell_resin` is the shell with Ø2.05 mm pilots, for tapping M2.5 in resin (but brittle resin and the flexure buttons don't mix; see the buttons section) |
| `cad/stl_sls/` | The same parts with wider fits for SLS nylon (Sculpteo PA12, ±0.3 mm): `--profile=sls` |
| `cad/*.step` | The parts in the board frame; `enclosure_b.step` is all of them together |
| `renders/B_cad_*.png` | The real model: closed, `lit` (b and dot glowing), rear, exploded, side section along the light pipe, rear section, USB-C plug close-up |
| `renders/buttons/` | The user buttons: `final_*` (flexure buttons, as built), and the three options that were compared |
| `renders/*_hero.png`, `*_back.png`, `B_printed_*.png` | Concept renders, and the FDM-layer preview |
| `tools/enclosure_b.py` | Parametric model, fit check and export (name, lit letter and process profile are parameters at the top) |
| `tools/render_asm.py` | Blender renders of the model around the board |
| `tools/render.py` | Blender renders of the concepts |
| `tools/post_search.py`, `tools/clearance.py` | Board clearance queries that set the post, rail and light-pipe positions |
| `tools/user_buttons_options.py`, `tools/render_buttons.py` | The three user-button options (flexure, plungers, pinholes) and their close-up renders |

## Parts and hardware

| Item | Qty | Material | Notes |
|------|-----|----------|-------|
| Shell | 1 | Matte white PA12 (or PETG for FDM) | 42 × 65.2 × 33.7 mm, including the two flexure buttons |
| Base | 1 | Grey PA12, PLA/PETG or resin | Plinth plus board cradle. "kebag logic" is engraved underneath |
| Link light pipe (`pipe_link`) | 1 | Transparent SLA resin | About 61 mm. The head is the letter "b"; the body is a Ø1.9 mm rod |
| Activity light pipe (`pipe_act`) | 1 | Transparent SLA resin | About 62 mm. The head is the dot: Ø4.4 mm, 0.6 mm proud. Paint it with *clear* orange paint so it looks orange when off and glows when lit |
| Screws | 4 | M2.5 × 8, socket or pan head | Self-tapping in PA12 and PLA/PETG; tap the holes in resin |
| Rubber feet | 4 | 8 mm bumpons | Optional |

The closed box is 42 × 65.2 × 37.4 mm, without feet.

## How the boards are held

The cape has no mounting holes, and its corners are R10.25 arcs. The stack (cape plus PB2 on its headers) is clamped:

1. **Side rails.** Two rails in the base sit under the cape's long edges (x ±15.9 … ±18.8, |y| ≤ 21.5), with their top at z = 0. Ray casts show nothing below the cape at |x| ≥ 15.9.
   - FDM version: a lip follows the cape outline with 0.25 mm clearance and locates it side to side.
   - SLS version: no lip, because it would be thinner than PA12's minimum wall.
2. **Corner bosses.** Four screw pillars sit on the diagonals, 0.30 mm outside the cape's corner arcs (0.45 mm in SLS). They locate the stack and stop it moving front to back: plug push-in, cable pull-out. They also take the M2.5 screws from below.
3. **Lid posts.** Four Ø2 mm posts stop 0.25 mm above the PB2 top (0.40 mm in SLS), so it can't lift. They flare to Ø3.6 mm near the lid.
   - Positions: (7.75, 26.0), (5.75, −26.0), (−11.0, 25.25), (−11.25, −25.25).
   - Each has at least 1.17 mm clearance to every PB2 part and sits at least 0.4 mm inside the PB2 outline (`post_search.py`).
4. **J1.** J1 sits on the floor with 0.17 mm under it (0.32 mm in SLS), and a rib behind it takes the plug push-in force. The front notch has a relief for J1's side shield tabs (on the Bel model they reach x = ±9.4).

## The two user buttons

The PB2's two user buttons are top-push switches. They sit just left of its USB-C, at (−7.86, 16.84) and (−7.86, 21.26), with their tops at z = 16.60. They're pressed through the lid by two **flexure buttons** at the back-left of the top (renders in `renders/buttons/final_*.png`):

- **Shape.** Each button is a Ø2.7 mm domed cap on a Ø3.2 mm pad, at the end of an 8.6 mm arm (2.0 mm wide, 1.0 mm thick: JLC's minimum wall). A 0.5 mm slot cuts it free from the lid, and it's hinged toward the left edge.
  - The cap stands 0.7 mm proud, so you can find it by touch.
  - FDM version: the cap is flush in a 0.7 mm well, because the lid prints face-down on the bed.
- **Nubs.** A nub under each pad stops 0.40 mm above its switch (0.25 mm in FDM).
- **Spacing.** The switches are only 4.4 mm apart, so the pads sit 0.5 / 0.3 mm away from the switch centres, leaving about 1 mm of lid between the two slots. The nubs stay exactly over the switches. The grille holes near the slots are filled in.
- **Force** (cantilever estimate, `button_mechanics()`):
  - in PA12, about 0.9 N to bend the arm onto the switch, at about 22 MPa;
  - plus the switch's own click, typically 1.6–2.6 N; the PB2's exact part is unknown.
  - Use PETG for FDM (about 0.8 N): PLA reaches about 35–46 MPa and is brittle. Don't print the shell in brittle SLA resin with these buttons; use plungers or pinholes there (`tools/user_buttons_options.py`).

## The two status lights

| Light | LED | PHY output | Shows |
|---|---|---|---|
| The **b** of "beagle" | D1, green | LED_0 | Link (the default) |
| The **orange dot** | D2, orange | LED_1 | RX/TX activity (needs one register write, below) |

- **Paths.** Each light is one straight pipe from its LED to the front. Both pass between the two boards: over J1's pins (which reach z = 3.22), and under the PB2's microSD socket (underside at z = 9.58) and the PB2 itself.
  - **Link:** D1 (x = −8.0) to the b at (−8.2, 8.6). It rises 4.6° and passes 3.6 mm under the PB2.
  - **Activity:** D2 (x = −4.3) to the dot at (10.6, 9.9). It rises 5.6° and angles 13.9° sideways.
    - The dot moved there from (13, 12.5) so the pipe clears the PB2's right header row by about 1.4 mm.
    - It now sits right of "beagle", under the end of "baguette".
- **LED end.** Each rear end is a mirror face sitting 0.14–0.2 mm over its LED. It turns the LED's upward light along the pipe.
- **Heads.**
  - The **b** head has the exact outline of the letter, flush, with its counter recessed 0.5 mm. Its body is the largest rod that fits through that outline (Ø1.9 mm).
  - The **dot** head is Ø4.4 mm, 0.6 mm proud with a rounded edge. It seats in a 1 mm counterbore, which sets its depth.
- **Fitting.** Both pipes slide in from the front after the box is closed. The fit check confirms both insertion paths are clear. Both only fit one way round, which points their mirror ends down onto the LEDs. The b is keyed by the letter's own shape. The dot pipe is keyed by a flat on the side of its body and a D-shaped hole in the wall, hidden behind the dot.
- **D3** (red, LED_2) isn't piped. The back has only the USB-C opening.
- **Setting D2 to activity** (a PHY register, not hardware). In LEDCR1 (register 0x18; the PHY is at MDIO address 0):
  - LED_0 = bits 3:0: keep **0x0** (link).
  - LED_1 = bits 7:4: set **0x1** (RX/TX activity). Its default is 0x5, 1000BT link.
  - Once the interface is up (substitute the cape's interface name for `eth0`):
    ```sh
    v=$(phytool read eth0/0/0x18)
    phytool write eth0/0/0x18 $(( (v & ~0xFF) | 0x10 ))   # LED_1 = activity, LED_0 = link
    ```
  - Apply it after the link is up (systemd unit or networkd hook in the BSP image), since the kernel's PHY driver may reset the PHY.
  - Recent kernels can also drive the DP83867 LEDs through the netdev LED trigger.
  - The activity LED only blinks with real traffic.
  - Sources: [kernel patch: DP83867 hardware-blinking LEDs](https://lkml.iu.edu/hypermail/linux/kernel/2310.0/03450.html), [TI E2E: DP83867E LED options](https://e2e.ti.com/support/interface-group/interface/f/interface-forum/898168/dp83867e-_), [TI E2E: DP83867IR LED blink settings](https://e2e.ti.com/support/interface-group/interface/f/interface-forum/1243986/dp83867ir-led-blink-settings), [AMD UG1582: Ethernet PHY LED interface](https://docs.amd.com/r/en-US/ug1582-vpk180-eval-bd/Ethernet-PHY-LED-Interface).
- **Changing the name or the lit letter.** Change `NAME` and `LIT` in `enclosure_b.py` and re-run it. Pick a round letter: the b and g of this font take a ~2 mm pipe, an e only 1.4 mm. The dot position is `DOT`.

## USB-C opening

- **Centring.** The PB2's receptacle is a top-mount part. Its mouth is centred at x = 0, z = 15.70, and the opening is centred there.
- **Size.** The USB Type-C spec caps plug overmolds at 12.35 × 6.5 mm.
  - The opening is 13.2 × 7.2 mm (13.4 × 7.4 in SLS), with round ends and a 0.5 mm lead-in chamfer.
  - The fit check inserts a maximum-size plug, fully mated: 0.35 mm clearance at the sides (0.45 in SLS).
- **Depth.** The receptacle face sits 2.32 mm inside the rear face. Chunky aftermarket overmolds stop at the wall before the plug is fully in. Use a slim cable, or a short USB-C extension.

## Fit check (`enclosure_b.py`, against `board_full.step`, 1606 solids)

- No interference between any part and the board, or between parts.
- Gaps (FDM / SLS):
  - cape to bosses 0.30 / 0.45 mm;
  - PB2 to posts 0.25 / 0.40;
  - J1 to shell 0.23 / 0.38;
  - J1 to floor 0.17 / 0.32;
  - light pipes to cape 1.29.
- The cape rests on the rails, with 0 mm gap.
- Light-pipe insertion sweep: no overlap with the board.

## Printing

- **Shell:** upside down, grille face on the bed, no supports. For FDM, use 0.12–0.16 mm layers in matte white, with the seam on a rear corner.
  - The lowest bit of the top radius is a 45° facet (`BED_FACET`), so it doesn't overhang off the bed.
  - The grille holes are modelled at Ø1.6 mm.
  - The name is DejaVu Sans Bold, 4.4 mm, cut 0.5 mm deep. Its strokes are about 0.7 mm.
- **Base:** prints as it sits, floor on the bed.
- **Light pipes:** transparent SLA resin. Unvarnished they come out frosted, so when it's off the "b" reads as a soft milky letter. Varnish makes them clearer and brighter. Give the dot head a coat of clear orange paint.
  - A plain 2 mm acrylic rod still slides through the "b" hole, but then only a dot in its bowl glows, not the letter.
- **Screws:** `shell.stl` has Ø2.2 mm pilots for self-tapping M2.5 in PA12 or PLA/PETG. For resin, print `shell_resin.stl` (Ø2.05 mm pilots) and tap M2.5.

## Ordering at Sculpteo (SLS nylon)

Upload `shell.stl`, `base.stl`, `pipe_link.stl` and `pipe_act.stl` from `cad/stl_sls/`, and set the units to **mm**. Check the sizes shown: shell 42 × 65.2 × 33.7 (the button caps add 0.7), base 40.4 × 63.6 × 16, link pipe 2.6 × 60.9 × 7.9, activity pipe 17.8 × 61.5 × 9.3 mm. All four pass Sculpteo's X + Y + Z > 30 mm rule.

| Part | Sculpteo material | Finish |
|------|-------------------|--------|
| Shell | Nylon PA12 (SLS), white | Dyeing: Sculpteo recommends it to stop white PA12 yellowing |
| Base | Nylon PA12 (SLS) | Dyed grey or black |
| Light pipes (`pipe_link.stl`, `pipe_act.stl`) | Transparent resin (SLA) | Varnish, for brighter lights. Then clear orange paint on the dot head |


The SLS profile has wider fits for PA12's ±0.3 mm accuracy:
- bosses 0.45 mm from the cape;
- posts 0.40 mm above the PB2;
- J1 opening 0.45 mm per side and 0.5 mm on top;
- floor 0.32 mm under J1;
- USB-C opening 13.4 × 7.4 mm;
- 0.2 mm around the lit letter.

It also has no rail lips, and Ø2.2 mm pilots: PA12 takes self-tapping screws well.

Sources: [Sculpteo PA12](https://pro.sculpteo.com/en/materials/sls-material/plastic-material/), [dyeing](https://pro.sculpteo.com/en/materials/finishes/dyeing), [transparent resin](https://pro.sculpteo.com/en/materials/stereolithography/transparent-resin/), [design guidelines](https://info.sculpteo.com/hubfs/Material%20comparisons/3D%20printing%20Plastics%20Design%20Guidelines-pdf.pdf).

## Other places to print

- **[JLC3DP](https://jlc3dp.com/)**: the same four `cad/stl_sls/` files; JLC's nylon also holds ±0.3 mm.

  | Part | JLC3DP material |
  |---|---|
  | Shell | SLS nylon **3301PA, white** ([page](https://jlc3dp.com/help/article/3301pa-nylon)), 96 h build. JLC's MJF nylons only come in grey or black |
  | Base | SLS **3201PA-F**, grey-black ([page](https://jlc3dp.com/help/article/3201pa-f-nylon)), or MJF **PA12-HP**, natural grey ([page](https://jlc3dp.com/help/article/pa12-hp-nylon)) |
  | Light pipes | SLA **8001 transparent** resin. Skip the varnish to save money; they'll be frosted |

  - **Prices:** JLC lists nylon "from $1", but it announced price changes on 24 July 2026, so get a quote. Add shipping from China plus EU VAT; combining with a PCB order spreads that cost.
  - **Walls:** JLC recommends walls of at least 1.0 mm. The button arms are 1.0 mm thick, so they meet it.
  - **No dyeing:** JLC's white SLS is natural white, so it may yellow slightly more over the years than a dyed Sculpteo shell.
  - **A cheap split:** the white shell at whichever service quotes lower, and the pipes at JLC, where small transparent parts are cheap.
- **Other services:** PCBWay or Craftcloud.
- **FDM:** your own printer or a local FabLab. Print the light pipes in resin either way.

## Assembly

1. Put the cape and PB2 in the base: cape edges on the rails, J1 through the front notch and against its rib.
2. Lower the shell straight down. The corner bosses guide it around the cape corners.
3. Flip it over and drive the 4 × M2.5 × 8 screws. Stick on the feet.
4. **Slide the light pipes in from the front:**
   - The b pipe only fits one way round. Push until its head is flush.
   - The dot pipe also fits one way only (D-shaped hole). Push it until its head seats in the counterbore.
   - Add a drop of glue at each head's edge.

## To check on the first print

- **Real J1:** the TE 5-2301994-7 isn't the Bel part in the model. Check its side tabs and face position against the notch and the relief.
- **Header stack height:** the posts assume the nominal height. The PB2 top should sit 14.1 mm above the cape's bottom face; measure it with calipers.
  - If the shell doesn't close flush, sand the posts. A bigger gap only lets the PB2 move up and down slightly.
  - Ideas to absorb header differences: short posts with a soft pad, or spring fingers.
- **Not reachable when closed:** the microSD card (inside, between the boards). Opening means removing 4 screws.
- **Buttons:** check the press feel and that the nubs don't hold the switches down. If a button feels stiff, the arm can be made thinner (`arm_t` in `BTN`).
- **Cooling:** only through the top grille. Check temperatures under traffic.
- **The lit b:** brightness through a 61 mm printed pipe is untested.

## Regenerating

```sh
cd mechanical/enclosure/tools
python3 -m venv cadenv && cadenv/bin/pip install build123d            # 0.13.0 tested
D="-D KL_LIB=$PWD/../../../kebag_logic_kicad_library --user-origin 196.6x82.64mm -f"
kicad-cli pcb export step $D -o board_full.step ../../../pocketbeagle2_ethernet_cap.kicad_pcb
kicad-cli pcb export glb $D --include-silkscreen --include-soldermask --include-pads \
  -o board.glb ../../../pocketbeagle2_ethernet_cap.kicad_pcb
cadenv/bin/python enclosure_b.py                    # build, fit check, export to ../cad (FDM / resin fits)
cadenv/bin/python enclosure_b.py --profile=sls      # same for Sculpteo SLS PA12 -> ../cad/stl_sls
ASM=_asm/sls blender -b -P render_asm.py -- lit ../renders/B_cad_lit.png 64   # closed|closed_back|lit|exploded|cut_x|cut_y|usb
blender -b -P render_buttons.py -- final top ../renders/buttons/final_top.png 64   # final|flexure|plungers|pinholes, top|section
blender -b -P render.py -- B hero ../renders/B_hero.png 64 100   # concepts: A|B|C, hero|back|close
```

The board exports (`board_full.step`, `board.glb`), the virtual environment and `_asm/` are regenerated, not committed.

Coordinates are in mm. The origin is the cape centre, at KiCad (196.6, 82.64); +Z is the cape top and −Y is the RJ45 end.
