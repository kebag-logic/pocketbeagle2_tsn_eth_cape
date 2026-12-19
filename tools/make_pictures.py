"""3D and routing pictures of the board for the README: res/images/pocketbeagle2_<rev>_<date>_<view>.png
Needs kicad-cli (KiCad 10), rsvg-convert and ImageMagick.  usage: make_pictures.py revC 20261217"""
import os, subprocess, sys, tempfile

PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(PRJ, "pocketbeagle2_ethernet_cap.kicad_pcb")
rev, date = sys.argv[1:3]
name = lambda view: os.path.join(PRJ, "res", "images", f"pocketbeagle2_{rev}_{date}_{view}.png")
VIEWS = {
    "front_PCB": ["--side", "top", "--zoom", "0.8", "-w", "1400", "-h", "1800"],
    "front_angled_PCB": ["--side", "top", "--perspective", "--rotate", "-50,0,-30", "--zoom", "0.75", "-w", "2000", "-h", "1500"],
    "side_PCB": ["--side", "top", "--perspective", "--rotate", "-78,0,-60", "--zoom", "0.7", "-w", "2000", "-h", "1300"],
    "back_PCB": ["--side", "bottom", "--zoom", "0.8", "-w", "1400", "-h", "1800"],
}
for view, opt in VIEWS.items():
    subprocess.run(["kicad-cli", "pcb", "render", "-D", f"KL_LIB={PRJ}/kebag_logic_kicad_library", "--quality", "high",
                    "--background", "opaque", *opt, "-o", name(view), PCB], check=True, stdout=subprocess.DEVNULL)
    print(name(view))
with tempfile.TemporaryDirectory() as d:                      # routing: front and back copper side by side, seen from the front
    out = []
    for layer in ("F.Cu", "B.Cu"):
        svg = os.path.join(d, layer + ".svg")
        subprocess.run(["kicad-cli", "pcb", "export", "svg", "-l", f"{layer},Edge.Cuts", "--mode-single", "--page-size-mode", "2",
                        "--exclude-drawing-sheet", "-o", svg, PCB], check=True, stdout=subprocess.DEVNULL)
        out.append(svg[:-3] + "png")
        subprocess.run(["rsvg-convert", "-w", "1100", "-b", "white", svg, "-o", out[-1]], check=True)
    subprocess.run(["magick", *out, "-bordercolor", "white", "-border", "25", "+append", name("route_PCB")], check=True)
    print(name("route_PCB"))
