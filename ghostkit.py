"""ghostkit.py: neighbour-wrap ghost / layer-stack check for one tifxyz surface (any scroll).

Question it answers: at a spot on a TARGET surface, which other surfaces (neighbouring wraps) lie close enough that a rendered
slab around the target can pick up their ink ("ghosts"), and is that closeness real or fit noise?

  python3 ghostkit.py --target DIR --neighbours DIR [DIR ...] --out OUTDIR [--spots r,c ...] [--ct ZARR_URL --level 1]

Outputs in OUTDIR:
  dist_map.png / dist_map.npz : per target node, distance (vx) to the nearest neighbour surface, plus the SIGNED offset along
                                the target normal (+ = normal side); the share of nodes within 10 / 15 vx.
  spots.txt                   : per spot, the fit-noise grid (signed offset of each neighbour on a +-R node grid) and a verdict:
                                STABLE (|median| >= 6 vx and p10-p90 spread <= 0.5 x |median|), CONTACT (|median| < 6 vx: the surfaces touch
                                here, so renders sample the same voxels and a similar image proves nothing) or WOBBLY (spread
                                > 0.5 x |median|: fit noise, settle it with a same-spot read).
  spot_<i>.png                : same-spot CT crops (raw CT on each surface, at the 3D-nearest point to the spot), if --ct is
                                given. CT chunks are streamed into memory, never written to disk. Raw uint8 zarr v2 is read
                                natively; compressed zarr (e.g. blosc) needs `pip install numcodecs`.
Conventions: tifxyz grids with x/y/z.tif, scale in meta.json (node step = 1/scale vx), invalid nodes z <= 0 or non-finite.
Spot = (row, col) in TARGET grid nodes. Distances are exact 3D distances to the neighbour surface as a triangle mesh (each
valid grid cell = 2 triangles; versions before 0.3 used a 4x-densified point cloud, which reads small gaps ~0.5 vx too large).
Design notes: a one-point near-contact is usually two fits crossing, so verdicts use a grid of offsets, not a single point;
the true node spacing is measured from the mesh, never assumed from meta.json.
"""
import argparse, json, os, time, urllib.request, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import zoom, map_coordinates
from scipy.spatial import cKDTree

def load(d):
    miss = [f'{c}.tif' for c in 'xyz' if not os.path.isfile(f'{d}/{c}.tif')]
    if miss: raise SystemExit(f'{d}: not a tifxyz folder (missing {", ".join(miss)}). Check the path; the demo meshes come from fetch_demo.py.')
    G = np.stack([np.array(Image.open(f'{d}/{c}.tif')).astype(np.float64) for c in 'xyz'], -1)
    V = (G[..., 2] > 0) & np.isfinite(G).all(-1)
    return G, V

def normals(G):
    n = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)

def dense_tree(G, V, k=4):  # legacy (<= 0.2): 4x-densified point cloud; overestimates small gaps. Kept for comparison only.
    Gd = np.stack([zoom(np.where(V, G[..., i], 0), k, order=1) for i in range(3)], -1); Vd = zoom(V.astype(np.uint8), k, order=0) > 0
    P = Gd[Vd].astype(np.float32); return cKDTree(P), P, np.argwhere(Vd) / k

