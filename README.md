# ghostkit

[![CI](https://github.com/EconLearn/ghostkit/actions/workflows/ci.yml/badge.svg)](https://github.com/EconLearn/ghostkit/actions/workflows/ci.yml) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/EconLearn/ghostkit/blob/main/examples/quickstart.ipynb)

**Find the neighbouring wraps that can leak into a scroll-surface render, and the places where one sheet was traced twice.**

ghostkit takes a traced surface (tifxyz) and its neighbouring windings. It measures how close the other wraps lie at every point, decides whether a close neighbour is real or just two fits crossing, and shows the same 3D spot on each wrap side by side. CPU only; it runs in seconds.

![coincident tracing on PHerc0172 w064](figures/fig2_0172_w064.png)

## Why it matters
Surface renders, and 3D-ink predictions viewed around a surface, integrate a slab of CT around the sheet (typically ±8-12 voxels). If another wrap lies inside that slab:
- its ink can show up on the render ("bleed", ghost ink);
- where two winding traces coincide, the same ink is reported on two windings.

Across the 44 public PHerc0172 windings, the nearest other wrap sits at a median of **13.4 voxels** (8.2-18.5 per trace), and a median **61 %** of each surface is within 15 voxels (29-74 %). A median **8.9 % of each trace coincides with an adjacent one** (1.2-36.5 %; see [audit/AUDIT.md](audit/AUDIT.md)). Inside-the-slab is the normal case, so it is worth checking per spot.

## Install
Python 3.9 or newer, on Linux or macOS. The clone also holds the demo script used below:
```
git clone https://github.com/EconLearn/ghostkit
cd ghostkit
python3 -m venv .venv
. .venv/bin/activate
pip install ".[ct]"
ghostkit-selftest
```
This gives the `ghostkit` and `ghostkit-selftest` commands. The self-test needs no data and ends with `SELFTEST PASS`. `[ct]` adds numcodecs, which most public CT volumes need for the CT crops.

To install the commands only, without the demo:
```
pip install "ghostkit[ct] @ git+https://github.com/EconLearn/ghostkit"
```

## Quick start (public data, ~25 MB of meshes)
One click, no install: [examples/quickstart.ipynb](examples/quickstart.ipynb) on Colab (free CPU). It runs the self-test, the batch table and a distance map in about a minute.

Run these inside the clone. First, download 7 public tifxyz meshes into `./data/<scroll>/<scroll>_wNNN` and run the known-answer check on a real one:
```
python3 fetch_demo.py
ghostkit-selftest data/PHerc1447/PHerc1447_w060
```
PHerc1447 w060 against its neighbouring windings, with same-spot CT crops:
```
ghostkit --target data/PHerc1447/PHerc1447_w060 --neighbours data/PHerc1447/PHerc1447_w058 data/PHerc1447/PHerc1447_w062 \
  --out out/1447_w060 --spots 152,228 114,150 \
  --ct https://vesuvius-challenge-open-data.s3.amazonaws.com/PHerc1447/volumes/20250521151220-8.640um-1.2m-116keV-masked.zarr --level 1
```
PHerc0172 w064, where one sheet was partly traced twice (this CT volume is compressed, so it needs the `[ct]` install):
```
ghostkit --target data/PHerc0172/PHerc0172_w064 --neighbours data/PHerc0172/PHerc0172_w063 data/PHerc0172/PHerc0172_w065 \
  --out out/0172_w064 --spots 427,115 \
  --ct https://vesuvius-challenge-open-data.s3.amazonaws.com/PHerc0172/volumes/20241024131838-7.910um-53keV-masked.zarr --level 1
```
Each run ends with a line naming the files it wrote; `dist_map.png` and `spot_0.png` are the ones to open first. Measured runtimes on an idle laptop CPU: distance map 1-5 s per ~100 cm2 surface; 11-12 s with CT crops (13-25 chunks streamed into memory, nothing written to disk). Peak memory is about 0.8 GB for the PHerc0172 run.

## Batch: a whole directory of windings
Point `--batch` at a directory holding one scroll's tifxyz windings named `*wNNN*`. Each winding is compared with the windings at ±1 (or ±2 when the scroll publishes only every other winding). Folders without winding labels are compared with every surface whose bounding box overlaps.
```
ghostkit --batch data/PHerc0172 --voxel-um 7.91 --out out/batch_0172
```
It writes `batch.csv` / `batch.md` (one row per surface: neighbours, area, nearest-wrap median, % within 15 vx, coincident cm2 / %, number of patches >= 2.5 mm2, largest patch) and `patches.csv` (every coincident patch: centroid row / col / xyz, area, which neighbour). "Coincident" = the nearest neighbour within 4 vx; a patch = 8-connected coincident nodes.
Output on the demo data (version 0.3, measured 20 Dec 2026: 26.5 s, peak memory 1.1 GB):

| segment | winding | neighbours | area_cm2 | nearest_median_vx | pct_within15 | coinc_cm2 | coinc_pct | n_patches | largest_mm2 |
|---|---|---|---|---|---|---|---|---|---|
| PHerc0172_w063 | 63 | 64 | 102.94 | 19.6 | 29.4 | 2.348 | 2.28 | 19 | 41.49 |
| PHerc0172_w064 | 64 | 63 65 | 114.85 | 14.2 | 55.9 | 6.988 | 6.08 | 50 | 75.9 |
| PHerc0172_w065 | 65 | 64 66 | 113.87 | 13.2 | 63.6 | 10.115 | 8.88 | 78 | 113.41 |
| PHerc0172_w066 | 66 | 65 | 113.66 | 16.4 | 41.7 | 5.709 | 5.02 | 48 | 73.71 |

w063 and w066 sit at the edges of this 4-winding demo, so they are compared with one side only (lower bounds). With all of 0172's public windings present, their other neighbours are included too.


### Duplicate traces (`dup_of`, `dup_pct`, `dup_flag`)
Every row also names the neighbour that shares the most coincident patch area with that surface (`dup_of`), that area (`dup_shared_mm2`), and its share of the surface's area (`dup_pct`). It is a lower bound, because it counts only patches of at least 2.5 mm2. **`dup_flag = DUP` means at least 50 % of the surface lies within 4 vx of one other surface: very likely the same sheet traced twice.** Flagged surfaces are also listed in `duplicates.csv`. This is most useful on folders of unlabelled auto-grown segments of one volume, which are compared all-pairs:
```
ghostkit --batch <folder of one volume's tifxyz segments> --voxel-um 8.64 --out out/dedupe
```
Measured example: the 18 public PHerc0009B segments on volume 20250521125136 (8.64 µm; one mesh per segment, not the `-t2` variants). With version 0.3 exact distances, 4 of 18 are flagged (from [audit/AUDIT.md](audit/AUDIT.md); the run took about 13 min on a laptop CPU with version 0.2, which flagged 3):

| segment | dup_of | dup_pct |
|---|---|---|
| 20250511200236 | 20250510172639 | 63.1 |
| 20250919131352-auto_grown_20250919061352722_inp_hr | 20250919132115-auto_grown_20250919062115592_inp_hr | 57.1 |
| 20250919124917-auto_grown_20250919054917419_inp_hr | 20250919135433-auto_grown_20250919065433578_inp_hr | 53.0 |
| 20250919132115-auto_grown_20250919062115592_inp_hr | 20250919131352-auto_grown_20250919061352722_inp_hr | 50.3 |

The share is per pair and not symmetric, because each mesh's shared area is divided by its own area (2524 v 2882 mm² for the two auto-grown meshes above).

Put one volume's segments per folder. A segment published as two meshes (`…um.tifxyz` and `…um-t2.tifxyz`) would match itself, so keep only one of them.
## Self-test output (`ghostkit-selftest data/PHerc1447/PHerc1447_w060`, version 0.3, exact distances)
```
shift  +0 vx: measured signed median +0.00, |err| p90 0.00 vx -> PASS
shift  +4 vx: measured signed median +4.00, |err| p90 0.09 vx -> PASS
shift +12 vx: measured signed median +11.99, |err| p90 0.29 vx -> PASS
shift -12 vx: measured signed median -11.99, |err| p90 0.24 vx -> PASS
SELFTEST PASS
```

## What it outputs (in `--out`)
1. **`dist_map.png` / `dist_map.npz`**: per surface node, the 3D distance to the nearest neighbour wrap (`dist_vx`), the SIGNED offset along the surface normal (`signed_vx`), and which neighbour it was. The report gives the share of the surface within 10 / 15 voxels.
2. **`spots.txt`**: for each `--spots row,col` (target grid nodes) and each neighbour, the signed offset over a ±R-node grid (`--grid`, default 5 nodes ≈ ±1 mm at 20-voxel nodes), with a verdict:
   - **CONTACT**: |median| < 6 voxels. The two surfaces share voxels here; similar renders prove nothing about which wrap the ink belongs to. Over a whole region, this means one sheet traced as two windings.
   - **STABLE**: a real neighbour at a steady offset (p10-p90 spread ≤ 0.5 × |median|). Compare its render at the same spot.
   - **WOBBLY**: the offset swings (fit noise or curvature). Check the neighbour's own render at that spot before believing either way.
3. **`mask_no_contact.tif`** (with `--mask-contact-vx T`): uint8 on the same grid as `x.tif`; 255 where the node is valid and no other trace is within T voxels, 0 elsewhere. Use it as a tifxyz `mask.tif` to leave coincident regions out of renders or training labels.
4. **`spot_<i>.png`**: raw CT sampled on each surface at the 3D-nearest point to the spot (~4 mm crops), if `--ct` is given.

## Known-answer self-test
`ghostkit-selftest` builds synthetic neighbours by shifting the target along its own normal by a known amount, then checks that ghostkit recovers it (mesh rim excluded). Measured on PHerc1447 w060:

| true shift | measured median | p90 abs error |
|---|---|---|
| 0 vx | +0.00 | 0.00 |
| +4 vx | +4.00 | 0.09 |
| +12 vx | +11.99 | 0.29 |
| −12 vx | −11.99 | 0.24 |

(The remaining error at ±12 vx is the shifted copy itself: a curved surface moved along its normals is not exactly parallel to the original.)

## Results on public data
**PHerc1447 w060 v w058 / w062** (Fig. 1; volume 20250521151220, 8.64 µm). These windings are two apart: median nearest wrap 23.2 vx, 9 % within 15 vx.
- Spot 0: the nearest point is 1.2 vx, but the offsets around it range from −28 to +16 vx (WOBBLY): two fits crossing. The crack visible there runs through all three wraps; it is physical, not bleed.
- Spot 1: w062 is a STABLE neighbour at +24 vx, with distinct fibre texture on each wrap.

![PHerc1447 w060](figures/fig1_1447_w060.png)

**PHerc0172 windings w063-w066** (Figs. 2-3; volume 20241024131838, 7.91 µm). Coincident = a neighbour within 4 vx:

| winding | neighbours tested | nearest-wrap median | within 15 vx | coincident area | patches ≥ 2.5 mm2 | largest |
|---|---|---|---|---|---|---|
| w063 | w064 | 19.6 vx | 29 % | 2.35 cm2 (2.3 %) | 19 | 41 mm2 |
| w064 | w063, w065 | 14.2 vx | 56 % | 6.99 cm2 (6.1 %) | 50 | 76 mm2 |
| w065 | w064, w066 | 13.2 vx | 64 % | 10.12 cm2 (8.9 %) | 78 | 113 mm2 |
| w066 | w065 | 16.4 vx | 42 % | 5.71 cm2 (5.0 %) | 48 | 74 mm2 |

The edge windings w063 and w066 were tested against one side only, so their figures are lower bounds. (`--batch` reproduces this table; small differences in patch counts come from 8-connected patches and areas from the measured node spacing.)
Fig. 3 shows one CONTACT spot on w064 (w063 at −0.4 vx, spread 1.4 vx over ±1 mm): the target and w063 crops are nearly identical CT, while w065 (35 vx away) is a different sheet. (Figures 1-3 were drawn with version 0.2 distances; the numbers in the text are version 0.3.)

![contact crops](figures/fig3_0172_w064_contact_crops.png)

## Public-mesh audit (18 Dec 2026, re-measured 19 Dec)
ghostkit run over the 116 public winding traces that have a traced neighbouring winding (5 scrolls): **15.9 % of the traced area lies within 4 voxels of an adjacent-winding trace**, and 13 traces are at least 25 % coincident with a neighbour. (Corrected 19 Dec with exact distances; the 18 Dec version said 14.4 % and 10 traces.) The auto-grown sets also contain many near-duplicate meshes. Full tables, the per-patch CSV and a figure: [audit/AUDIT.md](audit/AUDIT.md).

## Distances (changed in version 0.3, 19 Dec 2026)
Distances are exact 3D distances from each target node to the neighbour surface, taken as a triangle mesh (each valid grid cell = two triangles; triangles with an edge longer than 2× the measured node step span a mesh tear and are left out), with the same rule for the signed offset. Versions up to 0.2 measured to a 4× densified point cloud (~5 vx apart), which read small gaps too large (a true 4 vx gap read ~4.5 vx) and, near mesh rims, occasionally too small. Coincident (≤ 4 vx) areas were therefore undercounted: on the PHerc0172 table above by 14-17 % (relative). Known-answer tests: parallel flat and tilted sheets 1-8 vx apart read exactly, and a brute-force search over every triangle agrees on a holey curved sheet (`tests/`).

## Limits
- It only sees neighbours that have been traced. An untraced wrap inside the slab is invisible to it.
- The crops are raw CT, to show geometry; they are not ink predictions.
- The verdict thresholds (6 vx, 0.5 × |median|, ±1 mm grid) are judgement calls, checked on a handful of cases. Tune them for other scrolls and resolutions.
- The input is a tifxyz with x/y/z.tif plus meta.json; invalid nodes have z ≤ 0 or are non-finite. The node spacing is measured from the mesh.

## Data and citation
Meshes and CT: **Vesuvius Challenge open data** (https://scrollprize.org/data; bucket `vesuvius-challenge-open-data`), licensed **CC BY-NC 4.0**:
- PHerc1447 segments 20260928183143-w058, 20260928183144-w060, 20260928183145-w062 on volume **20250521151220** (8.64 µm).
- PHerc0172 segments 20251107063327-w063, 20251107110950-w064, 20251109232817-w065, 20251110110112-w066 (flatboi meshes) on volume **20241024131838** (7.91 µm).

`fetch_demo.py` downloads them from the public bucket; the data is not redistributed here. Code: MIT (see LICENSE).
