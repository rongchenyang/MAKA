# Extract CalculiX displacement at the 30 synthetic inspection points.
# Run in FreeCAD's Python console:
# exec(open(r"D:\文档\deepseek-harness\default-workspace\extract_blade_results.py", encoding="utf-8").read())

import csv
import math
import os
import FreeCAD as App

shared = r"D:\桌面\MAKA\digital_twin\vmware_share\phase2_servo"
points_file = os.path.join(shared, "v4_inspection_points_nominal.csv")
if App.ActiveDocument.getObject("TipFinishT2_15N") is not None:
    output_file = os.path.join(shared, "v5_fea_30point_t2_finish_15N.csv")
else:
    output_file = os.path.join(shared, "v5_fea_30point_test_load.csv")

doc = App.ActiveDocument
candidates = [o for o in doc.Objects if o.isDerivedFrom("Fem::FemResultObject")]
if not candidates:
    raise RuntimeError("No FEM result object found")
# Use the most recently created result, so a new cutting-load run does not
# accidentally extract the previous 10 N validation field.
res = candidates[-1]

if not res.DisplacementVectors:
    raise RuntimeError("Result object has no displacement vectors")

node_coords = res.Mesh.FemMesh.Nodes
node_disp = {
    int(nid): vec
    for nid, vec in zip(res.NodeNumbers, res.DisplacementVectors)
}

with open(points_file, encoding="utf-8", newline="") as f:
    points = list(csv.DictReader(f))

rows = []
max_distance = 0.0
for p in points:
    # Source inspection points are in inches; the FEM model is in mm.
    x = float(p["x_nominal_in"]) * 25.4
    y = float(p["y_nominal_in"]) * 25.4
    z = float(p["z_nominal_in"]) * 25.4

    nearest_id = None
    nearest_d2 = float("inf")
    for nid, coord in node_coords.items():
        dx = coord.x - x
        dy = coord.y - y
        dz = coord.z - z
        d2 = dx * dx + dy * dy + dz * dz
        if d2 < nearest_d2:
            nearest_d2 = d2
            nearest_id = nid

    distance = math.sqrt(nearest_d2)
    max_distance = max(max_distance, distance)
    disp = node_disp.get(nearest_id)
    if disp is None:
        disp_x = disp_y = disp_z = 0.0
    else:
        disp_x, disp_y, disp_z = float(disp.x), float(disp.y), float(disp.z)

    normal_y = float(p["normal_y"])
    normal_z = float(p["normal_z"])
    normal_disp = disp_y * normal_y + disp_z * normal_z

    rows.append({
        "point_id": p["point_id"],
        "pair_id": p["pair_id"],
        "pair_key": p["pair_key"],
        "side": p["side"],
        "span_u": p["span_u"],
        "chord_fraction": p["chord_fraction"],
        "x_mm": x,
        "y_mm": y,
        "z_mm": z,
        "nearest_fem_node": nearest_id,
        "nearest_distance_mm": distance,
        "ux_mm": disp_x,
        "uy_mm": disp_y,
        "uz_mm": disp_z,
        "u_magnitude_mm": math.sqrt(disp_x ** 2 + disp_y ** 2 + disp_z ** 2),
        "u_normal_mm": normal_disp,
    })

with open(output_file, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

print("result object:", res.Name)
print("nodes:", len(node_coords))
print("displacement vectors:", len(res.DisplacementVectors))
print("inspection points:", len(rows))
print("largest nearest-node distance (mm):", max_distance)
print("max displacement magnitude (mm):",
      max(abs(r["u_magnitude_mm"]) for r in rows))
print("saved:", output_file)
