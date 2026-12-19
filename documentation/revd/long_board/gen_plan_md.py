#!/usr/bin/env python3
"""Writes plan.md from inner_plan.json and the checker's results (tables are generated, the text is fixed)."""
import json, os, math, io, contextlib
import inner_check as K
H = os.path.dirname(os.path.abspath(__file__))
plan = json.load(open(os.path.join(H, 'inner_plan.json')))
with contextlib.redirect_stdout(io.StringIO()):
    R = K.check(plan, quiet=True)
assert not R['fails'], R['fails']
B = R['board']
sh = K.short
def pts(p, per=8):
    s = [f'({x:.3f}, {y:.3f})' for x, y in p]
    return '\n'.join('    ' + ' '.join(s[i:i + per]) for i in range(0, len(s), per))
def plen(p): return sum(math.dist(a, b) for a, b in zip(p, p[1:]))
o = []
W = o.append
REVC = dict(RX_CLK=0, RX_CTRL=0, RD0=0, RD1=0, RD2=0, RD3=0, TX_CLK=1, TX_CTRL=2, TD0=1, TD1=1, TD2=1, TD3=1)
OLD = dict(RX_CLK=0, RX_CTRL=0, RD0=0, RD1=0, RD2=0, RD3=0, TX_CLK=0, TX_CTRL=1, TD0=1, TD1=1, TD2=1, TD3=1)
lanes = R['lanes']

W('''# Rev D long board (jack past the PocketBeagle's edge): placement and lane plan

## 1. Verdict: GO

The board 17.5 mm longer, with normal headers, all parts on the component side (F.Cu) and the jack south of the PocketBeagle,
can be laid out with **no via on any of the 12 RGMII lanes** and no via on the cable pairs. The four user rules are met.
The complete geometry is in `inner_plan.json`; `inner_check.py` passes on it with 0 failures and catches 14 of 14 deliberate faults.
The outline given in the brief is used unchanged (x 178.9576..214.25, y 55.0..127.7725, radius 10.25); no extra length is needed.

RGMII vias per lane:

| lane | this plan | rev C | earlier study |
|---|---|---|---|''')
for n in K.LANES:
    W(f'| {n} | {lanes[n]["vias"]} | {REVC[n]} | {OLD[n]} |')
