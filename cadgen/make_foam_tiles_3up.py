"""Face-down, pinless tiles for a bought 150 mm cube, 3 per plate (L layout).
The back-right quadrant is left empty for the AMS prime tower.
Plate A: -y (front-left), +x (front-right), -x (back-left)
Plate B: +y (front-left), +z (front-right), -z (back-left)
"""
import shutil, sys
import make_cubes as M

M.PINS = []
DST = M.OUT / "foam_cube_textured_plate"
SP = M.TAG + 8
POS = [(-SP / 2, -SP / 2), (SP / 2, -SP / 2), (-SP / 2, SP / 2)]   # FL, FR, BL (y- = front)

for old in DST.glob("S*_plate*.stl"):
    old.unlink()
for k in range(4):
    tiles = []
    for j, (name, _, _) in enumerate(M.FACES):
        tid = 6 * k + j
        w, b = M.tile(tid)
        if not M.verify(w, b, tid):
            sys.exit(f"S{k} {name} id {tid} decode FAIL")
        tiles.append((w, b))
    for plate, sl in (("A", tiles[:3]), ("B", tiles[3:])):
        w = M.union([t[0].translate([x, y, 0]) for t, (x, y) in zip(sl, POS)])
        b = M.union([t[1].translate([x, y, 0]) for t, (x, y) in zip(sl, POS)])
        M.write_stl(w, DST / f"S{k}_plate{plate}_white.stl")
        M.write_stl(b, DST / f"S{k}_plate{plate}_black.stl")
        bb = w.bounding_box()
        print(f"S{k} plate {plate}: {bb[3]-bb[0]:.1f} x {bb[4]-bb[1]:.1f} mm, 3 tiles, all decode OK")
shutil.copy(M.OUT / "cubes.json", DST / "cubes.json")
