"""Generate 3D-printable ArUco marker cubes (150 mm, DICT_4X4_50) for a Bambu A1 + AMS lite.

Design
- Body: plain 150 mm white cube, 3 blind alignment holes per face (keyed L-pattern, so a tile
  only fits one way round). No pockets, so nothing has to bridge on the bed-side face.
- Tiles: 112.5 mm two-colour tag plates, printed FACE DOWN (code is in the first 3 layers,
  so the AMS only swaps a handful of times per plate). 3 pins on the back key into the body.
- Cube Sk carries IDs 6k..6k+5 on faces (-y, +x, -x, +y, +z, -z).
Frame: origin at cube centre, z up, cube stands on its -z face, you face its -y side.
Side tags: top edge points +z. Top/bottom tags: top edge points +y (toward the back).
"""
import json, struct, sys
from pathlib import Path
import numpy as np
import cv2
import manifold3d as mf

OUT = Path(__file__).parent
CUBE = 150.0          # body edge, mm
TAG = 112.5           # tag edge incl. black border (6 cells)
CELL = TAG / 6        # 18.75 mm
CODE_T = 0.6          # two-colour code layer (3 x 0.2 mm)
TILE_T = 1.6          # total plate thickness
PIN_D, PIN_H = 4.0, 2.4
HOLE_D, HOLE_DEPTH = 4.4, 3.0
PINS = [(-40.0, -40.0), (40.0, -40.0), (40.0, 40.0)]   # viewer coords; top-left left out = key
FACES = [  # name, outward normal, tag "up"
    ("-y", (0, -1, 0), (0, 0, 1)), ("+x", (1, 0, 0), (0, 0, 1)),
    ("-x", (-1, 0, 0), (0, 0, 1)), ("+y", (0, 1, 0), (0, 0, 1)),
    ("+z", (0, 0, 1), (0, 1, 0)), ("-z", (0, 0, -1), (0, 1, 0)),
]
DICT = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)


def box(x0, y0, z0, x1, y1, z1):
    return mf.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def union(parts):
    return mf.Manifold.batch_boolean(parts, mf.OpType.Add) if parts else mf.Manifold()


def write_stl(m, path):
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]
    t = np.asarray(mesh.tri_verts)
    with open(path, "wb") as f:
        f.write(b"marker cube".ljust(80, b" "))
        f.write(struct.pack("<I", len(t)))
        for a, b, c in t:
            p0, p1, p2 = v[a], v[b], v[c]
            n = np.cross(p1 - p0, p2 - p0)
            n = n / (np.linalg.norm(n) or 1)
            f.write(struct.pack("<12fH", *n, *p0, *p1, *p2, 0))


def tile(tag_id):
    """Return (white, black) manifolds in print orientation: visible face at z=0, centred on origin.
    Print frame: x = viewer right, y = -viewer up, z = into the cube."""
    img = cv2.aruco.generateImageMarker(DICT, tag_id, 6)  # 6x6, 0 = black, 255 = white
    white, black = [], []
    for r in range(6):
        for c in range(6):
            x0 = c * CELL - TAG / 2
            y0 = r * CELL - TAG / 2          # image row r -> print y (row 0 = viewer top = print -y)
            (white if img[r, c] else black).append(box(x0, y0, 0, x0 + CELL, y0 + CELL, CODE_T))
    white.append(box(-TAG / 2, -TAG / 2, CODE_T, TAG / 2, TAG / 2, TILE_T))
    for px, py in PINS:
        white.append(mf.Manifold.cylinder(PIN_H + 0.2, PIN_D / 2, PIN_D / 2, 48)
                     .translate([px, -py, TILE_T - 0.2]))
    return union(white), union(black)


def body():
    m = box(-CUBE / 2, -CUBE / 2, -CUBE / 2, CUBE / 2, CUBE / 2, CUBE / 2)
    holes = []
    for _, n, u in FACES:
        n, u = np.array(n, float), np.array(u, float)
        r = np.cross(u, n)
        # local hole along +z, then map local (x=r, y=u, z=-n) and place at face
        R = np.column_stack([r, u, -n])
        for px, py in PINS:
            cyl = mf.Manifold.cylinder(HOLE_DEPTH + 0.5, HOLE_D / 2, HOLE_D / 2, 48).translate([px, py, -0.5])
            M = np.hstack([R, (n * CUBE / 2)[:, None]])
            holes.append(cyl.transform(M.tolist()))
    return m - union(holes)


def verify(white, black, tag_id):
    """Slice the black part through the code layer, view it from the visible side, decode it."""
    px_per_mm = 4
    size = int((TAG + 2 * CELL) * px_per_mm)
    img = np.full((size, size), 255, np.uint8)
    off = size / 2
    # all contours in one call so holes (inside the black border) stay white; col = x, row = print y
    pts = [np.round(np.asarray(p) * px_per_mm + off).astype(np.int32)
           for p in black.slice(CODE_T / 2).to_polygons()]
    cv2.fillPoly(img, pts, 0)
    corners, ids, _ = cv2.aruco.ArucoDetector(DICT).detectMarkers(img)
    assert white.status() == mf.Error.NoError and black.status() == mf.Error.NoError
    assert (white ^ black).volume() < 1e-6, "parts overlap"
    return ids is not None and np.ravel(ids).tolist() == [tag_id]


def arrange(parts, spacing=TAG + 8):
    w, b = [], []
    for i, (wm, bm) in enumerate(parts):
        dx = (i % 2 - 0.5) * spacing
        dy = (i // 2 - 0.5) * spacing if len(parts) > 2 else 0
        w.append(wm.translate([dx, dy, 0])); b.append(bm.translate([dx, dy, 0]))
    return union(w), union(b)


def main(cubes=range(4)):
    write_stl(body(), OUT / "cube_body_150mm_white.stl")
    meta = {"dictionary": "DICT_4X4_50", "units": "mm", "tag_size": TAG,
            "frame": "origin at cube centre, z up, cube stands on -z, you face its -y side",
            "corner_order": "ArUco: top-left, top-right, bottom-right, bottom-left (seen from outside)",
            "cubes": {}}
    d = CUBE / 2 + TILE_T
    for k in cubes:
        tiles, faces = [], {}
        for j, (name, n, u) in enumerate(FACES):
            tid = 6 * k + j
            w, b = tile(tid)
            ok = verify(w, b, tid)
            print(f"S{k} {name:>2} id {tid:2d}  decode {'OK' if ok else 'FAIL'}")
            if not ok:
                sys.exit(1)
            tiles.append((w, b))
            n, u = np.array(n, float), np.array(u, float)
            r = np.cross(u, n); c = n * d; h = TAG / 2
            cs = [c - r * h + u * h, c + r * h + u * h, c + r * h - u * h, c - r * h - u * h]
            faces[name] = {"id": tid, "corners": [[round(float(x), 3) for x in p] for p in cs]}
        meta["cubes"][f"S{k}"] = faces
        for plate, sl in (("A", tiles[:4]), ("B", tiles[4:])):
            w, b = arrange(sl)
            write_stl(w, OUT / f"S{k}_tiles_plate{plate}_white.stl")
            write_stl(b, OUT / f"S{k}_tiles_plate{plate}_black.stl")
    (OUT / "cubes.json").write_text(json.dumps(meta, indent=1))
    print("body volume cm3:", round(body().volume() / 1000, 1))


if __name__ == "__main__":
    main()
