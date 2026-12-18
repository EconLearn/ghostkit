"""ghostkit known-answer self-test: make synthetic neighbours = the target shifted along its own normal by +k and -k vx,
run ghostkit's distance code, and check the measured signed offset recovers +k / -k. Also: target v itself = 0 vx.
  python3 selftest.py data/PHerc1447_w060    -> prints PASS / FAIL per shift; exit code 0 on PASS
"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ghostkit import load, normals, dense_tree
d = sys.argv[1]; G, V = load(d); N = normals(G); P = G[V]; ok = True
for k in (0, 4, 12, -12):
    H = G + k * N; H[~V] = 0
    t, Q, _ = dense_tree(H, V); dist, j = t.query(P); s = np.einsum('ij,ij->i', Q[j] - P, N[V])
    core = np.zeros_like(V); core[5:-5, 5:-5] = True; m = core[V]       # ignore the mesh rim (normals are one-sided there)
    med, p90 = float(np.median(s[m])), float(np.percentile(np.abs(s[m] - k), 90))
    good = abs(med - k) <= 0.5 and p90 <= 1.5
    ok &= good; print(f'shift {k:+3d} vx: measured signed median {med:+.2f}, |err| p90 {p90:.2f} vx -> {"PASS" if good else "FAIL"}')
print('SELFTEST', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
