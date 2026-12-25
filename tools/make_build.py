"""Build every manufacturing output into build/<revision>/ from the committed schematic and board.

  fabrication  Gerbers + Excellon drill (and the zip to upload to JLCPCB), IPC-D-356 netlist
  assembly     JLCPCB BOM (LCSC #), CPL (pick & place), full BOM with all distributors, assembly drawing
  docs         schematic PDF, 3D STEP of the assembled cape, DRC report

Needs kicad-cli (KiCad 10); the assembly drawing also needs shapely and rsvg-convert.
Usage: python tools/make_build.py [--no-step]"""
import csv, os, re, shutil, subprocess, sys, zipfile, collections

PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "pocketbeagle2_ethernet_cap"
PCB = os.path.join(PRJ, f"{NAME}.kicad_pcb")
SCH = os.path.join(PRJ, f"{NAME}.kicad_sch")
PRO = os.path.join(PRJ, f"{NAME}.kicad_pro")
REV = "rev.D"              # folder of the revision on this branch; the folders of older revisions are never rewritten
OUT = os.environ.get("BUILD_OUT", os.path.join(PRJ, "build", REV))
FAB, ASM, DOC = (os.path.join(OUT, d) for d in ("fabrication", "assembly", "docs"))
KL = ["-D", f"KL_LIB={PRJ}/kebag_logic_kicad_library"]
NOT_ASSEMBLED = {"U1", "J2", "J3"}   # PB2 module plugs onto J2/J3; the headers are hand-soldered (rev D: same side as the
                                     # parts, so JLC can fit them single-sided if wanted). JLC fits J1
# JLCPCB rotation corrections per footprint (their part model orientation differs from the KiCad footprint),
# degrees CCW, checked against the JLC placement preview (pin-1 dot / cathode bar vs the board's pin-1 marks)
ROT_FIX = [
    (r"^18x02_2\.54mm_Header", 90),     # HC-PZ254-11.5L-2x18PZ model drawn horizontal, headers run vertical
    (r"^HTQFP-", 270),                  # U2 DP83867: JLC pin 1 one corner clockwise of KiCad's
    (r"^SOT-23", 180),                  # Q1-Q3 (SOT-23), U3/U4 (SOT-23-5)
    (r"^ECS-2520MV", 270),              # Y1 oscillator (rev B)
    (r"^HanRun_HR911130A", 180),       # J1: LCSC's footprint has the plug opening up, ours has it down
    (r"^VQFN-48", 270),                 # U2 on rev C: JLC preview showed pin 1 one corner off (2026-12-17)
    (r"^QFN-40", 270),                  # U2 RTL8211F on rev D: from the community JLC rotation table, NOT yet seen in the preview
    # rev C: U2, U3, U4, X1 and J1 compared pin by pin with LCSC's own footprints on 2026-12-17
]


HEADERS = {"J2", "J3"}               # a second BOM/CPL pair, *_with_headers.csv, has JLC fit them too


def rot_fix(package):
    for pat, deg in ROT_FIX:
        if re.match(pat, package):
            return deg
    return 0
LAYERS = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"
nat = lambda s: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]


def run(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout, r.stderr); raise SystemExit(f"failed: {' '.join(a)}")
    return r.stdout


def restore_pro(before):
    """kicad-cli must not leave the project file modified: put back what was there before the build"""
    if open(PRO, "rb").read() != before:
        open(PRO, "wb").write(before)


def single_holes(path):
    """U1 (the PocketBeagle) and the headers J2/J3 share their 72 holes, KiCad lists them twice: keep the first of each"""
    tool, seen, out, n = None, set(), [], 0
    for line in open(path):
        if re.match(r"T\d+\s*$", line):
            tool = line.strip()
        elif re.match(r"X-?[\d.]+Y-?[\d.]+\s*$", line):
            if (tool, line.strip()) in seen:
                n += 1
                continue
            seen.add((tool, line.strip()))
        out.append(line)
    open(path, "w").writelines(out)
    return n


