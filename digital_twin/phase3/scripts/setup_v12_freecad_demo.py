# Update the current FreeCAD FEM document with the v12 T2 finishing load case
# for visual demonstration.
#
# Important:
#   v12 was solved with a nodal load at inspection point 8 in CalculiX
#   (normal 2.602 N + spanwise tangential 5.204 N).  FreeCAD's standard
#   Force constraint can only reference geometric faces/edges/vertices, not an
#   arbitrary mesh node.  This script therefore applies the same total loads
#   as equivalent pressure-face loads and adds a marker at point 8.  It is a
#   demonstration script; the exact v12 nodal field remains in
#   v12_fea_T2finish_midspan_normal_plus_tangent_30points.csv.
#
# Run in FreeCAD's Python console:
# exec(open(r"D:\文档\deepseek-harness\default-workspace\setup_v12_freecad_demo.py", encoding="utf-8").read())

import csv
import os
import Part
import FreeCAD as App
import ObjectsFem

SHARED = r"D:\桌面\MAKA\digital_twin\vmware_share\phase2_servo"
POINTS_CSV = os.path.join(SHARED, "v4_inspection_points_nominal.csv")
SAVE_PATH = os.path.join(SHARED, "v12_freecad_demo.FCStd")

FN = 2.602
FT = 5.204

doc = App.ActiveDocument
geom = doc.getObject("Rotor37PaperBSpline")
analysis = doc.getObject("Analysis")
mesh = doc.getObject("FEMMeshGmsh")

if doc is None:
    raise RuntimeError("No active FreeCAD document")
if geom is None:
    raise RuntimeError("Rotor37PaperBSpline not found")
if analysis is None:
    raise RuntimeError("Analysis container not found")
if mesh is None:
    raise RuntimeError("FEMMeshGmsh not found")
if mesh.FemMesh.NodeCount == 0:
    raise RuntimeError("FreeCAD mesh is empty")

# ------------------------------------------------------------------
# Material: keep the existing FEM MaterialSolid and make its values explicit.
# ------------------------------------------------------------------
mat_obj = doc.getObject("MaterialSolid")
if mat_obj is None:
    mat_obj = ObjectsFem.makeMaterialSolid(doc, "MaterialSolid")
    analysis.addObject(mat_obj)
mat = mat_obj.Material
mat["Name"] = "Ti-6Al-4V"
mat["YoungsModulus"] = "114000 MPa"
mat["PoissonRatio"] = "0.34"
mat["Density"] = "4430 kg/m^3"
mat_obj.Material = mat
mat_obj.References = []
mat_obj.Label = "Ti-6Al-4V"

# ------------------------------------------------------------------
# Read point 8 (pressure side, span 0.5, chord 0.5).
# ------------------------------------------------------------------
if not os.path.exists(POINTS_CSV):
    raise RuntimeError("Inspection-point CSV not found: " + POINTS_CSV)
with open(POINTS_CSV, encoding="utf-8", newline="") as f:
    point = next(r for r in csv.DictReader(f) if r["point_id"] == "8")

target = App.Vector(
    float(point["x_nominal_in"]) * 25.4,
    float(point["y_nominal_in"]) * 25.4,
    float(point["z_nominal_in"]) * 25.4,
)

# ------------------------------------------------------------------
# Find the pressure-side face nearest to point 8.
# ------------------------------------------------------------------
best = None
for i, face in enumerate(geom.Shape.Faces, 1):
    try:
        dist = face.distToShape(Part.Vertex(target))[0]
    except Exception:
        continue
    if best is None or dist < best[0]:
        best = (dist, i, face)

if best is None:
    # Fallback for OCC versions where Face.distToShape is unavailable.
    best = min(
        (
            ((face.BoundBox.Center - target).Length, i, face)
            for i, face in enumerate(geom.Shape.Faces, 1)
        ),
        key=lambda item: item[0],
    )
face_index = best[1]
pressure_face = f"Face{face_index}"
print("pressure-side face:", pressure_face, "distance mm:", best[0])

# Tip face normal is used to define the spanwise tangential direction.
faces = geom.Shape.Faces
tip_index = max(
    range(1, len(faces) + 1),
    key=lambda i: faces[i - 1].BoundBox.Center.x,
)
tip_face = f"Face{tip_index}"
print("direction reference face:", tip_face)

# ------------------------------------------------------------------
# Remove old axial validation load and any previous v12 demo loads.
# ------------------------------------------------------------------
for name in (
    "TipLoad10N",
    "TipFinishT2_15N",
    "V12_T2_Normal_2p602N",
    "V12_T2_Tangent_5p204N",
):
    obj = doc.getObject(name)
    if obj is not None:
        doc.removeObject(name)

# Hide old results so they are not mistaken for the v12 result.
for obj in doc.Objects:
    try:
        if obj.isDerivedFrom("Fem::FemResultObject") and obj.ViewObject is not None:
            obj.ViewObject.Visibility = False
    except Exception:
        pass

# ------------------------------------------------------------------
# Equivalent v12 loads on the pressure-side face.
# ------------------------------------------------------------------
normal = ObjectsFem.makeConstraintForce(doc, "V12_T2_Normal_2p602N")
normal.References = [(geom, pressure_face)]
normal.Force = f"{FN} N"
normal.Label = "V12 T2 normal 2.602 N (equiv. face load @P8)"
analysis.addObject(normal)

tangent = ObjectsFem.makeConstraintForce(doc, "V12_T2_Tangent_5p204N")
tangent.References = [(geom, pressure_face)]
tangent.Force = f"{FT} N"
tangent.Direction = (geom, [tip_face])
# The tip face normal points toward the root; reverse it so the span tangent
# matches the +X direction used in the v12 CalculiX/load calculation.
tangent.Reversed = True
tangent.Label = "V12 T2 span tangent 5.204 N (equiv. face load @P8)"
analysis.addObject(tangent)

# ------------------------------------------------------------------
# Visual load-point marker at point 8.
# ------------------------------------------------------------------
if doc.getObject("V12_LoadPoint_P8") is not None:
    doc.removeObject("V12_LoadPoint_P8")
marker = doc.addObject("Part::Feature", "V12_LoadPoint_P8")
marker.Label = "V12 Load Point P8 (2.602 N normal + 5.204 N tangent)"
marker.Shape = Part.makeSphere(0.5, target)
if marker.ViewObject is not None:
    marker.ViewObject.ShapeColor = (1.0, 0.0, 0.0)
    marker.ViewObject.Visibility = True

# Keep the solver present and static.
solver = doc.getObject("CalculiXCcxTools")
if solver is not None:
    solver.AnalysisType = "static"
    solver.GeometricalNonlinearity = False
    solver.ThermoMechSteadyState = False
    solver.MatrixSolverType = "default"
    solver.SplitInputWriter = False

doc.recompute()
doc.saveAs(SAVE_PATH)

print("SAVED:", SAVE_PATH)
print("Material:", mat_obj.Material)
print("Normal force object:", normal.Name, normal.Force)
print("Tangent force object:", tangent.Name, tangent.Force)
print("Mesh nodes:", mesh.FemMesh.NodeCount)
print("P8 coordinates (mm):", (target.x, target.y, target.z))