W(f'| **total** | **{sum(l["vias"] for l in lanes.values())}** | **7** | **5** |')
W('''
It is a GO with these compromises, none of which breaks a rule (details in section 9):

1. The PHY sits 0.40 mm east of the jack's centre line, to respect the crystal's 5 x 5 mm library courtyard.
2. TX_CLK and RX_CTRL reach their header pins from the board-edge side: TX_CLK runs 22.0 mm and RX_CTRL 11.8 mm on the west edge strip,
   and three lanes pass between header pads (TX_CLK and RX_CTRL through both J2 columns, TD2 through the inner J3 column).
3. All six RX straps move to the header side of the 22 ohm resistors (schematic change, section 4).
4. The 3.3 V pins J2.14 and J3.23 are not joined on the cape; each feeds its own part of the PHY.
5. The crystal's XI lane is 9.1 mm long; the LED and INT nets pass under the crystal on the back.
6. The switcher copper is narrower than the datasheet asks at the pins, and the 3.3 V feed passes two vias before the input capacitors.

## 2. PHY position

U2 is at (196.96, 105.00), rotation 90, pins 1-10 facing the jack. Its cable-pair pads are at y 107.45, 5.21 mm above the jack's first pin row
(y 112.66), which is as far south as it can go: the 100 nF capacitors of pins 3 and 8 and their vias need the 2.4 mm between the PHY and the
jack courtyard (y 110.67). This position was chosen because every millimetre the PHY moves south removes about 10 mm of RX meander and adds only
about 4 mm of TX meander: RX_CLK has the longest module length and the southernmost header pin (J2.34), so with the PHY this far south the RX
group needs only 6 to 11 mm of extra copper per lane, drawn as small bumps. The cable pairs become 8.3 to 15.2 mm (rev C: 15.57 mm each).
TX_CLK's route round the header to J2.35 comes out equal to TX_CTRL's route to J2.2 without any meander, so only the four TX data lanes carry
accordions, and these sit 12 mm or more north of the jack. The nearest RGMII copper to the jack body is the TD3 pin escape, 5.8 mm away; the
PHY, crystal and switcher all remain under the PocketBeagle (its edge is at y 110.2, the PHY's south pad row ends at y 107.88).

## 3. Placement (every netlist part except U1, J1, J2, J3)

Rotation follows KiCad: for the 0402 parts rotation 0 puts pad 1 west, 90 pad 1 south, 180 pad 1 east, 270 pad 1 north.

| ref | value | x | y | rot | side | purpose |
|---|---|---|---|---|---|---|''')
PURP = dict(U2='PHY', L1='REG_OUT inductor, pad 1 east', X1='crystal, pad 1 (XI) north-west, pad 3 (XO) south-east',
            C2='DVDD33/DVDD_RG pins 29, 28 (100n)', C20='switcher input (10u)', C22='switcher input (10u)', C21='switcher output (10u)', C23='switcher output (10u)',
            C13='DVDD10 pin 21', C17='1.0 V bulk at pin 21 (1u)', C3='AVDD10 pin 3', C7='AVDD10 pin 8', C10='AVDD10 pin 38', C24='AVDD33 pin 40',
            C9='AVDD33 pin 11', C16='3.3 V bulk at pin 11 (1u)', C37='3.3 V bulk at pin 11 (1u)', C12='3.3 V at J2.14 (1u)', C6='3.3 V at J2.14 (100n)',
            C14='XI load', C18='XO load', R22='RSET, pin 39', R41='RSET second half, to ground', C4='jack centre tap', C36='chassis to ground', R29='chassis to ground',
            R8='TD0 22R', R9='TD1 22R', R10='TD2 22R', R11='TD3 22R', R13='TX_CTRL 22R', R14='TX_CLK 22R', R12='RX_CTRL 22R', R15='RX_CLK 22R', R16='RD0 22R',
            R17='RD1 22R', R18='RD2 22R', R19='RD3 22R', R32='strap RD3 up, on the lane', R33='strap RD0 up, on the lane', R37='strap RX_CLK down, on the lane',
            R38='strap RX_CTRL down, on the lane', R39='strap RD1 down, on the lane', R40='strap RD2 down, on the lane', R31='LED0 strap up', R35='LED1 strap down',
            R36='LED2 strap down', R23='LED1 to jack LED', R27='LED2 to jack LED', R20='MDC pull-up', R21='MDIO pull-up', R24='INT pull-up', R34='RESET pull-up',
            TP1='3.3 V test point', TP5='1.0 V test point')
def key(r):
    import re
    m = re.match(r'([A-Z]+)(\d+)', r); return (m.group(1), int(m.group(2)))
for p in sorted(plan['placement'], key=lambda p: key(p['ref'])):
    W(f"| {p['ref']} | {B.val.get(p['ref'], '')} | {p['x']:.3f} | {p['y']:.3f} | {p['rot']} | {p['side']} | {PURP.get(p['ref'], '')} |")
W('''
Decoupling, nearest capacitor pad to each supply pin (edge to edge, from the checker):

| pin | supply | capacitor | distance |
|---|---|---|---|''')
for pin, (name, cap, d, val) in sorted(R['decap'].items()):
    W(f'| {pin} | {name} | {cap} ({val}) | {d:.2f} mm |')
