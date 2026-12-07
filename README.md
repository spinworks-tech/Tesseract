# The Tesseract (`S0`–`S3`)

3D-printable **15 cm (150 mm)** fiducial marker cubes for metric scale and pose reference when 3D-scanning an environment with a standard camera.

Each of the four cubes (**`S0`**, **`S1`**, **`S2`**, **`S3`**) carries **6 unique 112.5 mm `DICT_4X4_50` tags** (one per face, 24 unique IDs total: `0–23`) mounted onto a 150 mm white cube. Because every tag's exact 3D corner coordinates are known in `cubes.json`, any camera view that sees one or more cube faces can establish real-world scale and orientation during photogrammetry or 3D reconstruction.

---

## Cube & Tag Layout

- **Cube size:** `150.0 × 150.0 × 150.0 mm` (15 cm)
- **Tag size:** `112.5 × 112.5 mm` (`6 × 6` cells incl. black border, `18.75 mm` per cell, `1.6 mm` thick)
- **Dictionary:** OpenCV `cv2.aruco.DICT_4X4_50` (4×4 bits + 1-cell black border)
- **Coordinate frame (`cubes.json`):** origin at cube centre, `+z` up, cube stands on `-z`, viewer faces `-y`. Corners are listed in ArUco order (`top-left, top-right, bottom-right, bottom-left` seen from outside).

| Cube | `-y` (Front) | `+x` (Right) | `-x` (Left) | `+y` (Back) | `+z` (Top) | `-z` (Bottom) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **S0** | `0` | `1` | `2` | `3` | `4` | `5` |
| **S1** | `6` | `7` | `8` | `9` | `10` | `11` |
| **S2** | `12` | `13` | `14` | `15` | `16` | `17` |
| **S3** | `18` | `19` | `20` | `21` | `22` | `23` |

> Open [CUBE_VIEWER.html](CUBE_VIEWER.html) or [LABELING_GUIDE.html](LABELING_GUIDE.html) in a browser for an interactive 3D preview and exact tag orientation on every face.

---

## Repository Structure

```text
the-tesseract/
├── README.md
├── pyproject.toml            # uv / Python dependencies (Linux & Windows)
├── CUBE_VIEWER.html          # Interactive 3D preview of cubes S0–S3
├── LABELING_GUIDE.html       # Printable orientation & gluing guide
├── viewer_template.html      # HTML template used by cadgen/make_viewer.py
│
├── bamboo_smooth_plate/      # Pinless tiles (face-up) for bought 150 mm cubes
│   ├── cubes.json
│   └── S{0..3}_plate{A,B}_{white,black}.stl
│
├── bamboo_textured_plate/    # Pinless tiles (face-down, 3-up L layout) for bought 150 mm cubes
│   ├── cubes.json
│   ├── S0_plate.3mf
│   └── S{0..3}_plate{A,B}_{white,black}.stl
│
├── printer/                  # Fully 3D-printed cube bodies, keyed-pin tiles, & centring jig
│   ├── cubes.json
│   ├── S{0..3}_tiles_plate{A,B}_{white,black}.stl
│   ├── cube/
│   │   ├── cube_body_150mm_white.stl   # Solid 150 mm body with keyed 3-pin holes
│   │   ├── hollow_box_white.stl        # Hollow 150 mm shell (1.6 mm walls)
│   │   └── hollow_lid_white.stl        # Glue-on lid for hollow_box_white.stl
│   └── centering/
│       ├── centring_jig_150mm.stl      # Two diagonal interlocking L-halves (both on 1 plate)
│       ├── centring_jig_150mm_half.stl # Single L-half (print 2x)
│       └── centring_jig_150mm.3mf
│
└── cadgen/                   # Python CAD & viewer generators (manifold3d, numpy, opencv)
    ├── make_cubes.py         # Keyed-pin tiles, solid cube body, and cubes.json
    ├── make_hollow.py        # Hollow box + lid STLs
    ├── make_foam_tiles.py    # Pinless face-up tiles (smooth plate)
    ├── make_foam_tiles_3up.py# Pinless face-down 3-up tiles (textured plate)
    ├── make_jig.py           # Diagonal interlocking centring jig STLs
    └── make_viewer.py        # Generates CUBE_VIEWER.html
```

---

## Printing & Assembly Options

### Option 1: Bought 15 cm White / Foam Cube + Pinless Tiles
Use the files in `bamboo_textured_plate/` (face-down on textured PEI plate, 3 tiles per plate) or `bamboo_smooth_plate/` (face-up on smooth plate):
1. Print Plate A and Plate B (`*_white.stl` + `*_black.stl` merged as a two-colour print in Bambu Studio) for each cube `S0`–`S3`.
2. Print the centring jig from `printer/centering/centring_jig_150mm.stl` (two diagonal interlocking L-halves, `152.8 mm` inside skirt for slightly oversized foam cubes).
3. Interlock the two jig halves over each cube face, check orientation in `CUBE_VIEWER.html`, and glue each tile into the `113.0 mm` window.

### Option 2: Fully 3D-Printed Cube + Keyed-Pin Tiles
Use the files in `printer/`:
1. Print either `printer/cube/cube_body_150mm_white.stl` or the lighter hollow version (`hollow_box_white.stl` + `hollow_lid_white.stl`).
2. Print `printer/S{0..3}_tiles_plate{A,B}_{white,black}.stl`. Each tile has 3 pins in an asymmetric L-pattern that only fit one way round into the cube face holes.

---

## Regenerating Assets (`cadgen/`)

Requirements are defined in [pyproject.toml](pyproject.toml) (`manifold3d`, `numpy`, `opencv-python-headless`) and work with [`uv`](https://docs.astral.sh/uv/) on both **Linux** and **Windows**:

```bash
# Sync dependencies into .venv (optional; `uv run` does this automatically)
uv sync

# Run any generator script (example: centring jig)
uv run python cadgen/make_jig.py
```

*(Note: `make_cubes.py` sets `OUT = Path(__file__).parent`, so running scripts in `cadgen/` writes outputs into `cadgen/`.)*
