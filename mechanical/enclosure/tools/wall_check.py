"""Thinnest walls of an STL: shoot a ray inward from surface samples, report the distance to the opposite face.
  cadenv/bin/python wall_check.py part.stl [limit_mm]     (only near-parallel opposite faces count, so edges do not)"""
import sys
import numpy as np
raw = open(sys.argv[1], 'rb').read()
lim = float(sys.argv[2]) if len(sys.argv) > 2 else 0.8
n = int.from_bytes(raw[80:84], 'little')
t = np.frombuffer(raw, dtype=np.dtype([('f', '<f4', 12), ('a', '<u2')]), offset=84, count=n)['f'].reshape(-1, 4, 3)[:, 1:].astype(float)
e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
nr = np.cross(e1, e2); ar = np.linalg.norm(nr, axis=1); ok = ar > 1e-9
t, e1, e2, nr, ar = t[ok], e1[ok], e2[ok], nr[ok] / ar[ok, None], ar[ok]
rng = np.random.default_rng(0)
k = rng.choice(len(t), 6000, p=ar / ar.sum())
u, v = rng.random(6000), rng.random(6000); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]
pts = t[k, 0] + u[:, None] * e1[k] + v[:, None] * e2[k]
out = []
for p, i in zip(pts, k):
    d = -nr[i]; h = np.cross(d, e2); det = (e1 * h).sum(1)
    with np.errstate(all='ignore'):
        s = p - t[:, 0]; a = (s * h).sum(1) / det; q = np.cross(s, e1); b = (q @ d) / det; r = (e2 * q).sum(1) / det
        m = (np.abs(det) > 1e-12) & (a >= 0) & (b >= 0) & (a + b <= 1) & (r > 1e-3)
    if m.any():
        j = np.where(m)[0][np.argmin(r[m])]
        if nr[j] @ nr[i] < -0.9:
            out.append((r[j], *p))
out = np.array(sorted(out)); thin = out[out[:, 0] < lim - 0.01]
print(f"{sys.argv[1]}: thinnest {out[0, 0]:.2f} mm, {len(thin)} of {len(out)} samples under {lim}")
for r in thin[:: max(1, len(thin) // 8)]: print("   %.2f mm at print xyz %.1f %.1f %.1f" % tuple(r))