dist = R['dist']
W(f'''
Switcher (datasheet: each within 5 mm): L1 pad 1 to pin 30 {dist["L1.1 to pin 30"]:.2f} mm; C20 to pin 29 {dist["C20.1 to pin 29"]:.2f} mm; C22 to pin 29 {dist["C22.1 to pin 29"]:.2f} mm;
C21 to L1 pad 2 {dist["C21.1 to L1.2"]:.2f} mm; C23 to L1 pad 2 {dist["C23.1 to L1.2"]:.2f} mm. L1, C2, C20, C22 are on the PHY's layer; REG_OUT has no via.
R22 (pad 1) joins pin 39 by a 2.6 mm lane; R41 follows in series and ends on a ground via.

## 4. Straps moved to the header side

All six RX straps move: **R32, R33, R37, R38, R39, R40**. Each has one pad on its lane between the 22 ohm resistor and the header pin, so no strap leaves a stub.
The schematic changes are:

| pad | from net | to net |
|---|---|---|''')
for c in plan['netlist_changes']:
    W(f"| {c['pad']} | {c['from']} | {c['to']} |")
W('''
The PHY then reads each strap through 22 ohm in series with 4.7 kohm, which does not change the strap level.
R31, R35 and R36 (LED straps) stay on the PHY side of their nets as in the schematic.

## 5. RGMII lanes

Width 0.15 mm, all on F.Cu over the In1 ground plane, no via. Total = cape copper pad centre to pad centre + 1.02 (resistor) + module length.

| lane | series R | header pin | cape copper | module | total |
|---|---|---|---|---|---|''')
for n, (pin, r, hp) in K.LANES.items():
    l = lanes[n]
    W(f'| {n} | {r} | {hp} | {l["cape"]:.2f} | {K.MOD[n]:.2f} | {l["total"]:.2f} |')
rx = [lanes[n]['total'] for n in list(K.LANES)[:6]]; tx = [lanes[n]['total'] for n in list(K.LANES)[6:]]
W(f'''
RX group spread {max(rx) - min(rx):.3f} mm, TX group spread {max(tx) - min(tx):.3f} mm (limit 5 mm).

How the lanes run:

- **RX**: the six lanes leave pins 22-27 northwards into two staggered rows of series resistors (0.6 mm lane pitch, rows at y 97.59 and 95.73).
  North of the resistors each lane turns west on its own row between two header pin rows ("comb"): RD0 y 92.87, RD1 y 90.33, RD2 y 87.79, RD3 y 85.25,
  each ending with a 45 degree piece into its pin on the outer J2 column. RX_CTRL runs on y 95.41 through both J2 columns, north on the edge strip (x 181.00)
  and into J2.19 from the west. RX_CLK runs west on y 96.60, south on x 187.70 and at 45 degrees into J2.34. Length is made up by bumps 0.6 mm wide,
  1.2 to 1.5 mm deep, pointing north from each row (RX_CTRL 3, RD0 2, RD1 4, RD2 3, RD3 2); RX_CLK is the reference and has none.
- **TX**: the six series resistors sit east of pins 15-20. TD0 passes between the pads of R13, and TD1 between the pads of R10 and of R11
  (gap 0.48 mm, clearance 0.165 mm each side), which puts the lanes in the order their header pins need. Five lanes go north as a bundle at 0.45 mm pitch
  (x 200.60 TX_CLK, 201.05 TD0, 201.50 TX_CTRL, 201.95 TD2, 202.40 TD3).
  TX_CLK turns west on y 82.71 through both J2 columns, south on the edge strip (x 180.00) and into J2.35 from the west.
  TX_CTRL and TD0 run diagonally north-west to J2.2 and J2.4; TD0 has two fingers (y 81.50 and 80.60, reaching x 189.27).
  TD1, TD2 and TD3 each have an accordion (0.45 mm pitch, 0.30 mm gap) in the strip between the bundle and the J3 header and return south on x 206.85:
  TD1 16 legs y 91.55..98.30 into J3.31, TD3 21 legs y 75.00..84.00 into J3.19, TD2 15 legs y 65.80..72.10, then through the J3.9/J3.11 gap into J3.10.

Centre-lines (x, y in mm; first the piece from the PHY pin to pad 2 of the resistor, then from pad 1 of the resistor to the header pin):
''')
for n, (pin, r, hp) in K.LANES.items():
    nets = (B.padnet[('U2', str(pin))], B.pads[hp][2].net)
    for which, net in zip(('PHY side', 'header side'), nets):
        for t in plan['tracks']:
            if t['net'] == net and t.get('role') == 'rgmii':
                W(f"**{n}**, {which}, net `{net}`, {plen(t['points']):.3f} mm:\n\n```\n{pts(t['points'])}\n```\n")