def fabrication():
    g = os.path.join(FAB, "gerber")
    shutil.rmtree(g, ignore_errors=True); os.makedirs(g)
    run("kicad-cli", "pcb", "export", "gerbers", "--layers", LAYERS, "--subtract-soldermask", "--check-zones",
        "--no-netlist", *KL, "-o", g + "/", PCB)
    run("kicad-cli", "pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th", "--generate-map",
        "--map-format", "gerberx2", "-u", "mm", "-o", g + "/", PCB)
    print("drill: repeated holes removed:", single_holes(os.path.join(g, f"{NAME}-PTH.drl")))
    z = os.path.join(FAB, f"{NAME}_gerber.zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        for n in sorted(os.listdir(g)):
            f.write(os.path.join(g, n), n)
    run("kicad-cli", "pcb", "export", "ipcd356", "-o", os.path.join(FAB, f"{NAME}.ipc"), PCB)
    print("fabrication:", len(os.listdir(g)), "gerber/drill files, zip, IPC-D-356")


def boms(fitted=frozenset()):
    """fitted: parts of NOT_ASSEMBLED that JLC fits in this variant; its files get the suffix _with_headers"""
    skip, sfx = NOT_ASSEMBLED - fitted, "_with_headers" if fitted else ""
    raw = os.path.join(ASM, "bom_raw.csv")
    run("kicad-cli", "sch", "export", "bom", "--fields",
        "Reference,Value,Footprint,MPN,MANUFACTURER,Manufacturer,LCSC,Digikey,Mouser,${DNP},${EXCLUDE_FROM_BOM}",
        "--labels", "Ref,Value,Footprint,MPN,MFR1,MFR2,LCSC,Digikey,Mouser,DNP,EXCL", "--group-by", "",
        "--ref-range-delimiter", "", "-o", raw, SCH)
    rows = list(csv.DictReader(open(raw)))
    os.remove(raw)
    jlc, full, skipped = collections.OrderedDict(), collections.OrderedDict(), []
    for r in rows:
        ref, fp = r["Ref"], r["Footprint"].split(":")[-1]
        if r["DNP"] or r["EXCL"]:
            continue
        mfr = r["MFR1"] or r["MFR2"]
        full.setdefault((r["Value"], mfr, r["MPN"], fp, r["LCSC"], r["Digikey"], r["Mouser"]), []).append(ref)
        if ref in skip or ref.startswith("TP"):
            skipped.append(ref); continue
        jlc.setdefault((r["Value"], r["MPN"], fp, r["LCSC"]), []).append(ref)
    path = os.path.join(ASM, f"{NAME}_bom_jlcpcb{sfx}.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "Manufacturer Part", "Quantity"])
        for (val, mpn, fp, lcsc), refs in sorted(jlc.items(), key=lambda kv: nat(kv[1][0])):
            refs.sort(key=nat); w.writerow([val, ",".join(refs), fp, lcsc, mpn, len(refs)])
    if fitted:
        print("assembly: JLC BOM with headers", len(jlc), "lines; not assembled:", sorted(set(skipped), key=nat))
        return {r for g in jlc.values() for r in g}
    path2 = os.path.join(ASM, f"{NAME}_bom_full.csv")
    with open(path2, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Quantity", "Value", "Manufacturer", "MPN", "Footprint", "LCSC", "Digikey", "Mouser",
                    "Assembled by JLCPCB"])
        for (val, mfr, mpn, fp, lcsc, dk, mo), refs in sorted(full.items(), key=lambda kv: nat(kv[1][0])):
            refs.sort(key=nat)
            asm = "no" if all(r in NOT_ASSEMBLED or r.startswith("TP") for r in refs) else "yes"
            w.writerow([",".join(refs), len(refs), val, mfr, mpn, fp, lcsc, dk, mo, asm])
    print("assembly: JLC BOM", len(jlc), "lines, full BOM", len(full), "lines; not assembled:", sorted(set(skipped), key=nat))
    return {r for g in jlc.values() for r in g}


def pad_centres():
    """part centre = middle of the pad extents (KiCad THT footprints, e.g. pin headers, put the origin on pin 1;
    JLCPCB places the part's centre on the CPL coordinate)"""
    sys.path.insert(0, os.path.join(PRJ, "tools", "respin"))
    from model import load
    pads, _, _ = load(PCB)
    ext = {}
    for p in pads:
        if not p.num:
            continue                                  # mounting pegs / NPTH
        x, y = p.center
        e = ext.setdefault(p.ref, [x, y, x, y])
        e[0], e[1], e[2], e[3] = min(e[0], x), min(e[1], y), max(e[2], x), max(e[3], y)
    return {r: ((e[0] + e[2]) / 2, (e[1] + e[3]) / 2) for r, e in ext.items()}


def cpl(refs, sfx=""):
    raw = os.path.join(ASM, "pos_raw.csv")
    run("kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both", "-o", raw, PCB)
    rows = list(csv.DictReader(open(raw)))
    os.remove(raw)
    centres = pad_centres()
    path = os.path.join(ASM, f"{NAME}_cpl_jlcpcb{sfx}.csv")
    n, moved = 0, []
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for r in sorted(rows, key=lambda r: nat(r["Ref"])):
            if r["Ref"] not in refs:
                continue
            x, y = float(r["PosX"]), float(r["PosY"])      # pos file: Y up (negated board Y)
            cx, cy = centres[r["Ref"]]
            if abs(cx - x) > 0.05 or abs(-cy - y) > 0.05:
                moved.append(f'{r["Ref"]} ({x:.2f},{y:.2f})->({cx:.2f},{-cy:.2f})')
                x, y = cx, -cy
            rot = (float(r["Rot"]) + rot_fix(r["Package"])) % 360
            w.writerow([r["Ref"], f"{x:.4f}mm", f"{y:.4f}mm", "Top" if r["Side"] == "top" else "Bottom",
                        f"{rot:.1f}"]); n += 1
    print("assembly: CPL", n, "placements; centred off-origin parts:", moved)


def drawing():
    sys.path[:0] = [os.path.join(PRJ, "tools", "respin"), os.path.join(PRJ, "tools", "respin", "topside")]
    try:
        out = os.path.join(ASM, f"{NAME}_assembly.pdf")
        subprocess.run([sys.executable, os.path.join(PRJ, "tools", "respin", "topside", "asm_drawing.py"), out],
                       check=True, env={**os.environ, "PYTHONPATH": os.pathsep.join(sys.path[:2])})
    except Exception as e:
        print("assembly drawing skipped:", e)


def docs(step=True):
    os.makedirs(DOC, exist_ok=True)
    run("kicad-cli", "sch", "export", "pdf", "-o", os.path.join(DOC, f"{NAME}_schematic.pdf"), SCH)
    run("kicad-cli", "pcb", "drc", "--format", "report", "--severity-all", "--refill-zones", "--schematic-parity",
        "-o", os.path.join(DOC, f"{NAME}_drc.rpt"), PCB)
    if step:
        # the assembled cape without the PocketBeagle 2 module (U1) on top
        run("kicad-cli", "pcb", "export", "step", "--force", "--subst-models", *KL,
            "--component-filter", "C*,R*,L*,D*,Q*,U2,U3,U4,X1,J*",
            "-o", os.path.join(DOC, f"{NAME}_cape.step"), PCB)
    print("docs: schematic PDF, DRC report" + (", STEP" if step else ""))


if __name__ == "__main__":
    pro = open(PRO, "rb").read()
    for d in (FAB, ASM, DOC):
        os.makedirs(d, exist_ok=True)
    try:
        fabrication()
        cpl(boms())
        cpl(boms(HEADERS), "_with_headers")
        drawing()
        docs(step="--no-step" not in sys.argv)
    finally:
        restore_pro(pro)
