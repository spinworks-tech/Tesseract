"""Centring jig for gluing tag tiles onto a 150 mm cube (two diagonal interlocking L-halves).
A flat frame with a window the size of a tile, and a skirt that hooks over all four cube edges.
Print frame-down (skirt pointing up); drop the two halves together around a cube face.
"""
import math
import sys
import manifold3d as mf
from make_cubes import OUT, box, write_stl

CUBE = 150.0
TILE = float(sys.argv[1]) if len(sys.argv) > 1 else 112.5   # measured tile size, mm
WIN_CLEAR = 0.25      # window = tile + 2 x 0.25 mm
SKIRT_CLEAR = 1.4     # skirt inside = cube + 2 x 1.4 mm (1.0 mm looser per side than 0.4 mm)
FRAME_T = 2.0
SKIRT_T = 1.6
SKIRT_H = 10.0

MITER_CLEAR = 0.2     # gap along the y = x diagonal cut between halves
JOINT_CLEAR = 0.15    # clearance around each dovetail pocket
TAB_NECK = 3.5        # half-width of dovetail neck at cut line
TAB_HEAD = 5.0        # half-width of dovetail tip
TAB_DEPTH = 4.5       # protrusion across the diagonal cut
PLATE_SHIFT = 5.0     # (+x, -y) shift per half on print plate (14.1 mm diagonal separation)

w = TILE + 2 * WIN_CLEAR
si = CUBE + 2 * SKIRT_CLEAR
so = si + 2 * SKIRT_T
h = so / 2
frame = box(-h, -h, 0, h, h, FRAME_T) - box(-w / 2, -w / 2, -1, w / 2, w / 2, FRAME_T + 1)
skirt = box(-h, -h, FRAME_T, h, h, FRAME_T + SKIRT_H) - box(-si / 2, -si / 2, FRAME_T - 1, si / 2, si / 2, FRAME_T + SKIRT_H + 1)
jig = frame + skirt

# Split along diagonal y = x in (u, v) coords (u along y=x, v perpendicular; half_a is v <= 0)
u_mid = ((w + si) / 4) * math.sqrt(2)
tab_2d = mf.CrossSection([[
    (u_mid - TAB_NECK, -1.0),
    (u_mid + TAB_NECK, -1.0),
    (u_mid + TAB_NECK, 0.0),
    (u_mid + TAB_HEAD, TAB_DEPTH),
    (u_mid - TAB_HEAD, TAB_DEPTH),
    (u_mid - TAB_NECK, 0.0),
]])
pocket_2d = tab_2d.offset(JOINT_CLEAR, mf.JoinType.Miter)

tab = tab_2d.extrude(FRAME_T).rotate([0, 0, 45])
pocket = pocket_2d.extrude(FRAME_T + 2).translate([0, 0, -1]).rotate([0, 0, 45])
keep_a = box(-2 * so, -2 * so, -1, 2 * so, -MITER_CLEAR / 2, FRAME_T + SKIRT_H + 1).rotate([0, 0, 45])

half_a = (jig ^ keep_a) + tab - pocket.rotate([0, 0, 180])
half_b = half_a.rotate([0, 0, 180])
assert (half_a ^ half_b).volume() < 1e-6, "interlocking halves overlap when assembled"

plate = half_a.translate([PLATE_SHIFT, -PLATE_SHIFT, 0]) + half_b.translate([-PLATE_SHIFT, PLATE_SHIFT, 0])

name_plate = OUT / "centring_jig_150mm.stl"
name_half = OUT / "centring_jig_150mm_half.stl"
write_stl(plate, name_plate)
write_stl(half_a, name_half)

bb = plate.bounding_box()
print(f"window {w:.2f} mm, skirt inside {si:.2f} mm, outside {so:.2f} mm, "
      f"plate bbox {bb[3]-bb[0]:.1f} x {bb[4]-bb[1]:.1f} x {bb[5]-bb[2]:.1f} mm, "
      f"{plate.volume()/1000:.1f} cm3 ~{plate.volume()/1000*1.24:.0f} g, "
      f"parts {len(plate.decompose())}, ok {plate.status() == mf.Error.NoError and half_a.status() == mf.Error.NoError}")
print("wrote", name_plate, "and", name_half)
