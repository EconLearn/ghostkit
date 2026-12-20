"""Known-answer tests on synthetic tifxyz sheets (no download, a few seconds)."""
import json
import subprocess
import sys

import numpy as np
import pytest
from PIL import Image

import ghostkit


def curved_sheet(rows=60, cols=80, step=20.0):
    r, c = np.mgrid[0:rows, 0:cols].astype(np.float64)
    x = 1000 + c * step
    z = 2000 + r * step
    y = 1500 + 40 * np.sin(c / 15.0) + 25 * np.cos(r / 11.0)  # gently curved, like a scroll wrap
    return np.stack([x, y, z], -1)


def write_tifxyz(path, G):
    path.mkdir(parents=True)
    for i, c in enumerate("xyz"):
        Image.fromarray(G[..., i].astype(np.float32)).save(path / f"{c}.tif")
    (path / "meta.json").write_text(json.dumps({"format": "tifxyz", "scale": [0.05, 0.05]}))


@pytest.mark.parametrize("shift", [0.0, 4.0, 12.0, -12.0])
def test_recovers_known_normal_shift(tmp_path, shift):
    G = curved_sheet()
    write_tifxyz(tmp_path / "t", G)
    write_tifxyz(tmp_path / "n", G + shift * ghostkit.normals(G))
    Gt, Vt = ghostkit.load(str(tmp_path / "t"))
    P = Gt[Vt]
    _, X, _ = ghostkit.Surface(*ghostkit.load(str(tmp_path / "n"))).query(P)
    s = np.einsum("ij,ij->i", X - P, ghostkit.normals(Gt)[Vt]).reshape(Gt.shape[:2])
    core = s[5:-5, 5:-5]  # the mesh rim has one-sided normals
    assert abs(np.median(core) - shift) < 0.5
    assert np.percentile(np.abs(core - shift), 90) < 1.5


def test_spot_verdicts_contact_and_stable(tmp_path):
    G = curved_sheet()
    N = ghostkit.normals(G)
    write_tifxyz(tmp_path / "t", G)
    write_tifxyz(tmp_path / "dup", G + 1.0 * N)   # the same sheet traced twice
    write_tifxyz(tmp_path / "nb", G + 14.0 * N)   # a normal adjacent wrap
    out = tmp_path / "out"
    subprocess.run([sys.executable, "-m", "ghostkit", "--target", str(tmp_path / "t"),
                    "--neighbours", str(tmp_path / "dup"), str(tmp_path / "nb"),
                    "--out", str(out), "--spots", "30,40"], check=True)
    rep = (out / "spots.txt").read_text()
    assert "dup:" in rep and "nb:" in rep
    lines = {ln.split(":")[0].strip(): ln for ln in rep.splitlines() if "->" in ln}
    assert lines["dup"].endswith("CONTACT")
    assert lines["nb"].endswith("STABLE")
    d = np.load(out / "dist_map.npz")
    s = d["signed_vx"][5:-5, 5:-5]                 # signed offset along the normal = the true 1 vx shift
    assert abs(np.nanmedian(s) - 1.0) < 0.5        # (unsigned dist also includes the ~node/4 in-plane gap)


def test_batch_flags_the_duplicate(tmp_path):
    G = curved_sheet()
    N = ghostkit.normals(G)
    root = tmp_path / "windings"
    write_tifxyz(root / "demo_w001", G)
    write_tifxyz(root / "demo_w002", G + 14.0 * N)
    write_tifxyz(root / "demo_w003", G + 15.0 * N)  # 1 vx from w002: a duplicate trace
    rows = {r["segment"]: r for r in ghostkit.batch(str(root), str(tmp_path / "out"), voxel_um=8.0)}
    assert rows["demo_w003"]["dup_of"] == "demo_w002" and rows["demo_w003"]["dup_flag"] == "DUP"
    assert rows["demo_w003"]["dup_pct"] > 80
    assert rows["demo_w001"]["dup_flag"] == ""            # 14 vx from its neighbour: not a duplicate
    assert rows["demo_w001"]["neighbours"] == "2"         # +-1 winding step
    for f in ("batch.csv", "batch.md", "patches.csv", "duplicates.csv"):
        assert (tmp_path / "out" / f).exists()


def test_batch_refuses_mixed_sets(tmp_path):
    G = curved_sheet()
    write_tifxyz(tmp_path / "mix" / "A_w001", G)
    write_tifxyz(tmp_path / "mix" / "B_w002", G + 14.0 * ghostkit.normals(G))
    with pytest.raises(SystemExit):
        ghostkit.batch(str(tmp_path / "mix"), str(tmp_path / "o"), voxel_um=8.0)


def test_dup_share_is_per_pair_not_per_region(tmp_path):
    """One mesh touching two others in the same region must not credit the union to one pair."""
    G = curved_sheet(rows=60, cols=80)
    N = ghostkit.normals(G)
    root = tmp_path / "set"
    write_tifxyz(root / "a", G)                       # the mesh under test
    left = G[:, :40] + 1.0 * N[:, :40]                # b: covers the left half of a, 1 vx away
    right = G[:, 30:] - 1.0 * N[:, 30:]               # c: covers the right part of a, 1 vx away (overlaps b's region)
    write_tifxyz(root / "b", left)
    write_tifxyz(root / "c", right)
    rows = {r["segment"]: r for r in ghostkit.batch(str(root), str(tmp_path / "out"), voxel_um=8.0)}
    a = rows["a"]
    # coincident with the UNION is ~100 %, but no single neighbour covers more than its own part of a
    assert a["coinc_pct"] > 95
    assert 40 <= a["dup_pct"] <= 70, a["dup_pct"]
    assert a["dup_of"] == "c"                          # c covers cols 30-79 (50 of 80), b cols 0-39 (40 of 80)


