# Public-mesh duplicate-trace audit (Vesuvius Challenge open data)

**Correction (19 Dec 2026):** every distance in this audit is now exact (ghostkit 0.3: point-to-triangle distance to the neighbour mesh, leaving out triangles that span mesh tears). The 18 Dec version measured to a 4× densified point cloud, which read small gaps about 0.5 vx too large, so it undercounted coincident area. Headline: **14.4 % → 15.9 %** of traced area coincident (1819 → 2009 cm²), patches ≥ 2.5 mm² 4638 → 4817, traces ≥ 25 % coincident 10 → 13. Every table below is re-measured; the conclusions are unchanged.

Generated 18 Dec 2026 with [ghostkit](https://github.com/EconLearn/ghostkit) (public). Data: Vesuvius Challenge open data, CC BY-NC 4.0, bucket `vesuvius-challenge-open-data`, anonymous listing on 18 Dec 2026. Every number below is measured. Reproduce any scroll with `ghostkit --batch <dir of windings>`.

## Headline
- Across **116 winding-labelled traces that have a traced adjacent winding** on 5 scrolls (12656 cm² of traced-mesh area; some sheets are published in two versions, so some surface is counted twice), **2009 cm² (15.9 %) lies within 4 voxels of an adjacent-winding trace** (coincident: the two traces share voxels there).
- That coincident area falls into **4817 patches ≥ 2.5 mm²**; the largest is **33.0 cm²** (PHerc0139 w045 v 20260325000000-w046_20260325).
- **13 traces have ≥ 25 % of their area coincident** with an adjacent winding. These are the best candidates for a sheet traced twice, or for a winding label off by one: PHerc1667 w012 (91 %), PHerc0139 w045 (86 %), PHerc0139 w046 (85 %), PHerc0139 w042 (66 %), PHerc0139 w041 (63 %), PHerc0172 w076 (36 %), PHercParis4 w126 (one of two versions, 32 %), PHercParis4 w126 (one of two versions, 29 %)….
- Coincident ≠ wrong: windings do touch where the scroll is crushed. A large coincident patch means the two traces sample the **same voxels**, so ink rendered there cannot be assigned to one winding from the render alone. Check those regions before using them for winding-specific work.

- **Not covered:** 46 more winding-labelled meshes on these volumes have no traced adjacent winding and are not in the per-winding tables: 44 PHercParis4 multi-winding block meshes (`w010-027`, `w028-037` … `w113-115`, `w046-052_jordi`, `w053-058_jordi`) and PHerc1667 w018 and w023.
## Method
- One canonical volume per scroll (the same traces are re-projected on several scans; listed below). For each winding-labelled trace, the neighbours are the traces of the adjacent windings (w±1; w±2 for PHerc1447, where only every second winding is traced, and for PHercParis4, where each mesh spans two windings (`w116-117`, `w118-119` …), so the adjacent wrap is w±2 in the label).
- Per node: exact 3D distance to the nearest neighbour trace, taken as a triangle mesh (ghostkit 0.3 `Surface`; each valid grid cell = two triangles). Area per node = measured node spacing² × voxel size².
- **coincident** = distance ≤ 4 vx; **patch** = 8-connected coincident nodes with area ≥ 2.5 mm²; the patch centre is the mean 3D position (level-0 voxels of that volume). Distances are in voxels of the listed volume (µm column).
- Unlabelled sets (auto-grown / z-range segments without winding numbers) are reported separately, for the scrolls with no winding labels, as all-pairs overlap within one volume (unlabelled segments on the volumes of the labelled scrolls are not audited): there, coincident = overlapping (duplicate) traces.
- Some segments publish two meshes (`…um.tifxyz` and `…um-t2.tifxyz`): all 38 segments of PHerc0139, all 46 of PHerc0500P2, and 7 of the 19 in PHerc0814. **For those segments the `-t2` mesh was audited** (verified by re-measuring each variant's area against the stored results). Every other segment, and every segment of the other scrolls, has a single mesh, and that mesh was audited. A segment is never compared with its own other variant, so those pairs do not inflate the duplicate counts. The plain and `-t2` meshes differ by 1-5 % in area on the segments checked. Flags close to their thresholds (PHerc0139 w026 at 25.4 % v the 25 % line; per-pair dedupe shares of 56 % (PHerc0814 `…121302716_abf` 55.9 %, PHerc0500P2 `_00440` 56.0 %) and 47.7 % (PHerc0500P2 `_00354`)) are `-t2` meshes and could cross on the plain mesh. The PHerc0814 and PHerc0009B dedupe shares at 48-52 % are single meshes, so the variant cannot move them, but they are still close to the line. The numbers here are exact for the variant audited.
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
Median over traces: nearest-wrap 10.6 vx, 77 % within 15 vx, coincident 18.6 %.

| winding | area cm² | nearest-wrap median vx | % within 15 vx | coincident cm² | coincident % | patches ≥ 2.5 mm² | largest mm² |
|---|---|---|---|---|---|---|---|
| w023 | 32.47 | 18.8 | 34.1 | 3.204 | 9.87 | 1 | 315.12 |
| w024 | 34.15 | 14.5 | 52.3 | 6.307 | 18.47 | 2 | 317.32 |
| w025 | 36.25 | 12.2 | 67.3 | 7.125 | 19.66 | 3 | 375.69 |
| w026 | 41.25 | 9.8 | 80.1 | 10.46 | 25.36 | 4 | 605.47 |
| w027 | 39.79 | 9.9 | 75.7 | 10.961 | 27.54 | 4 | 623.06 |
| w028 | 39.98 | 10.6 | 75.0 | 9.207 | 23.03 | 7 | 428.52 |
| w029 | 40.04 | 10.2 | 79.2 | 9.332 | 23.31 | 11 | 389.31 |
| w030 | 40.11 | 10.7 | 78.7 | 8.582 | 21.39 | 12 | 401.17 |
| w031 | 40.32 | 9.7 | 82.0 | 9.309 | 23.09 | 14 | 382.46 |
| w032 | 40.95 | 8.6 | 88.1 | 9.268 | 22.63 | 29 | 295.27 |
| w033 | 41.56 | 8.7 | 88.1 | 7.168 | 17.25 | 24 | 228.29 |
| w034 | 41.48 | 9.3 | 82.2 | 7.71 | 18.59 | 28 | 471.1 |
| w035 | 22.57 | 8.0 | 85.3 | 5.229 | 23.17 | 20 | 297.84 |
| w036 | 31.21 | 10.9 | 77.4 | 1.847 | 5.92 | 12 | 13.57 |
| w037 | 33.18 | 10.7 | 77.4 | 2.41 | 7.26 | 19 | 23.02 |
| w038 | 34.89 | 11.0 | 76.8 | 2.535 | 7.27 | 8 | 66.4 |
| w039 | 36.83 | 12.3 | 68.0 | 3.682 | 10.0 | 5 | 201.36 |
| w040 | 39.02 | 13.2 | 60.8 | 5.04 | 12.92 | 12 | 125.92 |
| w041 | 38.42 | 2.3 | 92.0 | 24.143 | 62.83 | 12 | 2264.28 |
| w042 | 36.79 | 2.0 | 92.7 | 24.23 | 65.85 | 10 | 2278.88 |
| w043 | 38.74 | 11.6 | 73.0 | 4.146 | 10.7 | 30 | 56.61 |
| w044 | 38.81 | 12.6 | 65.1 | 3.451 | 8.89 | 23 | 52.32 |
| w045 | 38.63 | 0.1 | 96.8 | 33.137 | 85.77 | 3 | 3295.2 |
| w046 | 38.72 | 0.1 | 95.4 | 32.812 | 84.74 | 3 | 3258.83 |
| w047 | 38.53 | 15.3 | 48.8 | 1.433 | 3.72 | 15 | 15.86 |
| w048 | 38.51 | 10.8 | 74.9 | 4.414 | 11.46 | 32 | 62.67 |
| w049 | 41.97 | 11.9 | 66.4 | 5.851 | 13.94 | 31 | 165.04 |
| w050 | 16.17 | 8.8 | 88.2 | 3.949 | 24.42 | 11 | 137.78 |
| w051 | 57.81 | 11.1 | 74.5 | 7.28 | 12.59 | 28 | 411.48 |
| w052 | 59.09 | 9.5 | 84.2 | 11.611 | 19.65 | 33 | 474.13 |
| w053 | 58.57 | 9.5 | 80.3 | 12.439 | 21.24 | 33 | 453.44 |
| w054 | 63.13 | 9.2 | 79.1 | 13.577 | 21.51 | 42 | 406.29 |
| w055 | 60.23 | 9.7 | 77.3 | 11.515 | 19.12 | 54 | 403.71 |
| w056 | 53.79 | 10.6 | 76.4 | 7.264 | 13.51 | 41 | 158.35 |
| w057 | 57.31 | 10.6 | 77.8 | 5.54 | 9.67 | 30 | 106.94 |
| w058 | 56.36 | 10.4 | 79.2 | 5.709 | 10.13 | 35 | 99.95 |
| w059 | 55.01 | 13.9 | 55.0 | 2.834 | 5.15 | 18 | 63.37 |

## PHerc0172 (volume 20241024131838, 7.91 µm; neighbours w±1)
Median over traces: nearest-wrap 13.4 vx, 61 % within 15 vx, coincident 8.9 %.

| winding | area cm² | nearest-wrap median vx | % within 15 vx | coincident cm² | coincident % | patches ≥ 2.5 mm² | largest mm² |
|---|---|---|---|---|---|---|---|
| w052 | 72.95 | 18.1 | 29.4 | 1.155 | 1.58 | 12 | 46.36 |
| w053 | 74.34 | 15.5 | 46.0 | 2.458 | 3.31 | 16 | 92.99 |
| w054 | 75.83 | 15.1 | 49.2 | 3.8 | 5.01 | 23 | 93.17 |
| w055 | 77.73 | 14.9 | 50.5 | 3.62 | 4.66 | 32 | 75.29 |
| w056 | 79.41 | 14.9 | 51.1 | 2.762 | 3.48 | 27 | 31.39 |
| w057 | 80.97 | 14.9 | 50.5 | 2.818 | 3.48 | 26 | 38.7 |
| w058 | 82.24 | 15.1 | 49.2 | 3.067 | 3.73 | 30 | 49.27 |
| w059 | 71.75 | 15.4 | 47.3 | 2.929 | 4.08 | 29 | 49.28 |
| w060 | 71.56 | 16.6 | 39.1 | 2.412 | 3.37 | 24 | 28.24 |
| w061 | 85.74 | 18.5 | 30.0 | 2.348 | 2.74 | 22 | 27.2 |
| w062 | 96.71 | 17.8 | 30.8 | 1.186 | 1.23 | 9 | 22.91 |
| w063 | 102.94 | 16.0 | 42.4 | 2.592 | 2.52 | 20 | 41.49 |
| w064 | 114.85 | 14.2 | 55.9 | 6.988 | 6.08 | 50 | 75.9 |
| w065 | 113.87 | 13.2 | 63.6 | 10.115 | 8.88 | 78 | 113.41 |
| w066 | 113.66 | 12.5 | 68.0 | 15.005 | 13.2 | 91 | 291.01 |
| w067 | 112.96 | 12.8 | 65.1 | 14.306 | 12.66 | 87 | 291.68 |
| w068 | 112.69 | 11.6 | 70.8 | 21.672 | 19.23 | 75 | 519.13 |
| w069 | 139.49 | 11.4 | 64.8 | 31.275 | 22.42 | 86 | 929.79 |
| w070 | 111.38 | 11.0 | 72.1 | 23.287 | 20.91 | 91 | 375.74 |
| w071 | 110.98 | 12.2 | 67.1 | 16.537 | 14.9 | 84 | 343.0 |
| w072 | 110.14 | 13.0 | 65.2 | 10.91 | 9.91 | 72 | 139.61 |
| w073 | 109.67 | 12.7 | 68.5 | 9.724 | 8.87 | 84 | 75.99 |
| w074 | 108.98 | 12.1 | 73.6 | 11.386 | 10.45 | 91 | 88.4 |
| w075 | 108.21 | 10.4 | 70.8 | 31.611 | 29.21 | 41 | 2640.0 |
| w076 | 85.98 | 8.2 | 73.2 | 31.366 | 36.48 | 27 | 2751.48 |
| w077 | 82.06 | 13.4 | 61.3 | 9.204 | 11.22 | 60 | 103.2 |
| w078 | 85.2 | 13.8 | 55.6 | 16.672 | 19.57 | 46 | 976.51 |
| w079 | 84.55 | 13.3 | 55.6 | 21.918 | 25.92 | 22 | 1337.2 |
| w080 | 66.45 | 12.9 | 61.5 | 15.369 | 23.13 | 35 | 655.82 |
| w081 | 63.11 | 13.0 | 61.0 | 12.337 | 19.55 | 50 | 358.03 |
| w082 | 72.91 | 15.0 | 50.1 | 11.989 | 16.44 | 35 | 641.66 |
| w083 | 73.77 | 13.9 | 54.4 | 13.551 | 18.37 | 38 | 282.67 |
| w084 | 50.49 | 11.8 | 64.8 | 11.623 | 23.02 | 30 | 537.34 |
| w085 | 65.24 | 14.7 | 51.9 | 5.839 | 8.95 | 35 | 116.46 |
| w086 | 65.27 | 14.4 | 55.3 | 2.78 | 4.26 | 26 | 21.88 |
| w087 | 64.52 | 13.2 | 63.6 | 6.743 | 10.45 | 41 | 204.78 |
| w088 | 71.31 | 12.8 | 66.4 | 7.804 | 10.94 | 47 | 223.79 |
| w089 | 70.53 | 13.5 | 61.4 | 4.182 | 5.93 | 35 | 43.65 |
| w090 | 70.61 | 13.4 | 62.9 | 4.567 | 6.47 | 37 | 72.44 |
| w091 | 70.34 | 12.8 | 67.2 | 5.244 | 7.45 | 38 | 72.3 |
| w092 | 71.74 | 12.4 | 67.8 | 6.71 | 9.35 | 44 | 100.75 |
| w093 | 73.77 | 13.2 | 61.0 | 5.642 | 7.65 | 49 | 51.38 |
| w094 | 52.44 | 11.9 | 72.9 | 3.494 | 6.66 | 37 | 27.74 |
| w095 | 58.76 | 15.7 | 46.6 | 2.143 | 3.65 | 21 | 30.25 |

## PHerc1447 (volume 20250521151220, 8.64 µm; neighbours w±2)
Median over traces: nearest-wrap 26.4 vx, 6 % within 15 vx, coincident 0.1 %.

| winding | area cm² | nearest-wrap median vx | % within 15 vx | coincident cm² | coincident % | patches ≥ 2.5 mm² | largest mm² |
|---|---|---|---|---|---|---|---|
| w058 | 21.87 | 26.4 | 4.5 | 0.015 | 0.07 | 0 | 0.0 |
| w060 | 22.58 | 23.2 | 9.2 | 0.035 | 0.16 | 0 | 0.0 |
| w062 | 23.58 | 27.2 | 6.0 | 0.015 | 0.07 | 0 | 0.0 |

## PHerc1667 (volume 20231117161658, 7.91 µm; neighbours w±1)
Median over traces: nearest-wrap 13.2 vx, 57 % within 15 vx, coincident 17.8 %.

| winding | area cm² | nearest-wrap median vx | % within 15 vx | coincident cm² | coincident % | patches ≥ 2.5 mm² | largest mm² |
|---|---|---|---|---|---|---|---|
| w011 | 26.96 | 22.5 | 31.4 | 3.048 | 11.3 | 2 | 253.52 |
| w011 | 1240.98 | 514.0 | 3.1 | 27.234 | 2.19 | 3 | 2674.63 |
| w012 | 29.22 | 1.2 | 99.3 | 26.525 | 90.79 | 1 | 2648.51 |
| w013 | 180.81 | 98.5 | 6.1 | 3.742 | 2.07 | 5 | 309.15 |
| w028 | 56.59 | 20.2 | 36.7 | 8.131 | 14.37 | 12 | 666.04 |
| w029 | 58.44 | 13.3 | 55.3 | 15.48 | 26.49 | 18 | 650.06 |
| w030 | 59.18 | 14.2 | 52.9 | 12.763 | 21.56 | 22 | 526.48 |
| w031 | 53.23 | 12.6 | 60.2 | 10.389 | 19.52 | 25 | 374.71 |
| w032 | 54.71 | 13.4 | 56.5 | 9.199 | 16.82 | 36 | 224.48 |
| w033 | 48.6 | 14.1 | 53.6 | 7.05 | 14.51 | 33 | 105.05 |
| w034 | 47.52 | 12.6 | 59.9 | 8.311 | 17.49 | 38 | 93.48 |
| w035 | 50.84 | 11.9 | 61.7 | 9.769 | 19.22 | 33 | 110.9 |
| w036 | 49.72 | 13.0 | 56.6 | 8.821 | 17.74 | 38 | 214.62 |
| w037 | 41.45 | 10.9 | 65.9 | 8.024 | 19.36 | 43 | 101.06 |
| w038 | 44.25 | 10.6 | 66.6 | 8.408 | 19.0 | 59 | 59.38 |
| w039 | 45.68 | 11.9 | 60.6 | 8.125 | 17.79 | 44 | 54.49 |
| w040 | 38.42 | 12.3 | 58.2 | 7.165 | 18.65 | 31 | 140.9 |
| w041 | 32.07 | 18.8 | 41.0 | 3.817 | 11.9 | 27 | 34.51 |

## PHercParis4 (volume 20230205180739, 7.91 µm; neighbours w±2)
Median over traces: nearest-wrap 15.4 vx, 48 % within 15 vx, coincident 19.4 %.

| winding | area cm² | nearest-wrap median vx | % within 15 vx | coincident cm² | coincident % | patches ≥ 2.5 mm² | largest mm² |
|---|---|---|---|---|---|---|---|
| w116 | 322.91 | 22.5 | 28.1 | 32.401 | 10.03 | 69 | 605.52 |
| w116 | 358.19 | 23.9 | 25.3 | 32.06 | 8.95 | 54 | 1434.41 |
| w118 | 325.41 | 16.3 | 44.2 | 53.67 | 16.49 | 92 | 2360.17 |
| w118 | 362.47 | 15.9 | 45.9 | 64.458 | 17.78 | 104 | 2231.01 |
| w120 | 328.07 | 16.2 | 45.1 | 61.427 | 18.72 | 80 | 2826.25 |
| w120 | 367.37 | 15.6 | 47.4 | 65.825 | 17.92 | 120 | 1102.45 |
| w122 | 330.11 | 16.1 | 46.2 | 63.853 | 19.34 | 84 | 1310.46 |
| w122 | 373.07 | 15.3 | 48.8 | 72.465 | 19.42 | 106 | 1005.61 |
| w124 | 336.31 | 14.2 | 52.2 | 73.651 | 21.9 | 112 | 1293.13 |
| w124 | 393.39 | 12.8 | 56.9 | 93.058 | 23.66 | 133 | 2352.25 |
| w126 | 370.94 | 9.0 | 67.1 | 109.174 | 29.43 | 162 | 1481.21 |
| w126 | 443.99 | 7.8 | 73.1 | 143.641 | 32.35 | 202 | 2783.35 |
| w128 | 411.08 | 11.1 | 61.1 | 100.607 | 24.47 | 163 | 1693.84 |
| w128 | 415.69 | 11.9 | 58.3 | 88.759 | 21.35 | 214 | 1154.3 |

## Unlabelled sets (no winding numbers): all-pairs overlap within one volume
| scroll | volume | traces | traces with a coincident node | traces with a patch ≥ 2.5 mm² | overlap cm² (sum, counted on both traces of a pair) | largest overlap patch mm² |
|---|---|---|---|---|---|---|
| PHerc0009B | 20250521125136 | 18 | 18 | 16 | 140.7 | 1753.13 |
| PHerc0343P | 20250521134555 | 8 | 8 | 6 | 1.4 | 8.19 |
| PHerc0500P2 | 20250820143440 | 46 | 46 | 41 | 151.5 | 835.01 |
| PHerc0814 | 20250804134230 | 19 | 19 | 19 | 275.0 | 2435.97 |

## Dedupe list: unlabelled auto-grown sets (per-pair shares)
Mesh pairs where **≥ 50 %** of one mesh lies within 4 vx of **one other single mesh** of the same volume. Each pair is measured on its own: a's nodes against b only; shared area = a's coincident patches ≥ 2.5 mm² against b, divided by a's area. These are the most likely **duplicate traces** of the same sheet.
Where a mesh has a second partner within 1 point (5 pairs, e.g. PHerc0500P2 `_00275`: 97.0 % v `_00377`, 96.8 % v `_00506`), it is a three-way duplicate and the single name under "duplicated by" is arbitrary.
Meshes: the `-t2` variant where a segment publishes one (the variant the rest of this audit used), otherwise the single mesh.
*Correction (18 Dec): an earlier version credited coincident patches found against all neighbours to the nearest one. Where a mesh touches two meshes in one region, that overstated a pair by up to ~24 points. This section replaces it; per-scroll counts are compared below.*

- **PHerc0500P2: 19 of 46 public meshes are ≥ 50 % duplicates of another single mesh** (meshes: 46 t2; earlier version: 22).
- **PHerc0814: 8 of 19 public meshes are ≥ 50 % duplicates of another single mesh** (meshes: 12 single, 7 t2; earlier version: 8).
- **PHerc0009B: 4 of 18 public meshes are ≥ 50 % duplicates of another single mesh** (meshes: 18 single; earlier version: 6).
- **PHerc0343P: 0 of 8 public meshes are ≥ 50 % duplicates of another single mesh** (meshes: 8 single; earlier version: 0).

| scroll | mesh (≥ 50 % covered) | duplicated by | shared mm² | % of mesh | mesh area mm² |
|---|---|---|---|---|---|
| PHerc0500P2 | 20250611153340-z_dbg_gen_00275 | 20250716055230-z_dbg_gen_00377_inp_hr | 317.9 | 97.0 | 328 |
| PHerc0500P2 | 20250611161023-z_dbg_gen_00205_inp_hr | 20250716055236-z_dbg_gen_00356_inp_hr | 339.0 | 89.9 | 377 |
| PHerc0500P2 | 20250609204953-z_dbg_gen_00612 | 20250716055230-z_dbg_gen_00377_inp_hr | 500.0 | 88.8 | 563 |
| PHerc0500P2 | 20250611133823-z_dbg_gen_00130_inp_hr | 20250716055236-z_dbg_gen_00356_inp_hr | 404.5 | 84.3 | 480 |
| PHerc0500P2 | 20250716055229-z_dbg_gen_00371_inp_hr | 20250611171745-z_dbg_gen_00225_inp_hr | 465.9 | 83.4 | 559 |
| PHerc0500P2 | 20250611171745-z_dbg_gen_00225_inp_hr | 20250716055229-z_dbg_gen_00371_inp_hr | 475.0 | 81.4 | 583 |
| PHerc0500P2 | 20250611132918-z_dbg_gen_00302_inp_hr | 20250716055231-z_dbg_gen_00473_inp_hr | 702.8 | 81.3 | 864 |
| PHerc0500P2 | 20250716055236-z_dbg_gen_00356_inp_hr | 20250611134135-z_dbg_gen_00331_inp_hr | 673.7 | 80.0 | 842 |
| PHerc0500P2 | 20250611134135-z_dbg_gen_00331_inp_hr | 20250716055236-z_dbg_gen_00356_inp_hr | 670.0 | 78.9 | 849 |
| PHerc0500P2 | 20250611153347-z_dbg_gen_00105_inp_hr | 20250611171318-z_dbg_gen_00440_inp_hr | 354.5 | 77.1 | 460 |
| PHerc0500P2 | 20250716055231-z_dbg_gen_00473_inp_hr | 20250611132918-z_dbg_gen_00302_inp_hr | 704.1 | 76.1 | 925 |
| PHerc0500P2 | 20250611173014-z_dbg_gen_00506_inp_hr | 20250716055230-z_dbg_gen_00377_inp_hr | 648.2 | 75.1 | 863 |
| PHerc0500P2 | 20250716055232-z_dbg_gen_00505_inp_hr | 20250611172135-z_dbg_gen_00346_inp_hr | 571.8 | 67.2 | 850 |
| PHerc0500P2 | 20250611172135-z_dbg_gen_00346_inp_hr | 20250716055232-z_dbg_gen_00505_inp_hr | 569.5 | 65.4 | 870 |
| PHerc0500P2 | 20250716055230-z_dbg_gen_00377_inp_hr | 20250611173014-z_dbg_gen_00506_inp_hr | 642.4 | 62.9 | 1021 |
| PHerc0500P2 | 20250611170257-z_dbg_gen_00308_inp_hr | 20250611132918-z_dbg_gen_00302_inp_hr | 719.4 | 61.9 | 1162 |
| PHerc0500P2 | 20250611153346-z_dbg_gen_00286_inp_hr | 20250611171318-z_dbg_gen_00440_inp_hr | 470.3 | 60.4 | 779 |
| PHerc0500P2 | 20250825181934-3 | 20250716055230-z_dbg_gen_00377_inp_hr | 532.3 | 58.8 | 906 |
| PHerc0500P2 | 20250611171318-z_dbg_gen_00440_inp_hr | 20250611153346-z_dbg_gen_00286_inp_hr | 536.8 | 56.0 | 958 |
| PHerc0814 | 20250928235954-auto_grown_20250928235953722_copy | 20250928235953-auto_grown_20250928235953722 | 423.9 | 90.3 | 470 |
| PHerc0814 | 20260226113324-auto_grown_20260226113324624_abf | 20250925182632-auto_grown_20250925182632715 | 401.9 | 83.6 | 481 |
| PHerc0814 | 20260226110425-auto_grown_20260226110425097_abf | 20250925182632-auto_grown_20250925182632715 | 364.9 | 78.0 | 468 |
| PHerc0814 | 20250925182632-auto_grown_20250925182632715 | 20250928235953-auto_grown_20250928235953722 | 2287.5 | 68.7 | 3332 |
| PHerc0814 | 20250926165636-auto_trace_20250926165636789 | 20250925204843-auto_grown_20250925204843950 | 2443.1 | 56.0 | 4361 |
| PHerc0814 | 20260226121302-auto_grown_20260226121302716_abf | 20250926051122-auto_grown_20250926051122829 | 270.5 | 55.9 | 484 |
| PHerc0814 | 20250925204843-auto_grown_20250925204843950 | 20250926165636-auto_trace_20250926165636789 | 2499.9 | 53.3 | 4690 |
| PHerc0814 | 20250925222237-auto_grown_20250925222237459 | 20251001060526-auto_grown_20251001060526760 | 933.1 | 51.8 | 1803 |
| PHerc0009B | 20250511200236 | 20250510172639 | 719.3 | 63.1 | 1139 |
| PHerc0009B | 20250919131352-auto_grown_20250919061352722_inp_hr | 20250919132115-auto_grown_20250919062115592_inp_hr | 1441.3 | 57.1 | 2524 |
| PHerc0009B | 20250919124917-auto_grown_20250919054917419_inp_hr | 20250919135433-auto_grown_20250919065433578_inp_hr | 821.2 | 53.0 | 1551 |
| PHerc0009B | 20250919132115-auto_grown_20250919062115592_inp_hr | 20250919131352-auto_grown_20250919061352722_inp_hr | 1449.1 | 50.3 | 2882 |

## Where the overlap is (the top 10 of the 13 traces >= 25 % coincident)
![top 10 overlays](top10_overlays.png)
The overlays were drawn with the version 0.2 distances (before the 19 Dec correction); the same 10 traces are the top 10 with exact distances, and the red areas are slightly larger now.
Red = nodes within 4 vx of an adjacent-winding trace. PHerc0139 w045 and w046 show the same red pattern and the same uncovered region: most likely one sheet traced twice, with one winding label off by one. PHerc1667 w012 lies within 4 vx of the merged w011 trace over one 26.5 cm² patch (91 % of w012; median distance 1.2 vx): most likely the same sheet traced twice (w012 and the merged w011). The grey inside it is small holes in that one patch.
## Files
- `patches.csv`: every coincident patch ≥ 2.5 mm² (scroll, volume, segment, winding, neighbour, grid row/col, area, 3D centre in voxels).
- `fig_coincident_by_winding.png`: coincident % per winding per scroll.