def _closest_on_triangles(P, A, B, C):
    """Closest point to P on triangle ABC, row-wise (Ericson, Real-Time Collision Detection 5.1.5). Returns the point and its
    barycentric weights (wa, wb, wc)."""
    ab, ac = B - A, C - A; ap, bp, cp = P - A, P - B, P - C
    dot = lambda u, v: np.einsum('...i,...i->...', u, v)
    d1, d2, d3, d4, d5, d6 = dot(ab, ap), dot(ac, ap), dot(ab, bp), dot(ac, bp), dot(ab, cp), dot(ac, cp)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    den = va + vb + vc; den = np.where(np.abs(den) > 1e-12, den, 1e-12)
    W = np.stack([1 - (vb + vc) / den, vb / den, vc / den], -1)             # interior (the default)
    done = np.zeros(d1.shape, bool)
    def put(m, wa, wb, wc):
        nonlocal done
        m = m & ~done; W[m] = np.stack([wa, wb, wc], -1)[m]; done |= m
    one, zero = np.ones_like(d1), np.zeros_like(d1)
    put((d1 <= 0) & (d2 <= 0), one, zero, zero)                                                    # vertex A
    put((d3 >= 0) & (d4 <= d3), zero, one, zero)                                                   # vertex B
    t = d1 / np.where(d1 - d3 != 0, d1 - d3, 1); put((vc <= 0) & (d1 >= 0) & (d3 <= 0), 1 - t, t, zero)   # edge AB
    put((d6 >= 0) & (d5 <= d6), zero, zero, one)                                                   # vertex C
    t = d2 / np.where(d2 - d6 != 0, d2 - d6, 1); put((vb <= 0) & (d2 >= 0) & (d6 <= 0), 1 - t, zero, t)   # edge AC
    e1, e2 = d4 - d3, d5 - d6; t = e1 / np.where(e1 + e2 != 0, e1 + e2, 1)
    put((va <= 0) & (e1 >= 0) & (e2 >= 0), zero, 1 - t, t)                                          # edge BC
    X = W[..., :1] * A + W[..., 1:2] * B + W[..., 2:] * C
    return X, W

class Surface:
    """A tifxyz surface as a triangle mesh, for EXACT point-to-surface distances (no densifying).

    Each grid cell with 4 valid corners is two triangles; a cell with 3 valid corners is the one triangle they span. Triangles
    with an edge longer than `tear` x the measured node step span a mesh tear and are dropped. A valid node with no triangle
    counts as a point. query(P) checks every triangle that touches one of the k nearest valid nodes.
    Returns (distance, closest point xyz, fractional grid (row, col) of that point)."""
    def __init__(self, G, V, k=8, tear=2.0):
        self.G, self.V, self.k = G, V, k
        rc = np.argwhere(V); self.rc = rc.astype(np.float64); self.X = G[V].astype(np.float64)
        I = np.full(V.shape, -1, np.int64); I[V] = np.arange(len(rc))
        a, b, c, d = I[:-1, :-1], I[:-1, 1:], I[1:, :-1], I[1:, 1:]
        va, vb, vc, vd = a >= 0, b >= 0, c >= 0, d >= 0
        T = []
        full = va & vb & vc & vd
        T += [np.stack([a[full], b[full], d[full]], -1), np.stack([a[full], d[full], c[full]], -1)]
        for m, tri in (((~va) & vb & vc & vd, (b, d, c)), (va & (~vb) & vc & vd, (a, d, c)),
                       (va & vb & (~vc) & vd, (a, b, d)), (va & vb & vc & (~vd), (a, b, c))):
            T.append(np.stack([t[m] for t in tri], -1))
        T = np.concatenate(T).reshape(-1, 3)
        if len(T):                                  # a cell spanning a mesh tear is not surface: drop triangles with an edge > tear x node step
            step = max(node_spacing(G, V)) if (V[:, 1:] & V[:, :-1]).any() and (V[1:] & V[:-1]).any() else np.inf
            E = np.stack([np.linalg.norm(self.X[T[:, i]] - self.X[T[:, (i + 1) % 3]], axis=-1) for i in range(3)], -1).max(-1)
            T = T[E <= tear * step]
        self.T = T
        node, tri = self.T.ravel(), np.repeat(np.arange(len(self.T)), 3)         # incident triangles per node, padded with -1
        o = np.argsort(node, kind='stable'); node, tri = node[o], tri[o]
        start = np.searchsorted(node, np.arange(len(rc))); slot = np.arange(len(node)) - start[node]
        self.inc = np.full((len(rc), max(int(slot.max()) + 1, 1) if len(node) else 1), -1, np.int64); self.inc[node, slot] = tri
        self.tree = cKDTree(self.X)
    def query(self, P, chunk=4000):
        P = np.asarray(P, np.float64); single = P.ndim == 1; P = P.reshape(-1, 3)
        if not len(P): return np.zeros(0), np.zeros((0, 3)), np.zeros((0, 2))
        k = min(self.k, len(self.X)); dn, jn = self.tree.query(P, k=k)
        dn, jn = dn.reshape(len(P), -1), jn.reshape(len(P), -1)
        D, X, RC = dn[:, 0].copy(), self.X[jn[:, 0]].copy(), self.rc[jn[:, 0]].copy()      # nearest node (exact for isolated nodes)
        for s in range(0, len(P), chunk):
            e = min(s + chunk, len(P)); cand = self.inc[jn[s:e]].reshape(e - s, -1)
            ok = cand >= 0
            if not ok.any(): continue
            tri = self.T[np.where(ok, cand, 0)]                                       # (n, m, 3) node indices
            Q, W = _closest_on_triangles(P[s:e, None, :], self.X[tri[..., 0]], self.X[tri[..., 1]], self.X[tri[..., 2]])
            dist = np.where(ok, np.linalg.norm(Q - P[s:e, None, :], axis=-1), np.inf)
            i = np.argmin(dist, 1); r = np.arange(e - s); best = dist[r, i]; b = best < D[s:e]
            D[s:e][b] = best[b]; X[s:e][b] = Q[r, i][b]
            rcb = np.einsum('nj,njk->nk', W[r, i], self.rc[tri[r, i]]); RC[s:e][b] = rcb[b]
        return (D[0], X[0], RC[0]) if single else (D, X, RC)