W('''## 6. Cable pairs

Width 0.13 mm, 0.33 mm centre spacing (0.20 mm gap), F.Cu, one piece from PHY pad centre to jack pad centre, no via.
The jack ends are the rev C shapes moved 17.5 mm south, including the loop that equalises pair 1.

| pair | PHY pins | jack pins | P | N | skew | over the plane void (P / N) |
|---|---|---|---|---|---|---|''')
JP = {0: ('1, 2', 'J1.2, J1.3'), 1: ('4, 5', 'J1.4, J1.7'), 2: ('6, 7', 'J1.5, J1.6'), 3: ('9, 10', 'J1.8, J1.9')}
for i, (lp, ln) in sorted(R['pairs'].items()):
    v = R['mdi_over_void']
    W(f'| {i} | {JP[i][0]} | {JP[i][1]} | {lp:.3f} | {ln:.3f} | {lp - ln:+.3f} | {v[f"MDI{i}_PHY_RJ45_P"]:.2f} / {v[f"MDI{i}_PHY_RJ45_N"]:.2f} mm |')
W('')
for t in plan['tracks']:
    if t.get('role') == 'mdi':
        W(f"`{t['net']}`, {plen(t['points']):.3f} mm:\n\n```\n{pts(t['points'])}\n```\n")
W('''## 7. Ground, chassis island, 3.3 V and 1.0 V copper

Zone outlines (the ground zones are drawn to past the board edge and clipped by the outline):

| zone | net | layer | outline |
|---|---|---|---|''')
for z in plan['zones']:
    W(f"| {z['name']} | {sh(z['net'])} | {z['layer']} | {' '.join(f'({x:g}, {y:g})' for x, y in z['points'])} |")
W('''
- **Ground**: solid on In1 and In2, poured on F.Cu and B.Cu. It ends at y 111.14 between x 189.30 and 203.90, so there is no plane on any layer under
  jack pins 1-9 (nearest ground edge to a signal pin: 0.77 mm, to the centre-tap pad J1.1 0.77 mm). The brief gave the west limit as x 190.76; that line would
  pass under the centre-tap pad, so the opening is drawn 1.46 mm wider. The opening widens at y 116.40 to x 186.95..206.20 (F.Cu: 185.20..207.90, for the
  tabs to C36 and R29) round the chassis island and closes again at y 124.40, so jack pins 12 and 13 and the LED pins stand on ground.
  The rev C shapes were redrawn for the new position, not mirrored.
- **Chassis island** on all four layers: x 187.50..205.70, y 117.20..123.40, with a lobe x 201.50..203.05 up to y 114.40 for J1.10. It holds the two shield
  pins. On F.Cu two tabs reach C36 (west) and R29 (east), which bridge to ground. Ground stays 0.50 mm or more away from it (0.50 mm at the east side, as in rev C).
- **3.3 V**: (a) from J2.14 east on F.Cu (0.8 mm wide, y 76.36) past C12 and C6 to two vias at (195.55, 76.36) and (194.85, 76.36), then south on B.Cu
  (0.8 mm, x 195.55, TP1 at y 88.00) to two vias at (195.55, 97.75) and (195.55, 98.35) at the top of the strip `V33_CIN_F`, which carries C22, C20, C2 and
  ends on pins 29 and 28. (b) from the J2.14 pin on B.Cu (0.5 mm) south on x 186.60: vias to R32 and R33, a branch to R31, then east on y 110.75 to a via
  at (192.40, 109.85) for C24 and pin 40. (c) from J3.23 on B.Cu (0.5 mm) south on x 206.60 to a via at (205.00, 106.30) for R20/R21 and on to a via at
  (199.80, 108.10) for C9, C16, C37 and pin 11. A short F.Cu track from the trunk feeds R24 and R34.
- **1.0 V**: REG_OUT copper `REG_OUT_F` from pin 30 into L1 pad 1; `V10_COUT_F` joins L1 pad 2, C21 and C23 and two vias. From there one B.Cu track
  (0.5 mm, y 99.60, TP5 at x 192.20) runs east to a via at (199.60, 101.40) between C13 and C17 (pin 21), continues (0.4 mm) south on x 199.00 under the
  PHY's east pad row to a via at (199.00, 109.20) for C7 (pin 8), west on y 109.40 to a via at (195.00, 109.40) for C3 (pin 3), and north-west to a via at
  (192.45, 106.20) for C10 (pin 38).

Supply and ground tracks and vias as drawn (net, layer, width, points):
''')
W('```')
for t in plan['tracks']:
    if t.get('role', '') == '' and (sh(t['net']) in ('VDD_3V3', 'VDD_1V0', 'GND') or 'REG' in t['net'] or 'CT' in t['net'] or 'RSET' in t['net'] or 'R22' in t['net']):
        W(f"{sh(t['net'])} {t['layer']} w{t['width']:g}: " + ' '.join(f'({x:g}, {y:g})' for x, y in t['points']))
