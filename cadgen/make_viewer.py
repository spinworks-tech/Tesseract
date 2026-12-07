"""Build CUBE_VIEWER.html: rotatable 3D previews of cubes S0-S3 showing every tag exactly as it
must sit on the real cube. Tag patterns and face transforms come from the same definitions as the
STLs and cubes.json (make_cubes.FACES, DICT). Pure CSS 3D, no libraries, works offline.
"""
import json
import numpy as np
import cv2
from make_cubes import OUT, FACES, DICT

NAMES = {"-y": "Front", "+x": "Right", "-x": "Left", "+y": "Back", "+z": "Top", "-z": "Bottom"}


def css(v):
    """Cube frame (x right, y back, z up) -> CSS frame (x right, y down, z toward viewer)."""
    return np.array([v[0], -v[2], -v[1]], float)


cubes = []
for k in range(4):
    faces = []
    for j, (name, n, u) in enumerate(FACES):
        n, u = np.array(n, float), np.array(u, float)
        r = np.cross(u, n)
        cols = [css(r), -css(u), css(n)]                      # div x, div y (down), div normal
        assert abs(np.linalg.det(np.column_stack(cols)) - 1) < 1e-9
        tid = 6 * k + j
        bits = (cv2.aruco.generateImageMarker(DICT, tid, 6) > 127).astype(int).tolist()
        faces.append({"name": name, "label": NAMES[name], "id": tid, "bits": bits,
                      "m": [round(float(x), 6) for c in cols for x in c]})
    cubes.append({"name": f"S{k}", "faces": faces})

html = (OUT / "viewer_template.html").read_text(encoding="utf-8").replace("__DATA__", json.dumps(cubes))
(OUT / "CUBE_VIEWER.html").write_text(html, encoding="utf-8")
print("wrote", OUT / "CUBE_VIEWER.html")