def test_mask_no_contact(tmp_path):
    """--mask-contact-vx T: 255 on valid nodes with no other trace within T vx, 0 where a neighbour touches or the node is invalid."""
    G = curved_sheet()
    N = ghostkit.normals(G)
    Gt = G.copy()
    Gt[50:, :, 2] = -1                                        # invalid rows on the target
    Gn = G + 1.0 * N                                          # a neighbour 1 vx away ...
    Gn[:, 40:, 2] = -1                                        # ... only over columns 0-39
    write_tifxyz(tmp_path / "t", Gt)
    write_tifxyz(tmp_path / "n", Gn)
    subprocess.run([sys.executable, "-m", "ghostkit", "--target", str(tmp_path / "t"), "--neighbours", str(tmp_path / "n"),
                    "--out", str(tmp_path / "o"), "--mask-contact-vx", "4"], check=True, capture_output=True)
    M = np.array(Image.open(tmp_path / "o" / "mask_no_contact.tif"))
    assert M.dtype == np.uint8 and M.shape == G.shape[:2]
    assert (M[5:45, 5:35] == 0).all()                         # touched by the neighbour
    assert (M[5:45, 45:75] == 255).all()                      # no neighbour within 4 vx
    assert (M[50:] == 0).all()                                # invalid target nodes


def flat_sheet(rows=40, cols=50, step=20.0, z=1000.0, tilt=0.0):
    r, c = np.mgrid[0:rows, 0:cols].astype(np.float64)
    return np.stack([1000 + c * step, 1000 + r * step, z + tilt * c * step], -1)


@pytest.mark.parametrize("gap", [1, 2, 3, 4, 5, 6, 8])
@pytest.mark.parametrize("tilt", [0.0, 0.3])
def test_exact_small_gaps(gap, tilt):
    """Parallel sheets `gap` vx apart (flat or tilted): every target node reads the true gap. The legacy 4x-densified cloud
    read a true 4 vx gap as ~4.5 vx, so CONTACT (<= 4 vx) missed truly coincident area."""
    G = flat_sheet(tilt=tilt)
    n = np.array([-tilt, 0.0, 1.0]) / np.hypot(tilt, 1.0)
    H = G + gap * n
    V = np.ones(G.shape[:2], bool)
    core = np.zeros_like(V); core[3:-3, 3:-3] = True
    d, X, rc = ghostkit.Surface(H, V).query(G[core])
    assert np.allclose(d, gap, atol=1e-6)
    assert np.allclose(rc, np.argwhere(core), atol=1e-6)        # the closest point is straight across


def test_exact_matches_brute_force_on_a_holey_curved_sheet():
    rng = np.random.default_rng(1)
    G = curved_sheet(rows=30, cols=36)
    V = rng.random(G.shape[:2]) > 0.08
    V[10:14, 10:20] = False
    S = ghostkit.Surface(G, V)
    P = G[V][rng.integers(0, V.sum(), 600)] + rng.normal(0, 12, (600, 3))
    d = S.query(P)[0]
    A, B, C = (S.X[S.T[:, i]] for i in range(3))
    Q, _ = ghostkit._closest_on_triangles(P[:, None, :], A[None], B[None], C[None])
    brute = np.minimum(np.linalg.norm(Q - P[:, None, :], axis=-1).min(1), np.linalg.norm(S.X[None] - P[:, None, :], axis=-1).min(1))
    assert np.allclose(d, brute, atol=1e-9)


@pytest.mark.parametrize("gap,T,masked", [(4.0, 4.0, True), (3.9, 4.0, True), (4.1, 4.0, False), (6.0, 6.0, True)])
def test_mask_threshold_is_exact(tmp_path, gap, T, masked):
    """A neighbour exactly `gap` vx away is masked at --mask-contact-vx T iff gap <= T, on every covered node."""
    G = flat_sheet()
    write_tifxyz(tmp_path / "t", G)
    write_tifxyz(tmp_path / "n", G + (0, 0, gap))
    subprocess.run([sys.executable, "-m", "ghostkit", "--target", str(tmp_path / "t"), "--neighbours", str(tmp_path / "n"),
                    "--out", str(tmp_path / "o"), "--mask-contact-vx", str(T)], check=True, capture_output=True)
    M = np.array(Image.open(tmp_path / "o" / "mask_no_contact.tif"))
    assert (M == (0 if masked else 255)).all()


def test_cells_across_a_tear_are_not_surface():
    """A sheet torn between cols 24 and 25 (the right half moved 60 vx along z): no phantom surface bridges the tear,
    so a point in the gap is as far as the torn edges, not on a bridging triangle."""
    G = flat_sheet()
    G[:, 25:, 2] += 60.0
    S = ghostkit.Surface(G, np.ones(G.shape[:2], bool))
    p = np.array([1000 + 24.5 * 20, 1000 + 20 * 20, 1030.0])         # midway across the tear, in its middle
    d = S.query(p)[0]
    assert d == pytest.approx(np.hypot(10.0, 30.0), abs=1e-6)       # to the nearest torn edge, not 0 on a bridge


def test_empty_query():
    S = ghostkit.Surface(flat_sheet(), np.ones((40, 50), bool))
    d, X, rc = S.query(np.zeros((0, 3)))
    assert d.shape == (0,) and X.shape == (0, 3) and rc.shape == (0, 2)
