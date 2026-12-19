"""Place the lid posts on the PB2 top: maximise the sideways clearance to everything that rises above the PB2 top."""
import math
import numpy as np
from build123d import import_step, Axis
b = import_step("board_full.step")
pb2 = [s for s in b.shells() if (lambda q: q.size.X > 30 and q.size.Y > 50 and 12.5 < q.min.Z < 12.7 and q.max.Z > 14)(s.bounding_box())][0]
top = max(pb2.faces(), key=lambda f: f.center().Z if f.area > 1000 else -1e9)
ztop = top.center().Z
R = np.array([[q.min.X, q.min.Y, q.max.X, q.max.Y] for q in (s.bounding_box() for s in b.solids())
              if q.max.Z > ztop + 0.05 and q.min.Z > 1.7])
print("PB2 top z %.3f; %d things rise above it (headers, USB-C and parts included)" % (ztop, len(R)))
def clear(x, y, r):
    dx = np.maximum.reduce([R[:, 0] - x, np.zeros(len(R)), x - R[:, 2]])
    dy = np.maximum.reduce([R[:, 1] - y, np.zeros(len(R)), y - R[:, 3]])
    return float(np.min(np.hypot(dx, dy))) - r
def on_board(x, y):
    return len(top.find_intersection_points(Axis((x, y, 20), (0, 0, -1)))) > 0
for r in (1.25, 1.0):
    picked = []
    for qx in (1, -1):
        for qy in (1, -1):
            cands = sorted(((clear(x, y, r), x, y) for x in qx * (5 + np.arange(52) * 0.25) for y in qy * (15 + np.arange(52) * 0.25)), reverse=True)
            found = None
            for c, x, y in cands:
                if c < 0.4: break
                if all(on_board(x + (r + 0.4) * math.cos(a), y + (r + 0.4) * math.sin(a)) for a in np.arange(16) * math.pi / 8):
                    found = (round(float(x), 2), round(float(y), 2), round(c, 2)); break
            picked.append(found)
    print("r=%.2f:" % r, picked)
