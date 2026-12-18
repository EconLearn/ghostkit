# Public-mesh duplicate-trace audit (Vesuvius Challenge open data)

Generated 18 Dec 2026 with [ghostkit](https://github.com/EconLearn/ghostkit) (public). Data: Vesuvius Challenge open data, CC BY-NC 4.0, bucket `vesuvius-challenge-open-data`, anonymous listing on 18 Dec 2026. Every number below is measured. Reproduce any scroll with `ghostkit --batch <dir of windings>`.

## Headline
- Across **116 winding-labelled traces that have a traced adjacent winding** on 5 scrolls (12656 cm² of traced-mesh area; some sheets are published in two versions, so some surface is counted twice), **1819 cm² (14.4 %) lies within 4 voxels of an adjacent-winding trace** (coincident: the two traces share voxels there).
- That coincident area falls into **4638 patches ≥ 2.5 mm²**; the largest is **32.5 cm²** (PHerc0139 w045 v 20260325000000-w046_20260325).
- **10 traces have ≥ 25 % of their area coincident** with an adjacent winding. These are the best candidates for a sheet traced twice, or for a winding label off by one: PHerc1667 w012 (86 %), PHerc0139 w045 (85 %), PHerc0139 w046 (84 %), PHerc0139 w042 (62 %), PHerc0139 w041 (59 %), PHerc0172 w076 (34 %), PHercParis4 w126 (31 %), PHerc0172 w075 (27 %)….
- Coincident ≠ wrong: windings do touch where the scroll is crushed. A large coincident patch means the two traces sample the **same voxels**, so ink rendered there cannot be assigned to one winding from the render alone. Check those regions before using them for winding-specific work.

- **Not covered:** 46 more winding-labelled meshes on these volumes have no traced adjacent winding and are not in the per-winding tables: 44 PHercParis4 multi-winding block meshes (`w010-027`, `w028-037` … `w113-115`, `w046-052_jordi`, `w053-058_jordi`) and PHerc1667 w018 and w023.
## Method
- One canonical volume per scroll (the same traces are re-projected on several scans; listed below). For each winding-labelled trace, the neighbours are the traces of the adjacent windings (w±1; w±2 for PHerc1447, where only every second winding is traced, and for PHercParis4, where each mesh spans two windings (`w116-117`, `w118-119` …), so the adjacent wrap is w±2 in the label).
- Per node: 3D distance to the nearest neighbour-trace point (neighbour mesh densified 4×, KD-tree; ghostkit `dense_tree`). Area per node = measured node spacing² × voxel size².
- **coincident** = distance ≤ 4 vx; **patch** = 8-connected coincident nodes with area ≥ 2.5 mm²; the patch centre is the mean 3D position (level-0 voxels of that volume). Distances are in voxels of the listed volume (µm column).
- Unlabelled sets (auto-grown / z-range segments without winding numbers) are reported separately, for the scrolls with no winding labels, as all-pairs overlap within one volume (unlabelled segments on the volumes of the labelled scrolls are not audited): there, coincident = overlapping (duplicate) traces.
- Some segments publish two meshes (`…um.tifxyz` and `…um-t2.tifxyz`): all 38 segments of PHerc0139, all 46 of PHerc0500P2, and 7 of the 19 in PHerc0814. **For those segments the `-t2` mesh was audited** (verified by re-measuring each variant's area against the stored results). Every other segment, and every segment of the other scrolls, has a single mesh, and that mesh was audited. A segment is never compared with its own other variant, so those pairs do not inflate the duplicate counts. The plain and `-t2` meshes differ by 1-5 % in area on the segments checked. Flags close to their thresholds (PHerc0139 w027 at 25.8 % v the 25 % line; per-pair dedupe shares at 53-56 % (PHerc0814 `…121302716_abf` 53.2 %, PHerc0500P2 `_00440` 55.7 %) and 47.4 % (PHerc0500P2 `_00354`; 45.5 % on the plain mesh)) are `-t2` meshes and could cross on the plain mesh. The PHerc0814 and PHerc0009B dedupe shares at 49-52 % are single meshes, so the variant cannot move them, but they are still close to the line. The numbers here are exact for the variant audited.
- Limits: the metric is geometric only, with no CT or ink. Neighbours closer than ~3 vx at a single spot can be fit noise; persistent patches are not. The mesh rim is included.

## Inventory (public tifxyz meshes of the scrolls audited here, 18 Dec)
| scroll | meshes | distinct windings | volumes |
|---|---|---|---|
| PHerc0139 | 530 | 37 | 10 |
| PHercParis4 | 442 | 28 | 4 |
| PHerc0500P2 | 250 | 0 | 4 |
| PHerc0172 | 159 | 44 | 3 |
| PHerc1667 | 119 | 19 | 4 |
| PHerc0814 | 87 | 0 | 3 |
| PHerc0009B | 54 | 0 | 2 |
| PHerc0343P | 24 | 0 | 2 |
| PHerc1447 | 18 | 3 | 1 |
| PHerc0841 | 9 | 1 | 2 |
| PHerc0306B | 2 | 0 | 2 |
| PHerc0211 | 1 | 0 | 1 |
| PHerc0343 | 1 | 1 | 1 |

## PHerc0139 (volume 20250728140407, 9.362 µm; neighbours w±1)
Median over traces: nearest-wrap 10.8 vx, 77 % within 15 vx, coincident 16.5 %.

| winding | area cm² | nearest-wrap median vx | % within 15 vx | coincident cm² | coincident % | patches ≥ 2.5 mm² | largest mm² |
|---|---|---|---|---|---|---|---|
| w023 | 32.47 | 18.9 | 33.4 | 3.023 | 9.31 | 1 | 298.33 |
| w024 | 34.15 | 14.6 | 51.6 | 5.872 | 17.19 | 2 | 303.63 |
| w025 | 36.25 | 12.3 | 66.6 | 6.563 | 18.11 | 4 | 350.3 |
| w026 | 41.25 | 10.1 | 79.5 | 9.737 | 23.6 | 2 | 577.67 |
| w027 | 39.79 | 10.1 | 75.1 | 10.282 | 25.84 | 3 | 595.58 |
| w028 | 39.98 | 10.8 | 74.3 | 8.59 | 21.49 | 7 | 412.08 |
| w029 | 40.04 | 10.4 | 78.5 | 8.76 | 21.88 | 10 | 375.46 |
| w030 | 40.11 | 10.9 | 78.0 | 8.049 | 20.07 | 11 | 383.3 |
| w031 | 40.32 | 9.9 | 81.4 | 8.437 | 20.93 | 16 | 326.95 |
| w032 | 40.95 | 8.9 | 87.6 | 8.154 | 19.91 | 31 | 207.88 |
| w033 | 41.56 | 9.0 | 87.6 | 6.028 | 14.5 | 23 | 204.53 |
| w034 | 41.48 | 9.5 | 81.7 | 6.534 | 15.75 | 29 | 209.63 |
| w035 | 22.57 | 8.3 | 84.8 | 4.389 | 19.44 | 22 | 118.68 |
| w036 | 31.21 | 11.1 | 76.7 | 1.419 | 4.55 | 9 | 11.38 |
| w037 | 33.18 | 10.9 | 76.8 | 1.885 | 5.68 | 17 | 15.16 |
| w038 | 34.89 | 11.3 | 76.0 | 2.086 | 5.98 | 12 | 49.0 |
| w039 | 36.83 | 12.5 | 67.1 | 3.29 | 8.93 | 8 | 187.59 |
| w040 | 39.02 | 13.4 | 59.9 | 4.615 | 11.83 | 10 | 123.25 |
| w041 | 38.42 | 3.3 | 91.8 | 22.598 | 58.81 | 14 | 2116.44 |
| w042 | 36.79 | 3.1 | 92.6 | 22.655 | 61.58 | 10 | 2134.31 |
| w043 | 38.74 | 11.8 | 72.2 | 3.602 | 9.3 | 25 | 53.35 |
| w044 | 38.81 | 12.8 | 64.2 | 3.025 | 7.79 | 20 | 49.73 |
| w045 | 38.63 | 2.3 | 96.6 | 32.652 | 84.52 | 3 | 3251.12 |
| w046 | 38.72 | 2.1 | 95.3 | 32.332 | 83.5 | 4 | 3209.81 |
| w047 | 38.53 | 15.4 | 48.0 | 1.173 | 3.04 | 10 | 14.34 |
| w048 | 38.51 | 11.0 | 74.3 | 3.752 | 9.74 | 28 | 52.3 |
| w049 | 41.97 | 12.1 | 65.7 | 5.026 | 11.97 | 28 | 149.17 |
| w050 | 16.17 | 9.0 | 87.7 | 3.515 | 21.73 | 10 | 123.15 |
| w051 | 57.81 | 11.3 | 74.0 | 6.516 | 11.27 | 24 | 336.51 |
| w052 | 59.09 | 9.7 | 83.7 | 10.579 | 17.9 | 31 | 432.49 |
| w053 | 58.57 | 9.7 | 79.8 | 11.195 | 19.12 | 29 | 431.12 |
| w054 | 63.13 | 9.5 | 78.6 | 11.909 | 18.86 | 35 | 373.37 |
| w055 | 60.23 | 10.0 | 76.7 | 9.953 | 16.53 | 46 | 377.79 |
| w056 | 53.79 | 10.8 | 75.7 | 6.207 | 11.54 | 36 | 120.89 |
| w057 | 57.31 | 10.8 | 77.2 | 4.616 | 8.05 | 23 | 100.13 |
| w058 | 56.36 | 10.6 | 78.6 | 4.741 | 8.41 | 26 | 93.32 |
| w059 | 55.01 | 14.1 | 54.3 | 2.342 | 4.26 | 15 | 59.59 |

## PHerc0172 (volume 20241024131838, 7.91 µm; neighbours w±1)
Median over traces: nearest-wrap 13.4 vx, 60 % within 15 vx, coincident 7.9 %.

| winding | area cm² | nearest-wrap median vx | % within 15 vx | coincident cm² | coincident % | patches ≥ 2.5 mm² | largest mm² |
|---|---|---|---|---|---|---|---|
| w052 | 72.95 | 18.2 | 28.5 | 1.052 | 1.44 | 11 | 44.73 |
| w053 | 74.34 | 15.6 | 44.9 | 2.217 | 2.98 | 15 | 86.41 |
| w054 | 75.83 | 15.2 | 48.2 | 3.426 | 4.52 | 20 | 85.87 |
| w055 | 77.73 | 15.1 | 49.5 | 3.183 | 4.1 | 25 | 71.55 |
| w056 | 79.41 | 15.0 | 50.0 | 2.416 | 3.04 | 25 | 22.07 |
| w057 | 80.97 | 15.1 | 49.4 | 2.456 | 3.03 | 23 | 30.76 |
| w058 | 82.24 | 15.2 | 48.3 | 2.693 | 3.27 | 27 | 46.22 |
| w059 | 71.75 | 15.5 | 46.4 | 2.565 | 3.57 | 24 | 46.26 |
| w060 | 71.56 | 16.7 | 38.1 | 2.103 | 2.94 | 20 | 26.49 |
| w061 | 85.74 | 18.6 | 29.3 | 2.048 | 2.39 | 20 | 26.02 |
| w062 | 96.71 | 17.9 | 30.0 | 1.0 | 1.03 | 7 | 19.73 |
| w063 | 102.94 | 16.2 | 41.4 | 2.187 | 2.12 | 19 | 38.55 |
| w064 | 114.85 | 14.3 | 55.0 | 6.062 | 5.28 | 46 | 62.53 |
| w065 | 113.87 | 13.4 | 62.7 | 8.835 | 7.76 | 64 | 98.53 |
| w066 | 113.66 | 12.6 | 67.2 | 13.281 | 11.69 | 81 | 276.76 |
| w067 | 112.96 | 13.0 | 64.3 | 12.813 | 11.34 | 79 | 279.19 |
| w068 | 112.69 | 11.8 | 70.0 | 18.996 | 16.86 | 69 | 464.75 |
| w069 | 139.49 | 11.6 | 64.3 | 27.597 | 19.78 | 83 | 769.07 |
| w070 | 111.38 | 11.1 | 71.5 | 21.112 | 18.96 | 90 | 360.16 |
| w071 | 110.98 | 12.4 | 66.3 | 14.758 | 13.3 | 81 | 329.51 |
| w072 | 110.14 | 13.1 | 64.3 | 9.51 | 8.63 | 71 | 122.7 |
| w073 | 109.67 | 12.9 | 67.5 | 8.473 | 7.73 | 76 | 66.15 |
| w074 | 108.98 | 12.3 | 72.7 | 9.897 | 9.08 | 88 | 68.72 |
| w075 | 108.21 | 10.6 | 70.2 | 29.638 | 27.39 | 37 | 2486.63 |
| w076 | 85.98 | 8.4 | 72.7 | 29.48 | 34.29 | 28 | 2564.25 |
| w077 | 82.06 | 13.5 | 60.4 | 8.058 | 9.82 | 59 | 87.1 |
| w078 | 85.2 | 13.9 | 55.1 | 15.335 | 18.0 | 45 | 892.21 |
| w079 | 84.55 | 13.4 | 55.2 | 20.558 | 24.31 | 23 | 1226.16 |
| w080 | 66.45 | 13.0 | 60.8 | 14.332 | 21.57 | 36 | 622.2 |
| w081 | 63.11 | 13.2 | 60.2 | 11.339 | 17.97 | 47 | 340.39 |
| w082 | 72.91 | 15.1 | 49.6 | 10.624 | 14.57 | 37 | 539.14 |
| w083 | 73.77 | 14.0 | 54.0 | 12.02 | 16.3 | 38 | 219.96 |
| w084 | 50.49 | 12.0 | 64.2 | 10.609 | 21.01 | 28 | 485.91 |
| w085 | 65.24 | 14.9 | 50.9 | 5.263 | 8.07 | 32 | 108.98 |
| w086 | 65.27 | 14.5 | 54.2 | 2.38 | 3.65 | 24 | 19.33 |
| w087 | 64.52 | 13.4 | 62.7 | 6.093 | 9.44 | 36 | 194.35 |
| w088 | 71.31 | 13.0 | 65.5 | 6.971 | 9.78 | 42 | 210.37 |
| w089 | 70.53 | 13.6 | 60.5 | 3.605 | 5.11 | 29 | 37.86 |
| w090 | 70.61 | 13.5 | 61.9 | 3.954 | 5.6 | 31 | 66.86 |
| w091 | 70.34 | 13.0 | 66.2 | 4.5 | 6.4 | 35 | 60.3 |
| w092 | 71.74 | 12.6 | 67.0 | 5.764 | 8.03 | 38 | 71.81 |
| w093 | 73.77 | 13.3 | 60.4 | 4.803 | 6.51 | 45 | 43.9 |
| w094 | 52.44 | 12.0 | 72.0 | 2.935 | 5.6 | 35 | 25.89 |
| w095 | 58.76 | 15.8 | 45.9 | 1.799 | 3.06 | 20 | 22.24 |

## PHerc1447 (volume 20250521151220, 8.64 µm; neighbours w±2)
Median over traces: nearest-wrap 26.4 vx, 6 % within 15 vx, coincident 0.1 %.

| winding | area cm² | nearest-wrap median vx | % within 15 vx | coincident cm² | coincident % | patches ≥ 2.5 mm² | largest mm² |
|---|---|---|---|---|---|---|---|
| w058 | 21.87 | 26.4 | 4.7 | 0.016 | 0.07 | 0 | 0.0 |
| w060 | 22.58 | 23.1 | 9.5 | 0.033 | 0.15 | 0 | 0.0 |
| w062 | 23.58 | 27.2 | 6.0 | 0.01 | 0.04 | 0 | 0.0 |

## PHerc1667 (volume 20231117161658, 7.91 µm; neighbours w±1)
Median over traces: nearest-wrap 13.2 vx, 56 % within 15 vx, coincident 15.7 %.

| winding | area cm² | nearest-wrap median vx | % within 15 vx | coincident cm² | coincident % | patches ≥ 2.5 mm² | largest mm² |
|---|---|---|---|---|---|---|---|
| w011 | 26.96 | 22.4 | 31.2 | 2.711 | 10.06 | 2 | 226.59 |
| w011 | 1240.98 | 406.7 | 3.2 | 26.615 | 2.14 | 2 | 2616.66 |
| w012 | 29.22 | 2.6 | 99.4 | 25.23 | 86.36 | 1 | 2519.15 |
| w013 | 180.81 | 90.3 | 6.3 | 3.445 | 1.91 | 5 | 288.24 |
| w028 | 56.59 | 20.2 | 36.4 | 7.549 | 13.34 | 14 | 542.35 |
| w029 | 58.44 | 13.4 | 55.1 | 14.462 | 24.75 | 19 | 614.2 |
| w030 | 59.18 | 14.3 | 52.6 | 11.902 | 20.11 | 17 | 505.52 |
| w031 | 53.23 | 12.7 | 59.9 | 9.474 | 17.8 | 19 | 356.47 |
| w032 | 54.71 | 13.5 | 56.1 | 8.315 | 15.2 | 28 | 144.23 |
| w033 | 48.6 | 14.3 | 53.2 | 6.331 | 13.03 | 28 | 99.38 |
| w034 | 47.52 | 12.7 | 59.6 | 7.425 | 15.63 | 36 | 87.17 |
| w035 | 50.84 | 12.0 | 61.5 | 8.713 | 17.14 | 28 | 102.71 |
| w036 | 49.72 | 13.1 | 56.5 | 7.83 | 15.75 | 26 | 187.84 |
| w037 | 41.45 | 11.0 | 65.6 | 6.963 | 16.8 | 38 | 44.33 |
| w038 | 44.25 | 10.8 | 66.3 | 7.28 | 16.45 | 45 | 47.63 |
| w039 | 45.68 | 12.0 | 60.4 | 7.076 | 15.49 | 42 | 36.15 |
| w040 | 38.42 | 12.5 | 58.0 | 6.252 | 16.27 | 33 | 72.81 |
| w041 | 32.07 | 18.8 | 40.7 | 3.294 | 10.27 | 20 | 28.91 |

## PHercParis4 (volume 20230205180739, 7.91 µm; neighbours w±2)
Median over traces: nearest-wrap 15.7 vx, 48 % within 15 vx, coincident 17.0 %.

| winding | area cm² | nearest-wrap median vx | % within 15 vx | coincident cm² | coincident % | patches ≥ 2.5 mm² | largest mm² |
|---|---|---|---|---|---|---|---|
| w116 | 322.91 | 22.6 | 27.7 | 27.024 | 8.37 | 64 | 467.31 |
| w116 | 358.19 | 24.0 | 25.0 | 28.07 | 7.84 | 47 | 1290.09 |
| w118 | 325.41 | 16.4 | 43.5 | 44.966 | 13.82 | 76 | 1918.05 |
| w118 | 362.47 | 16.1 | 45.3 | 58.268 | 16.08 | 100 | 2022.26 |
| w120 | 328.07 | 16.4 | 44.5 | 52.174 | 15.9 | 91 | 1134.18 |
| w120 | 367.37 | 15.8 | 46.8 | 59.301 | 16.14 | 116 | 870.44 |
| w122 | 330.11 | 16.3 | 45.7 | 54.358 | 16.47 | 120 | 1077.9 |
| w122 | 373.07 | 15.5 | 48.2 | 65.737 | 17.62 | 117 | 834.31 |
| w124 | 336.31 | 14.3 | 51.9 | 64.445 | 19.16 | 137 | 1063.04 |
| w124 | 393.39 | 12.9 | 56.5 | 86.582 | 22.01 | 140 | 2031.04 |
| w126 | 370.94 | 8.9 | 67.1 | 97.749 | 26.35 | 168 | 1401.12 |
| w126 | 443.99 | 7.7 | 73.1 | 136.539 | 30.75 | 204 | 1868.69 |
| w128 | 411.08 | 10.9 | 61.4 | 95.709 | 23.28 | 188 | 1178.73 |
| w128 | 415.69 | 11.9 | 58.4 | 82.44 | 19.83 | 224 | 1110.24 |

## Unlabelled sets (no winding numbers): all-pairs overlap within one volume
| scroll | volume | traces | traces with a coincident node | traces with a patch ≥ 2.5 mm² | overlap cm² (sum, counted on both traces of a pair) | largest overlap patch mm² |
|---|---|---|---|---|---|---|
| PHerc0009B | 20250521125136 | 18 | 18 | 16 | 137.0 | 1719.81 |
| PHerc0343P | 20250521134555 | 8 | 8 | 6 | 1.2 | 7.03 |
| PHerc0500P2 | 20250820143440 | 46 | 46 | 41 | 151.2 | 833.46 |
| PHerc0814 | 20250804134230 | 19 | 19 | 19 | 271.4 | 2402.42 |

## Dedupe list: unlabelled auto-grown sets (per-pair shares)
Mesh pairs where **≥ 50 %** of one mesh lies within 4 vx of **one other single mesh** of the same volume. Each pair is measured on its own: a's nodes against b only; shared area = a's coincident patches ≥ 2.5 mm² against b, divided by a's area. These are the most likely **duplicate traces** of the same sheet.
Where a mesh has a second partner within 1 point (5 pairs, e.g. PHerc0500P2 `_00275`: 97.0 % v `_00377`, 96.8 % v `_00506`), it is a three-way duplicate and the single name under "duplicated by" is arbitrary.
Meshes: the `-t2` variant where a segment publishes one (the variant the rest of this audit used), otherwise the single mesh.
*Correction (18 Dec): an earlier version credited coincident patches found against all neighbours to the nearest one. Where a mesh touches two meshes in one region, that overstated a pair by up to ~24 points. This section replaces it; per-scroll counts are compared below.*

- **PHerc0500P2: 19 of 46 public meshes are ≥ 50 % duplicates of another single mesh** (meshes: 46 t2; earlier version: 22).
- **PHerc0814: 8 of 19 public meshes are ≥ 50 % duplicates of another single mesh** (meshes: 12 single, 7 t2; earlier version: 8).
- **PHerc0009B: 3 of 18 public meshes are ≥ 50 % duplicates of another single mesh** (meshes: 18 single; earlier version: 6).
- **PHerc0343P: 0 of 8 public meshes are ≥ 50 % duplicates of another single mesh** (meshes: 8 single; earlier version: 0).

| scroll | mesh (≥ 50 % covered) | duplicated by | shared mm² | % of mesh | mesh area mm² |
|---|---|---|---|---|---|
| PHerc0500P2 | 20250611153340-z_dbg_gen_00275 | 20250716055230-z_dbg_gen_00377_inp_hr | 317.7 | 97.0 | 328 |
| PHerc0500P2 | 20250611161023-z_dbg_gen_00205_inp_hr | 20250716055236-z_dbg_gen_00356_inp_hr | 337.3 | 89.5 | 377 |
| PHerc0500P2 | 20250609204953-z_dbg_gen_00612 | 20250716055230-z_dbg_gen_00377_inp_hr | 499.6 | 88.7 | 563 |
| PHerc0500P2 | 20250611133823-z_dbg_gen_00130_inp_hr | 20250716055236-z_dbg_gen_00356_inp_hr | 402.5 | 83.9 | 480 |
| PHerc0500P2 | 20250716055229-z_dbg_gen_00371_inp_hr | 20250611171745-z_dbg_gen_00225_inp_hr | 464.6 | 83.2 | 559 |
| PHerc0500P2 | 20250611171745-z_dbg_gen_00225_inp_hr | 20250716055229-z_dbg_gen_00371_inp_hr | 473.8 | 81.2 | 583 |
| PHerc0500P2 | 20250611132918-z_dbg_gen_00302_inp_hr | 20250716055231-z_dbg_gen_00473_inp_hr | 700.2 | 81.0 | 864 |
| PHerc0500P2 | 20250716055236-z_dbg_gen_00356_inp_hr | 20250611134135-z_dbg_gen_00331_inp_hr | 670.4 | 79.6 | 842 |
| PHerc0500P2 | 20250611134135-z_dbg_gen_00331_inp_hr | 20250716055236-z_dbg_gen_00356_inp_hr | 666.6 | 78.5 | 849 |
| PHerc0500P2 | 20250611153347-z_dbg_gen_00105_inp_hr | 20250611171318-z_dbg_gen_00440_inp_hr | 351.1 | 76.4 | 460 |
| PHerc0500P2 | 20250716055231-z_dbg_gen_00473_inp_hr | 20250611132918-z_dbg_gen_00302_inp_hr | 701.2 | 75.8 | 925 |
| PHerc0500P2 | 20250611173014-z_dbg_gen_00506_inp_hr | 20250716055230-z_dbg_gen_00377_inp_hr | 646.3 | 74.9 | 863 |
| PHerc0500P2 | 20250716055232-z_dbg_gen_00505_inp_hr | 20250611172135-z_dbg_gen_00346_inp_hr | 568.5 | 66.8 | 850 |
| PHerc0500P2 | 20250611172135-z_dbg_gen_00346_inp_hr | 20250716055232-z_dbg_gen_00505_inp_hr | 566.8 | 65.1 | 870 |
| PHerc0500P2 | 20250716055230-z_dbg_gen_00377_inp_hr | 20250611173014-z_dbg_gen_00506_inp_hr | 639.6 | 62.6 | 1021 |
| PHerc0500P2 | 20250611170257-z_dbg_gen_00308_inp_hr | 20250611132918-z_dbg_gen_00302_inp_hr | 714.8 | 61.5 | 1162 |
| PHerc0500P2 | 20250611153346-z_dbg_gen_00286_inp_hr | 20250611171318-z_dbg_gen_00440_inp_hr | 463.1 | 59.5 | 779 |
| PHerc0500P2 | 20250825181934-3 | 20250716055230-z_dbg_gen_00377_inp_hr | 521.9 | 57.6 | 906 |
| PHerc0500P2 | 20250611171318-z_dbg_gen_00440_inp_hr | 20250611153346-z_dbg_gen_00286_inp_hr | 533.1 | 55.7 | 958 |
| PHerc0814 | 20250928235954-auto_grown_20250928235953722_copy | 20250928235953-auto_grown_20250928235953722 | 417.5 | 88.9 | 470 |
| PHerc0814 | 20260226113324-auto_grown_20260226113324624_abf | 20250925182632-auto_grown_20250925182632715 | 384.9 | 80.1 | 481 |
| PHerc0814 | 20260226110425-auto_grown_20260226110425097_abf | 20250925182632-auto_grown_20250925182632715 | 344.9 | 73.8 | 468 |
| PHerc0814 | 20250925182632-auto_grown_20250925182632715 | 20250928235953-auto_grown_20250928235953722 | 2246.6 | 67.4 | 3332 |
| PHerc0814 | 20250926165636-auto_trace_20250926165636789 | 20250925204843-auto_grown_20250925204843950 | 2392.0 | 54.8 | 4361 |
| PHerc0814 | 20260226121302-auto_grown_20260226121302716_abf | 20250926051122-auto_grown_20250926051122829 | 257.6 | 53.2 | 484 |
| PHerc0814 | 20250925204843-auto_grown_20250925204843950 | 20250926165636-auto_trace_20250926165636789 | 2443.4 | 52.1 | 4690 |
| PHerc0814 | 20250925222237-auto_grown_20250925222237459 | 20251001060526-auto_grown_20251001060526760 | 918.7 | 51.0 | 1803 |
| PHerc0009B | 20250511200236 | 20250510172639 | 656.5 | 57.6 | 1139 |
| PHerc0009B | 20250919131352-auto_grown_20250919061352722_inp_hr | 20250919132115-auto_grown_20250919062115592_inp_hr | 1403.8 | 55.6 | 2524 |
| PHerc0009B | 20250919124917-auto_grown_20250919054917419_inp_hr | 20250919135433-auto_grown_20250919065433578_inp_hr | 805.7 | 52.0 | 1551 |

## Where the overlap is (10 traces >= 25 % coincident)
![top 10 overlays](top10_overlays.png)
Red = nodes within 4 vx of an adjacent-winding trace. PHerc0139 w045 and w046 show the same red pattern and the same uncovered region: most likely one sheet traced twice, with one winding label off by one. PHerc1667 w012 lies within 4 vx of the merged w011 trace over one 25 cm² patch (86 % of w012; median distance 2.6 vx): most likely the same sheet traced twice (w012 and the merged w011). The grey inside it is small holes in that one patch.
## Files
- `patches.csv`: every coincident patch ≥ 2.5 mm² (scroll, volume, segment, winding, neighbour, grid row/col, area, 3D centre in voxels).
- `fig_coincident_by_winding.png`: coincident % per winding per scroll.