for netname in ('VDD_3V3', 'VDD_1V0', 'GND'):
    W(f"vias {netname}: " + ' '.join(f"({v['x']:g}, {v['y']:g})" for v in plan['vias'] if sh(v['net']) == netname))
W('```')
W('''
Every ground pad of an SMD part has its own via or a track to one, so nothing depends on the F.Cu pour reaching it. The PHY's exposed pad uses the nine
vias of its footprint.

## 8. Crystal and slow nets

All of these are drawn and checked like the lanes (0.15 mm wide). They can be re-routed freely; the paths below show that a free path exists.

- **XI** 9.06 mm: pin 36 west on y 105.20 between the crystal's pads into X1 pad 1, then north to C14. **XO** 4.61 mm: pin 37 west on y 105.60 into X1 pad 3,
  plus 2.23 mm on to C18. Both crystal ground pads have a via.
- **MDIO, MDC**: pins 14, 13 east to a via each with the pull-up R21, R20 right behind it; B.Cu north on x 202.20 and 201.55 to J3.3 and J3.1.
- **RESET**: pin 12 to a via at (200.75, 106.65); B.Cu north on x 200.75, west on y 67.47 to J2.8. R34 at the pin.
- **INT**: pin 31 to a via at (193.40, 102.55); B.Cu west and north on x 189.30, west on y 70.01 between the J2 pin rows, north between the two J2 columns
  and into J2.6. R24 at the pin.
- **LED0, LED1, LED2**: pins 32-34 to a via each in the pocket west of the PHY; B.Cu west under the crystal and south; a second via each at
  (187.45, 108.00 / 108.70 / 109.40); F.Cu to R31, R35+R23, R36+R27. From R23 and R27 two F.Cu tracks run round the west and south of the jack to J1.11 and J1.14.
- **Centre tap**: C4 pad 2 to J1.1 by 2.9 mm of F.Cu.
''')
W('```')
for t in plan['tracks']:
    if t.get('role') in ('slow', 'xtal'):
        W(f"{sh(t['net'])} {t['layer']}: " + ' '.join(f'({x:g}, {y:g})' for x, y in t['points']))
W("vias: " + ' '.join(f"{sh(v['net'])} ({v['x']:g}, {v['y']:g})" for v in plan['vias'] if sh(v['net']) not in ('VDD_3V3', 'VDD_1V0', 'GND')))
W('```')
open(os.path.join(H, 'plan_part1.md'), 'w').write('\n'.join(o) + '\n')
print('part 1 written,', len(o), 'lines')
