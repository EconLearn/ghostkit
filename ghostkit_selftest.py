"""ghostkit known-answer self-test: make synthetic neighbours = the target shifted along its own normal by +k and -k vx,
run ghostkit's distance code, and check the measured signed offset recovers +k / -k. Also: target v itself = 0 vx.
  ghostkit-selftest data/PHerc1447/PHerc1447_w060    -> prints PASS / FAIL per shift; exit code 0 on PASS
Without an argument it runs on a built-in synthetic curved sheet (no download needed).
"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ghostkit import load, normals, Surface

def synthetic(rows=80, cols=120, step=20.0):
    r, c = np.mgrid[0:rows, 0:cols].astype(float); x, y = c * step, r * step
    G = np.stack([1000 + x, 1000 + y, 1000 + 60 * np.sin(x / 500) + 30 * np.cos(y / 400)], -1)
    return G, np.ones(G.shape[:2], bool)

def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    if a and a[0] in ('-h', '--help'): print(__doc__); return 0
    if a: G, V = load(a[0]); print('surface', a[0])
    else: G, V = synthetic(); print('surface: built-in synthetic sheet (give a tifxyz folder to test on a real one)')
    N = normals(G); P = G[V]; ok = True
    for k in (0, 4, 12, -12):
        H = G + k * N; H[~V] = 0
        dist, X, _ = Surface(H, V).query(P); s = np.einsum('ij,ij->i', X - P, N[V])
        core = np.zeros_like(V); core[5:-5, 5:-5] = True; m = core[V]       # ignore the mesh rim (normals are one-sided there)
        med, p90 = float(np.median(s[m])), float(np.percentile(np.abs(s[m] - k), 90))
        good = abs(med - k) <= 0.5 and p90 <= 1.5
        ok &= good; print(f'shift {k:+3d} vx: measured signed median {med:+.2f}, |err| p90 {p90:.2f} vx -> {"PASS" if good else "FAIL"}')
    print('SELFTEST', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1

if __name__ == '__main__': sys.exit(main())
