"""Tag tiles for a bought 150 mm cube (e.g. polystyrene), printed on a SMOOTH plate.
Pattern is in the top 3 layers (face up) so the visible side is a matte top surface, not the
glossy bed side. Flat back, no pins. Same 1.6 mm thickness -> cubes.json is unchanged.
"""
import shutil, sys
import numpy as np
import cv2
from make_cubes import OUT, TAG, CELL, CODE_T, TILE_T, FACES, DICT, box, union, write_stl, arrange

DST = OUT / "foam_cube_smooth_plate"
DST.mkdir(exist_ok=True)
Z0 = TILE_T - CODE_T   # code layer from 1.0 to 1.6 mm


def tile(tag_id):
    """Print frame = viewer frame: x right, y up, visible face at the top (z = TILE_T)."""
    img = cv2.aruco.generateImageMarker(DICT, tag_id, 6)
    white, black = [box(-TAG / 2, -TAG / 2, 0, TAG / 2, TAG / 2, Z0)], []
    for r in range(6):
        for c in range(6):
            x0 = c * CELL - TAG / 2
            y1 = TAG / 2 - r * CELL                  # image row 0 = top = +y
            (white if img[r, c] else black).append(box(x0, y1 - CELL, Z0, x0 + CELL, y1, TILE_T))
    return union(white), union(black)


def verify(white, black, tag_id):
    ppm = 4
    size = int((TAG + 2 * CELL) * ppm)
    img = np.full((size, size), 255, np.uint8)
    # seen from above: col = x, row = -y
    pts = [np.round(np.column_stack([np.asarray(p)[:, 0], -np.asarray(p)[:, 1]]) * ppm + size / 2).astype(np.int32)
           for p in black.slice(Z0 + CODE_T / 2).to_polygons()]
    cv2.fillPoly(img, pts, 0)
    _, ids, _ = cv2.aruco.ArucoDetector(DICT).detectMarkers(img)
    assert (white ^ black).volume() < 1e-6, "parts overlap"
    return ids is not None and np.ravel(ids).tolist() == [tag_id]


for k in range(4):
    tiles = []
    for j, (name, _, _) in enumerate(FACES):
        tid = 6 * k + j
        w, b = tile(tid)
        ok = verify(w, b, tid)
        print(f"S{k} {name:>2} id {tid:2d}  decode {'OK' if ok else 'FAIL'}")
        if not ok:
            sys.exit(1)
        tiles.append((w, b))
    for plate, sl in (("A", tiles[:4]), ("B", tiles[4:])):
        w, b = arrange(sl)
        write_stl(w, DST / f"S{k}_plate{plate}_white.stl")
        write_stl(b, DST / f"S{k}_plate{plate}_black.stl")
shutil.copy(OUT / "cubes.json", DST / "cubes.json")
print("written to", DST)
