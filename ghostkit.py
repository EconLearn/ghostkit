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
Spot = (row, col) in TARGET grid nodes. Distances are 3D nearest points on 4x-densified neighbours (~5 vx node spacing).
Design notes: a one-point near-contact is usually two fits crossing, so verdicts use a grid of offsets, not a single point;
the true node spacing is measured from the mesh, never assumed from meta.json.
"""
import argparse, json, os, time, urllib.request, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import zoom, map_coordinates
from scipy.spatial import cKDTree

def load(d):
    G = np.stack([np.array(Image.open(f'{d}/{c}.tif')).astype(np.float64) for c in 'xyz'], -1)
    V = (G[..., 2] > 0) & np.isfinite(G).all(-1)
    return G, V

def normals(G):
    n = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)

def dense_tree(G, V, k=4):
    Gd = np.stack([zoom(np.where(V, G[..., i], 0), k, order=1) for i in range(3)], -1); Vd = zoom(V.astype(np.uint8), k, order=0) > 0
    P = Gd[Vd]; return cKDTree(P), P, np.argwhere(Vd) / k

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
            except ImportError: raise SystemExit('this zarr is compressed (%s): pip install numcodecs' % a['compressor'].get('id'))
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

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--target', required=True); ap.add_argument('--neighbours', nargs='+', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--spots', nargs='*', default=[]); ap.add_argument('--grid', type=int, default=5)
    ap.add_argument('--ct'); ap.add_argument('--level', type=int, default=1); ap.add_argument('--crop_nodes', type=int, default=12)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); t0 = time.time()
    G, V = load(a.target); N = normals(G); sp = node_spacing(G, V); P = G[V]
    NB = {os.path.basename(d.rstrip('/')): load(d) for d in a.neighbours}; T = {k: dense_tree(*v) for k, v in NB.items()}
    D = np.full(G.shape[:2], np.inf); S = np.full(G.shape[:2], np.nan); which = np.full(G.shape[:2], -1)
    for i, (k, (t, Q, _)) in enumerate(T.items()):
        d, j = t.query(P); s = np.einsum('ij,ij->i', Q[j] - P, N[V]); dd = np.full(G.shape[:2], np.inf); dd[V] = d
        better = dd < D; D[better] = dd[better]; ss = np.full(G.shape[:2], np.nan); ss[V] = s; S[better] = ss[better]; which[better] = i
    v = D[V]; rep = [f'target {a.target}  grid {G.shape[:2]}  measured node spacing cols {sp[0]:.2f} / rows {sp[1]:.2f} vx',
                     f'nearest neighbour: median {np.median(v):.1f} vx; share <= 10 vx {np.mean(v <= 10):.2f}, <= 15 vx {np.mean(v <= 15):.2f}']
    np.savez_compressed(f'{a.out}/dist_map.npz', dist_vx=D.astype(np.float32), signed_vx=S.astype(np.float32), nearest=which, neighbours=list(NB))
    img = np.clip(D / 40 * 255, 0, 255); img[~V] = 0; Image.fromarray(img.astype(np.uint8)).resize((G.shape[1] * 3, G.shape[0] * 3), Image.NEAREST).save(f'{a.out}/dist_map.png')
    ct = CT(a.ct, a.level) if a.ct else None
    F = ImageFont.load_default()
    for fp in ('/System/Library/Fonts/Supplemental/Arial.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 'C:/Windows/Fonts/arial.ttf'):
        try: F = ImageFont.truetype(fp, 16); break
        except Exception: pass
    for si, s in enumerate(a.spots):
        r, c = map(float, s.split(',')); rep.append(f'\nSPOT {si} target node (r {r:.0f}, c {c:.0f})')
        for k, (t, Q, idx) in T.items():
            grid = []
            for dr in range(-a.grid, a.grid + 1, a.grid // 3 or 1):
                for dc in range(-a.grid, a.grid + 1, a.grid // 3 or 1):
                    rr, cc = int(r + dr), int(c + dc)
                    if 0 <= rr < G.shape[0] and 0 <= cc < G.shape[1] and V[rr, cc]:
                        d, j = t.query(G[rr, cc]); grid.append(float(np.dot(Q[j] - G[rr, cc], N[rr, cc])))
            g = np.array(grid); med, spread = (np.median(g), np.percentile(g, 90) - np.percentile(g, 10)) if g.size else (np.nan, np.nan)
            verdict = 'CONTACT' if abs(med) < 6 else ('WOBBLY' if spread > 0.5 * abs(med) else 'STABLE')
            rep.append(f'  {k}: signed offset median {med:+.1f} vx, p10-p90 spread {spread:.1f} vx over {g.size} nodes (+-{a.grid} nodes) -> {verdict}')
        if ct:
            tiles = []; P0, ok0 = crop_on(G, V, (r, c), a.crop_nodes); tiles.append(('target', P0, ok0, 0.0))
            p = np.array([map_coordinates(G[..., k], [[r], [c]], order=1)[0] for k in range(3)])
            for k, (t, Q, idx) in T.items():
                d, j = t.query(p); G2, V2 = NB[k]; P1, ok1 = crop_on(G2, V2, tuple(idx[j]), a.crop_nodes); tiles.append((k, P1, ok1, d))
            ims = []
            for name, Pp, ok, d in tiles:
                vals = ct.sample(Pp).astype(np.float32); vals[~ok] = 0; w = vals[ok]
                if w.size: vals = np.clip((vals - np.percentile(w, 1)) / max(1, np.percentile(w, 99.5) - np.percentile(w, 1)) * 255, 0, 255)
                im = Image.fromarray(vals.astype(np.uint8)).resize((280, 280)).convert('RGB'); dr = ImageDraw.Draw(im)
                dr.ellipse([132, 132, 148, 148], outline=(255, 60, 60), width=2); dr.text((4, 3), name, fill=(255, 255, 0), font=F); dr.text((4, 260), f'{d:.0f} vx from target', fill=(255, 255, 0), font=F); ims.append(im)
            out = Image.new('RGB', (280 * len(ims), 280), 'white'); [out.paste(m, (280 * i, 0)) for i, m in enumerate(ims)]; out.save(f'{a.out}/spot_{si}.png')
    rep.append(f'\nruntime {time.time() - t0:.0f} s; CT chunks streamed {len(ct.cache) if ct else 0} (memory only)')
    open(f'{a.out}/spots.txt', 'w').write('\n'.join(rep)); print('\n'.join(rep))

if __name__ == '__main__': main()
