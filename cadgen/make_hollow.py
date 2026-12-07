"""Hollow 150 mm body for the marker cubes: an open-top box + a glue-on lid.
Outside size, hole positions and the tag frame are identical to cube_body_150mm_white.stl,
so the same tiles and cubes.json apply. Pin holes go through the 1.6 mm wall (pins are 2.4 mm).
"""
import numpy as np
import manifold3d as mf
from make_cubes import OUT, CUBE, FACES, PINS, HOLE_D, box, union, write_stl

WALL = 1.6        # 4 lines at 0.4 mm
LIP_H = 4.0       # lid locating lip height
CLEAR = 0.2       # lip-to-wall clearance per side
H = CUBE / 2


def holes():
    out = []
    for _, n, u in FACES:
        n, u = np.array(n, float), np.array(u, float)
        r = np.cross(u, n)
        M = np.hstack([np.column_stack([r, u, -n]), (n * H)[:, None]])
        for px, py in PINS:
            cyl = mf.Manifold.cylinder(WALL + 2.0, HOLE_D / 2, HOLE_D / 2, 48).translate([px, py, -1.0])
            out.append(cyl.transform(M.tolist()))
    return union(out)


top = H - WALL                       # box rim height = underside of lid
outer = box(-H, -H, -H, H, H, top)
inner = box(-H + WALL, -H + WALL, -H + WALL, H - WALL, H - WALL, top + 1)
shell = outer - inner

lip_o = H - WALL - CLEAR
lip_i = lip_o - WALL
lid = (box(-H, -H, top, H, H, H)
       + (box(-lip_o, -lip_o, top - LIP_H, lip_o, lip_o, top)
          - box(-lip_i, -lip_i, top - LIP_H - 1, lip_i, lip_i, top + 1)))

hs = holes()
shell, lid = shell - hs, lid - hs

# print orientation: box on its bottom face, lid upside down (smooth +z face on the bed)
write_stl(shell.translate([0, 0, H]), OUT / "hollow_box_white.stl")
flip = [[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, H]]
write_stl(lid.transform(flip), OUT / "hollow_lid_white.stl")

assembled = shell + lid
for name, m in (("box", shell), ("lid", lid), ("assembled", assembled)):
    print(f"{name:9s} {m.volume() / 1000:6.1f} cm3  ~{m.volume() / 1000 * 1.24:5.0f} g PLA  "
          f"genus {m.genus()}  ok {m.status() == mf.Error.NoError}")
bb = assembled.bounding_box()
print("assembled bbox:", [round(v, 2) for v in bb])
print("box/lid overlap cm3:", round((shell ^ lid).volume() / 1000, 4))
