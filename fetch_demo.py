"""Download the public demo meshes (tifxyz, ~25 MB total) from the Vesuvius Challenge open-data bucket into ./data/<scroll>/ (one folder per scroll, as --batch expects).
Data: Vesuvius Challenge open data (CC BY-NC 4.0), https://vesuvius-challenge-open-data.s3.amazonaws.com
"""
import os, urllib.request
B = 'https://vesuvius-challenge-open-data.s3.amazonaws.com'
MESHES = {
    'PHerc1447_w058': '/PHerc1447/segments/20260928183143-w058/mesh/20260928183143-on-20250521151220-8.64um.tifxyz',
    'PHerc1447_w060': '/PHerc1447/segments/20260928183144-w060/mesh/20260928183144-on-20250521151220-8.64um.tifxyz',
    'PHerc1447_w062': '/PHerc1447/segments/20260928183145-w062/mesh/20260928183145-on-20250521151220-8.64um.tifxyz',
    'PHerc0172_w063': '/PHerc0172/segments/20251107063327-w063_20251107063327215_flatboi/mesh/20251107063327-on-20241024131838-7.91um.tifxyz',
    'PHerc0172_w064': '/PHerc0172/segments/20251107110950-w064_20251107110950052_flatboi/mesh/20251107110950-on-20241024131838-7.91um.tifxyz',
    'PHerc0172_w065': '/PHerc0172/segments/20251109232817-w065_20251109232817724_flatboi/mesh/20251109232817-on-20241024131838-7.91um.tifxyz',
    'PHerc0172_w066': '/PHerc0172/segments/20251110110112-w066_20251110110112608_flatboi/mesh/20251110110112-on-20241024131838-7.91um.tifxyz',
}
for name, path in MESHES.items():
    d = os.path.join('data', name.split('_')[0], name); os.makedirs(d, exist_ok=True)   # data/<scroll>/<scroll>_wNNN
    for f in ('meta.json', 'x.tif', 'y.tif', 'z.tif'):
        dst = os.path.join(d, f)
        if not os.path.exists(dst):
            urllib.request.urlretrieve(f'{B}{path}/{f}', dst)
    print('ok', name)