def node_spacing(G, V):
    dx = np.linalg.norm(np.diff(G, axis=1), axis=-1)[V[:, 1:] & V[:, :-1]]; dy = np.linalg.norm(np.diff(G, axis=0), axis=-1)[V[1:] & V[:-1]]
    return float(np.median(dx)), float(np.median(dy))

class CT:
    """Streams uint8 zarr v2 chunks (no compressor, '/' separator), as on the Vesuvius open-data bucket. Memory only."""
    def __init__(self, url, level):
        self.u = url.rstrip('/') + f'/{level}'; self.s = 2 ** level
        a = json.load(urllib.request.urlopen(urllib.request.Request(self.u + '/.zarray', headers={'User-Agent': 'ghostkit'}), timeout=60))
        assert a['dtype'] == '|u1', 'ghostkit reads uint8 zarr volumes'
        self.codec = None
        if a['compressor'] is not None:
            try: import numcodecs; self.codec = numcodecs.get_codec(a['compressor'])
            except ImportError: raise SystemExit('this CT volume is compressed (%s): run `pip install numcodecs`, then repeat the command (or leave out --ct)' % a['compressor'].get('id'))
        self.sep = a.get('dimension_separator', '.') or '.'
        self.shape, self.ch, self.cache = a['shape'], a['chunks'][0], {}
    def _chunk(self, k):
        if k not in self.cache:
            try:
                b = urllib.request.urlopen(urllib.request.Request(self.u + '/' + self.sep.join(map(str, k)), headers={'User-Agent': 'ghostkit'}), timeout=60).read()
                if self.codec is not None: b = self.codec.decode(b)
                self.cache[k] = np.frombuffer(b, np.uint8).reshape(self.ch, self.ch, self.ch)
            except Exception: self.cache[k] = np.zeros((self.ch,) * 3, np.uint8)   # missing chunk = empty (masked) region
        return self.cache[k]
    def sample(self, P):  # P (...,3) level-0 xyz -> nearest voxel value at this level
        q = np.round(P[..., ::-1] / self.s).astype(int); keys = {tuple(k) for k in (q // self.ch).reshape(-1, 3)}
        with ThreadPoolExecutor(12) as ex: list(ex.map(self._chunk, keys))
        out = np.zeros(q.shape[:-1], np.uint8); qq = q.reshape(-1, 3)
        for i, (z, y, x) in enumerate(qq): out.flat[i] = self.cache[(z // self.ch, y // self.ch, x // self.ch)][z % self.ch, y % self.ch, x % self.ch]
        return out

def crop_on(G, V, rc, half_nodes, up=8):
    r0, c0 = rc; r = np.linspace(r0 - half_nodes, r0 + half_nodes, 2 * half_nodes * up); c = np.linspace(c0 - half_nodes, c0 + half_nodes, 2 * half_nodes * up)
    R, C = np.meshgrid(r, c, indexing='ij'); ok = (R >= 0) & (R < G.shape[0] - 1) & (C >= 0) & (C < G.shape[1] - 1)
    P = np.stack([map_coordinates(G[..., k], [R.clip(0, G.shape[0] - 1), C.clip(0, G.shape[1] - 1)], order=1) for k in range(3)], -1)
    vm = map_coordinates(V.astype(float), [R.clip(0, G.shape[0] - 1), C.clip(0, G.shape[1] - 1)], order=0) > 0.5
    return P, ok & vm

def _is_tifxyz(d):
    return all(os.path.exists(os.path.join(d, f)) for f in ('x.tif', 'y.tif', 'z.tif'))

def _winding(name):
    import re
    m = re.search(r'(?:^|[^a-z])w(\d{2,4})(?:[^0-9]|$)', name.lower()); return int(m.group(1)) if m else None

def _bbox(G, V):
    P = G[V]; return P.min(0), P.max(0)

def batch(root, out, voxel_um=None, contact_vx=4.0, near_vx=15.0, min_patch_mm2=2.5, pad_vx=30.0, dup_flag_pct=50.0):
    """Per-surface neighbour / duplicate-trace table for every tifxyz folder directly under `root`.

    Neighbours: if every folder name carries a winding label (wNNN), each winding is compared with the windings at
    +-step, where step = 1 if any two labels are consecutive, else 2 (some scrolls publish every other winding).
    Otherwise every other surface whose bounding box overlaps (padded by `pad_vx`) is a neighbour.
    coincident = nearest neighbour <= contact_vx; patch = 8-connected coincident nodes >= min_patch_mm2.
    Duplicates (per pair): for each neighbour b alone, the surface's coincident patches (>= min_patch_mm2) with b are summed;
    dup_of = the b with the largest share, dup_pct = that area / the surface's area (a lower bound), dup_flag = 'DUP' at >= dup_flag_pct (default 50 %): likely the same
    sheet traced twice. Writes out/batch.csv, out/batch.md (one row per surface), out/patches.csv (one row per patch) and
    out/duplicates.csv (flagged surfaces); returns the rows.
    """
    import collections, csv
    from scipy.ndimage import label
    dirs = sorted(d for d in (os.path.join(root, n) for n in os.listdir(root)) if _is_tifxyz(d))
    if len(dirs) < 2: raise SystemExit(f'--batch needs >= 2 tifxyz folders in {root}, found {len(dirs)}')
    names = [os.path.basename(d) for d in dirs]; W = {n: _winding(n) for n in names}
    wind = all(w is not None for w in W.values())
    if wind:
        import re
        prefixes = {re.split(r'(?i)w\d{2,4}', n)[0] for n in names}
        if len(prefixes) > 1: raise SystemExit(f'--batch: {root} mixes surface sets {sorted(prefixes)}; put one scroll / volume per directory')
    ws = sorted(set(W.values())) if wind else []
    step = 1 if wind and any(w + 1 in ws for w in ws) else 2
    def um_for(n):
        if voxel_um: return voxel_um
        m = json.load(open(os.path.join(root, n, 'meta.json')))
        u = m.get('voxelsize') or m.get('voxel_size_um') or 0
        if not u: raise SystemExit('voxel size unknown: pass --voxel-um (e.g. 7.91, 8.64, 9.362)')
        return float(u)
    M = {n: load(os.path.join(root, n)) for n in names}
    BB = {n: (M[n][0][M[n][1]].min(0), M[n][0][M[n][1]].max(0)) for n in names}
    order = sorted(names, key=lambda n: W[n]) if wind else names
    trees, rows, patches = {}, [], []
    def tree(n):
        if n not in trees: trees[n] = Surface(*M[n])
        return trees[n]
    for s in order:
        G, V = M[s]
        if wind:
            nb = [t for t in order if W[t] in (W[s] - step, W[s] + step)]
            for t in list(trees):                       # windings below the current window are never needed again
                if W[t] < W[s] - step: del trees[t]
        else:
            lo, hi = BB[s][0] - pad_vx, BB[s][1] + pad_vx
            nb = [t for t in names if t != s and np.all(BB[t][1] >= lo) and np.all(BB[t][0] <= hi)]
        if not nb or V.sum() < 50:
            rows.append(dict(segment=s, winding=W[s], neighbours='', note='no neighbour' if not nb else 'too small')); continue
        P = G[V]; D = np.full(G.shape[:2], np.inf); Wi = np.full(G.shape[:2], -1)
        pair_masks = {}
        for i, t in enumerate(nb):
            d = tree(t).query(P)[0]; dd = np.full(G.shape[:2], np.inf); dd[V] = d; b = dd < D; D[b] = dd[b]; Wi[b] = i
            pair_masks[t] = (dd <= contact_vx) & V          # coincident with THIS neighbour only (per-pair duplicate share)
        um = um_for(s); sc, sr = node_spacing(G, V); cell_mm2 = sc * sr * (um * 1e-3) ** 2
        v = D[V]; fin = np.isfinite(v); co = (D <= contact_vx) & V; lab, n = label(co, structure=np.ones((3, 3)))
        plist = []
        for k in range(1, n + 1):
            m = lab == k; a = m.sum() * cell_mm2
            if a < min_patch_mm2: continue
            rr, cc = np.argwhere(m).mean(0); xyz = G[m].mean(0); nbi = collections.Counter(Wi[m]).most_common(1)[0][0]
            plist.append(dict(segment=s, winding=W[s], row=round(float(rr), 1), col=round(float(cc), 1), area_mm2=round(float(a), 2),
                              x=round(float(xyz[0]), 1), y=round(float(xyz[1]), 1), z=round(float(xyz[2]), 1), neighbour=nb[nbi]))
        plist.sort(key=lambda p: -p['area_mm2']); patches += plist
        shared = collections.Counter()                     # per pair: a's patches (>= min_patch_mm2) coincident with b alone
        for t, pm in pair_masks.items():
            lab_t, n_t = label(pm, structure=np.ones((3, 3)))
            if n_t:
                sizes = np.bincount(lab_t.ravel())[1:] * cell_mm2
                shared[t] = float(sizes[sizes >= min_patch_mm2].sum())
        area_mm2 = V.sum() * cell_mm2
        dup_of, dup_mm2 = shared.most_common(1)[0] if shared else ('', 0.0)
        dup_pct = round(100 * dup_mm2 / area_mm2, 1) if area_mm2 else 0.0
        rows.append(dict(segment=s, winding=W[s], neighbours=' '.join(str(W[t]) if wind else t for t in nb),
                         area_cm2=round(V.sum() * cell_mm2 / 100, 2), node_vx=f'{sc:.1f}x{sr:.1f}',
                         nearest_median_vx=round(float(np.median(v[fin])), 1) if fin.any() else '',
                         pct_within15=round(float(np.mean(v <= near_vx) * 100), 1), coinc_cm2=round(float(co.sum() * cell_mm2 / 100), 3),
                         coinc_pct=round(float(co.sum() / V.sum() * 100), 2), n_patches=len(plist), largest_mm2=plist[0]['area_mm2'] if plist else 0.0,
                         dup_of=dup_of, dup_shared_mm2=round(dup_mm2, 1), dup_pct=dup_pct, dup_flag='DUP' if dup_pct >= dup_flag_pct else '', note=''))
        r = rows[-1]; print(f"{s}: median {r['nearest_median_vx']} vx, <=15 {r['pct_within15']} %, coincident {r['coinc_cm2']} cm2 ({r['coinc_pct']} %), patches {r['n_patches']}, largest {r['largest_mm2']} mm2", flush=True)
    os.makedirs(out, exist_ok=True)
    cols = ['segment', 'winding', 'neighbours', 'area_cm2', 'node_vx', 'nearest_median_vx', 'pct_within15', 'coinc_cm2', 'coinc_pct', 'n_patches', 'largest_mm2', 'dup_of', 'dup_shared_mm2', 'dup_pct', 'dup_flag', 'note']
    with open(os.path.join(out, 'batch.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, cols, extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    dups = [r for r in rows if r.get('dup_flag')]
    with open(os.path.join(out, 'duplicates.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, ['segment', 'dup_of', 'dup_shared_mm2', 'dup_pct', 'area_cm2'], extrasaction='ignore'); w.writeheader(); w.writerows(dups)
    print(f"{len(dups)} of {len(rows)} surfaces are >= {dup_flag_pct:g} % duplicates of another (dup_flag = DUP)", flush=True)
    pc = ['segment', 'winding', 'row', 'col', 'area_mm2', 'x', 'y', 'z', 'neighbour']
    with open(os.path.join(out, 'patches.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, pc); w.writeheader(); w.writerows(patches)
    with open(os.path.join(out, 'batch.md'), 'w') as f:
        f.write(f"neighbours: {'windings at +-%d' % step if wind else 'bbox overlap (+%g vx)' % pad_vx}; coincident = nearest neighbour <= {contact_vx:g} vx; "
                f"patch = 8-connected coincident nodes >= {min_patch_mm2:g} mm2\n\n| " + ' | '.join(cols) + ' |\n|' + '---|' * len(cols) + '\n')
        for r in rows: f.write('| ' + ' | '.join(str(r.get(c, '')) for c in cols) + ' |\n')
    return rows

def main():
    ap = argparse.ArgumentParser(description='Neighbour-wrap ghost / duplicate-trace check for tifxyz surfaces.')
    ap.add_argument('--target', metavar='DIR', help='tifxyz folder (x.tif, y.tif, z.tif) of the surface to check')
    ap.add_argument('--neighbours', nargs='+', metavar='DIR', help='tifxyz folders of the neighbouring windings')
    ap.add_argument('--out', required=True, metavar='DIR', help='output folder (created if needed)')
    ap.add_argument('--spots', nargs='*', default=[], metavar='ROW,COL', help='target grid nodes to look at closely'); ap.add_argument('--grid', type=int, default=5, help='spot verdicts use a +-GRID node neighbourhood (default 5)')
    ap.add_argument('--ct', metavar='ZARR_URL', help='CT volume the surfaces were traced on: adds same-spot CT crops for --spots'); ap.add_argument('--level', type=int, default=1, help='zarr pyramid level for --ct (default 1 = half resolution)')
    ap.add_argument('--crop_nodes', type=int, default=12, help='half-width of a CT crop in grid nodes (default 12)')
    ap.add_argument('--batch', metavar='DIR', help='table for every tifxyz folder in DIR (adjacent windings by wNNN name, else bbox overlap)')
    ap.add_argument('--voxel-um', type=float, help='voxel size in um for areas (batch mode), if meta.json lacks it')
    ap.add_argument('--mask-contact-vx', type=float, metavar='T', help='also write mask_no_contact.tif: 255 where the node is valid and no other trace is within T voxels, else 0 (same grid as x.tif, so it can serve as a tifxyz mask.tif that excludes coincident regions)')
    a = ap.parse_args()
    if a.batch: batch(a.batch, a.out, a.voxel_um); return
    if not (a.target and a.neighbours): ap.error('--target and --neighbours are required (or use --batch DIR)')
    t0 = time.time(); ct = CT(a.ct, a.level) if a.ct else None        # opened first, so a bad URL or a missing codec fails at once
    G, V = load(a.target); N = normals(G); sp = node_spacing(G, V); P = G[V]
    NB = {os.path.basename(d.rstrip('/')): load(d) for d in a.neighbours}; T = {k: Surface(*v) for k, v in NB.items()}
    D = np.full(G.shape[:2], np.inf); S = np.full(G.shape[:2], np.nan); which = np.full(G.shape[:2], -1)
    for i, (k, t) in enumerate(T.items()):
        d, X, _ = t.query(P); s = np.einsum('ij,ij->i', X - P, N[V]); dd = np.full(G.shape[:2], np.inf); dd[V] = d
        better = dd < D; D[better] = dd[better]; ss = np.full(G.shape[:2], np.nan); ss[V] = s; S[better] = ss[better]; which[better] = i
    v = D[V]; rep = [f'target {a.target}  grid {G.shape[:2]}  measured node spacing cols {sp[0]:.2f} / rows {sp[1]:.2f} vx',
                     f'nearest neighbour: median {np.median(v):.1f} vx; share <= 10 vx {np.mean(v <= 10):.2f}, <= 15 vx {np.mean(v <= 15):.2f}']
    os.makedirs(a.out, exist_ok=True)
    np.savez_compressed(f'{a.out}/dist_map.npz', dist_vx=D.astype(np.float32), signed_vx=S.astype(np.float32), nearest=which, neighbours=list(NB))
    img = np.clip(D / 40 * 255, 0, 255); img[~V] = 0; Image.fromarray(img.astype(np.uint8)).resize((G.shape[1] * 3, G.shape[0] * 3), Image.NEAREST).save(f'{a.out}/dist_map.png')
    if a.mask_contact_vx is not None:
        M = (V & ~(D <= a.mask_contact_vx)).astype(np.uint8) * 255
        Image.fromarray(M).save(f'{a.out}/mask_no_contact.tif')
        print(f'mask_no_contact.tif: {int((M > 0).sum())} of {int(V.sum())} valid nodes kept ({100 * (1 - (M > 0).sum() / max(V.sum(), 1)):.1f} % within {a.mask_contact_vx:g} vx of another trace)')
    F = ImageFont.load_default()
    for fp in ('/System/Library/Fonts/Supplemental/Arial.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 'C:/Windows/Fonts/arial.ttf'):
        try: F = ImageFont.truetype(fp, 16); break
        except Exception: pass
    for si, s in enumerate(a.spots):
        r, c = map(float, s.split(',')); rep.append(f'\nSPOT {si} target node (r {r:.0f}, c {c:.0f})')
        for k, t in T.items():
            grid = []
            for dr in range(-a.grid, a.grid + 1, a.grid // 3 or 1):
                for dc in range(-a.grid, a.grid + 1, a.grid // 3 or 1):
                    rr, cc = int(r + dr), int(c + dc)
                    if 0 <= rr < G.shape[0] and 0 <= cc < G.shape[1] and V[rr, cc]:
                        d, X, _ = t.query(G[rr, cc]); grid.append(float(np.dot(X - G[rr, cc], N[rr, cc])))
            g = np.array(grid); med, spread = (np.median(g), np.percentile(g, 90) - np.percentile(g, 10)) if g.size else (np.nan, np.nan)
            verdict = 'CONTACT' if abs(med) < 6 else ('WOBBLY' if spread > 0.5 * abs(med) else 'STABLE')
            rep.append(f'  {k}: signed offset median {med:+.1f} vx, p10-p90 spread {spread:.1f} vx over {g.size} nodes (+-{a.grid} nodes) -> {verdict}')
        if ct:
            tiles = []; P0, ok0 = crop_on(G, V, (r, c), a.crop_nodes); tiles.append(('target', P0, ok0, 0.0))
            p = np.array([map_coordinates(G[..., k], [[r], [c]], order=1)[0] for k in range(3)])
            for k, t in T.items():
                d, _, rc = t.query(p); G2, V2 = NB[k]; P1, ok1 = crop_on(G2, V2, tuple(rc), a.crop_nodes); tiles.append((k, P1, ok1, d))
            ims = []
            for name, Pp, ok, d in tiles:
                vals = ct.sample(Pp).astype(np.float32); vals[~ok] = 0; w = vals[ok]
                if w.size: vals = np.clip((vals - np.percentile(w, 1)) / max(1, np.percentile(w, 99.5) - np.percentile(w, 1)) * 255, 0, 255)
                im = Image.fromarray(vals.astype(np.uint8)).resize((280, 280)).convert('RGB'); dr = ImageDraw.Draw(im)
                dr.ellipse([132, 132, 148, 148], outline=(255, 60, 60), width=2); dr.text((4, 3), name, fill=(255, 255, 0), font=F); dr.text((4, 260), f'{d:.0f} vx from target', fill=(255, 255, 0), font=F); ims.append(im)
            out = Image.new('RGB', (280 * len(ims), 280), 'white'); [out.paste(m, (280 * i, 0)) for i, m in enumerate(ims)]; out.save(f'{a.out}/spot_{si}.png')
    rep.append(f'\nruntime {time.time() - t0:.0f} s; CT chunks streamed {len(ct.cache) if ct else 0} (memory only)')
    open(f'{a.out}/spots.txt', 'w').write('\n'.join(rep)); print('\n'.join(rep)); print(f'wrote {a.out}/: ' + ', '.join(sorted(os.listdir(a.out))))

if __name__ == '__main__': main()
