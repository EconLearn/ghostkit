# ghostkit

**Find the neighbouring wraps that can leak into a scroll-surface render, and the places where one sheet was traced twice.**

ghostkit takes a traced surface (tifxyz) and its neighbouring windings. It measures how close the other wraps lie at every point, decides whether a close neighbour is real or just two fits crossing, and shows the same 3D spot on each wrap side by side. CPU only; it runs in seconds.

![coincident tracing on PHerc0172 w064](figures/fig2_0172_w064.png)

## Why it matters
Surface renders, and 3D-ink predictions viewed around a surface, integrate a slab of CT around the sheet (typically ±8-12 voxels). If another wrap lies inside that slab:
- its ink can show up on the render ("bleed", ghost ink);
- where two winding traces coincide, the same ink is reported on two windings.

On public PHerc0172 windings, the nearest other wrap sits at a median of only **13-14 voxels**, and **55-63 %** of each surface is within 15 voxels. On interior windings, **5-8 % of each trace coincides with an adjacent one** (the same sheet traced twice). Inside-the-slab is the normal case, so it is worth checking per spot.

## Install
```
git clone <this repo> ghostkit && cd ghostkit
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt          # numpy, scipy, Pillow
pip install numcodecs                    # optional: only for compressed CT volumes (same-spot crops)
```

## Quick start (public data, ~25 MB of meshes)
```
python3 fetch_demo.py                                        # downloads 7 public tifxyz meshes into ./data
python3 selftest.py data/PHerc1447_w060                      # known-answer check, prints SELFTEST PASS

# PHerc1447 w060 against its neighbouring windings, with same-spot CT crops (raw uint8 zarr)
python3 ghostkit.py --target data/PHerc1447_w060 --neighbours data/PHerc1447_w058 data/PHerc1447_w062 \
  --out out/1447_w060 --spots 152,228 114,150 \
  --ct https://vesuvius-challenge-open-data.s3.amazonaws.com/PHerc1447/volumes/20250521151220-8.640um-1.2m-116keV-masked.zarr --level 1

# PHerc0172 w064: duplicate-trace / contact patches (this CT volume is blosc-compressed: needs numcodecs)
python3 ghostkit.py --target data/PHerc0172_w064 --neighbours data/PHerc0172_w063 data/PHerc0172_w065 \
  --out out/0172_w064 --spots 427,115 \
  --ct https://vesuvius-challenge-open-data.s3.amazonaws.com/PHerc0172/volumes/20241024131838-7.910um-53keV-masked.zarr --level 1
```
Measured runtimes on a laptop CPU: distance map 1-5 s per ~100 cm2 surface; 11-12 s with CT crops (13-25 chunks streamed into memory, nothing written to disk). These commands were run from a fresh copy in a clean virtualenv (numpy 2.0.2, scipy 1.13.1, numcodecs 0.12.1, Python 3.9).

## What it outputs (in `--out`)
1. **`dist_map.png` / `dist_map.npz`**: per surface node, the 3D distance to the nearest neighbour wrap (`dist_vx`), the SIGNED offset along the surface normal (`signed_vx`), and which neighbour it was. The report gives the share of the surface within 10 / 15 voxels.
2. **`spots.txt`**: for each `--spots row,col` (target grid nodes) and each neighbour, the signed offset over a ±R-node grid (`--grid`, default 5 nodes ≈ ±1 mm at 20-voxel nodes), with a verdict:
   - **CONTACT**: |median| < 6 voxels. The two surfaces share voxels here; similar renders prove nothing about which wrap the ink belongs to. Over a whole region, this means one sheet traced as two windings.
   - **STABLE**: a real neighbour at a steady offset (p10-p90 spread ≤ 0.5 × |median|). Compare its render at the same spot.
   - **WOBBLY**: the offset swings (fit noise or curvature). Check the neighbour's own render at that spot before believing either way.
3. **`spot_<i>.png`**: raw CT sampled on each surface at the 3D-nearest point to the spot (~4 mm crops), if `--ct` is given.

## Known-answer self-test
`selftest.py` builds synthetic neighbours by shifting the target along its own normal by a known amount, then checks that ghostkit recovers it (mesh rim excluded). Measured on PHerc1447 w060:

| true shift | measured median | p90 abs error |
|---|---|---|
| 0 vx | −0.00 | 0.28 |
| +4 vx | +3.99 | 0.29 |
| +12 vx | +11.99 | 0.32 |
| −12 vx | −12.00 | 0.31 |

## Results on public data
**PHerc1447 w060 v w058 / w062** (Fig. 1; volume 20250521151220, 8.64 µm). These windings are two apart: median nearest wrap 23.1 vx, 9 % within 15 vx.
- Spot 0: the nearest point is 3.7 vx, but the offsets around it range from −28 to +16 vx (WOBBLY): two fits crossing. The crack visible there runs through all three wraps; it is physical, not bleed.
- Spot 1: w062 is a STABLE neighbour at +24 vx, with distinct fibre texture on each wrap.

![PHerc1447 w060](figures/fig1_1447_w060.png)

**PHerc0172 windings w063-w066** (Figs. 2-3; volume 20241024131838, 7.91 µm). Coincident = a neighbour within 4 vx:

| winding | neighbours tested | nearest-wrap median | within 15 vx | coincident area | patches ≥ 2.5 mm2 | largest |
|---|---|---|---|---|---|---|
| w063 | w064 | 19.7 vx | 29 % | 2.00 cm2 (1.9 %) | 17 | 38 mm2 |
| w064 | w063, w065 | 14.3 vx | 55 % | 6.06 cm2 (5.3 %) | 46 | 62 mm2 |
| w065 | w064, w066 | 13.4 vx | 63 % | 8.83 cm2 (7.8 %) | 66 | 97 mm2 |
| w066 | w065 | 16.5 vx | 41 % | 4.90 cm2 (4.3 %) | 42 | 51 mm2 |

The edge windings w063 and w066 were tested against one side only, so their figures are lower bounds.
Fig. 3 shows one CONTACT spot on w064 (w063 at −0.5 vx, spread 1.5 vx over ±1 mm): the target and w063 crops are nearly identical CT, while w065 (36 vx away) is a different sheet.

![contact crops](figures/fig3_0172_w064_contact_crops.png)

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
