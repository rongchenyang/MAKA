# FreeCAD demo: add a small local load pad at inspection point 8, then apply
# the v12 T2 finishing loads (2.602 N normal + 5.204 N span tangent) on that pad.
#
# This is a DISPLAY/DEMO geometry: a small cylindrical boss is fused to the
# pressure side so FreeCAD can show local force arrows and mesh.  It is not the
# original blade surface and it is not the exact v12 nodal-load solution.
#
# Run in FreeCAD's Python console:
# exec(open(r"D:\文档\deepseek-harness\default-workspace\setup_v12_local_patch_demo.py", encoding="utf-8").read())

import csv
import os
import Part
import FreeCAD as App
import ObjectsFem
from femmesh.gmshtools import GmshTools

SHARED = r"D:\桌面\MAKA\digital_twin\vmware_share\phase2_servo"
POINTS_CSV = os.path.join(SHARED, "v4_inspection_points_nominal.csv")
SAVE_PATH = os.path.join(SHARED, "v12_local_patch_demo.FCStd")
GMSH_PATH = r"D:\digital_twin\gmsh-4.15.2-Windows64\gmsh.exe"

FN = 2.602
FT = 5.204
PAD_RADIUS = 1.5
PAD_HEIGHT = 0.60
PAD_EMBED = 0.20

doc = App.ActiveDocument
geom = doc.getObject("Rotor37PaperBSpline")
analysis = doc.getObject("Analysis")

if doc is None:
    raise RuntimeError("No active FreeCAD document")
if geom is None:
    raise RuntimeError("Rotor37PaperBSpline not found")
if analysis is None:
    raise RuntimeError("Analysis container not found")

# Always preserve the pre-patch state in a separate file.
doc.saveAs(SAVE_PATH)

# Load P8 information.
with open(POINTS_CSV, encoding="utf-8", newline="") as f:
    point = next(r for r in csv.DictReader(f) if r["point_id"] == "8")

target = App.Vector(
    float(point["x_nominal_in"]) * 25.4,
    float(point["y_nominal_in"]) * 25.4,
    float(point["z_nominal_in"]) * 25.4,
)
normal = App.Vector(0.0, float(point["normal_y"]), float(point["normal_z"]))
normal.normalize()

# Hide old results; geometry/mesh will change.
for obj in doc.Objects:
    try:
        if obj.isDerivedFrom("Fem::FemResultObject") and obj.ViewObject is not None:
            obj.ViewObject.Visibility = False
    except Exception:
        pass

# Remove old mesh, old constraints, old forces, old marker.
for name in (
    "FEMMeshGmsh",
    "FixedPlatform",
    "TipLoad10N",
    "TipFinishT2_15N",
    "V12_T2_Normal_2p602N",
    "V12_T2_Tangent_5p204N",
    "V12_Local_Normal_2p602N",
    "V12_Local_Tangent_5p204N",
    "V12_LoadPoint_P8",
):
    obj = doc.getObject(name)
    if obj is not None:
        doc.removeObject(name)

# ------------------------------------------------------------------
# Create a small local cylindrical load pad and fuse it to the blade.
# The pad sits on the pressure side and protrudes slightly outward.
# ------------------------------------------------------------------
base = target - normal * PAD_EMBED
pad = Part.makeCylinder(PAD_RADIUS, PAD_HEIGHT, base, normal, 360.0)
fused = geom.Shape.fuse(pad).removeSplitter()

if len(fused.Solids) < 1:
    raise RuntimeError("Fuse failed: no solid produced")

geom.Shape = fused
if geom.ViewObject is not None:
    geom.ViewObject.Visibility = True
doc.recompute()

if len(geom.Shape.Solids) != 1:
    raise RuntimeError("Expected one fused blade solid, got %d" % len(geom.Shape.Solids))

# ------------------------------------------------------------------
# Material.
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
# Rebuild the Gmsh mesh on the modified blade + pad.
# ------------------------------------------------------------------
if not os.path.exists(GMSH_PATH):
    raise RuntimeError("Official Gmsh not found: " + GMSH_PATH)
App.ParamGet(
    "User parameter:BaseApp/Preferences/Mod/Fem/Gmsh"
).SetString("gmshBinaryPath", GMSH_PATH)

mesh_obj = ObjectsFem.makeMeshGmsh(doc, "FEMMeshGmsh")
mesh_obj.Shape = geom
mesh_obj.ElementOrder = "2nd"
mesh_obj.SecondOrderLinear = False
mesh_obj.CharacteristicLengthMax = "1.5 mm"
mesh_obj.CharacteristicLengthMin = "0.4 mm"
analysis.addObject(mesh_obj)
doc.recompute()

gm = GmshTools(mesh_obj)
gm.run(True)
print("gmsh exit:", gm.process.exitCode(), gm.process.errorString())
if gm.process.exitCode() != 0:
    raise RuntimeError("Gmsh failed: " + gm.process.errorString())
gm.update_properties()
doc.recompute()

if mesh_obj.FemMesh.NodeCount == 0:
    raise RuntimeError("Gmsh produced an empty mesh")

# ------------------------------------------------------------------
# Fixed platform and local pad loads.
# ------------------------------------------------------------------
bbox = geom.Shape.BoundBox
platform_limit = bbox.XMin + 11.0
platform_faces = []
for i, face in enumerate(geom.Shape.Faces, 1):
    if face.BoundBox.XMax <= platform_limit:
        platform_faces.append(f"Face{i}")
if not platform_faces:
    raise RuntimeError("No platform faces found after fuse")

fixed = ObjectsFem.makeConstraintFixed(doc, "FixedPlatform")
fixed.References = [(geom, platform_faces)]
analysis.addObject(fixed)

# Pad top face: center approximately target + (PAD_HEIGHT-PAD_EMBED)*normal.
pad_top = target + normal * (PAD_HEIGHT - PAD_EMBED)
best_face = None
for i, face in enumerate(geom.Shape.Faces, 1):
    d = (face.BoundBox.Center - pad_top).Length
    if best_face is None or d < best_face[0]:
        best_face = (d, i, face)
pad_face = f"Face{best_face[1]}"
print("pad top face:", pad_face, "distance mm:", best_face[0])

faces = geom.Shape.Faces
tip_index = max(
    range(1, len(faces) + 1),
    key=lambda i: faces[i - 1].BoundBox.Center.x,
)
tip_face = f"Face{tip_index}"

normal_force = ObjectsFem.makeConstraintForce(doc, "V12_Local_Normal_2p602N")
normal_force.References = [(geom, pad_face)]
normal_force.Force = f"{FN} N"
normal_force.Label = "V12 local normal 2.602 N @P8 pad"
analysis.addObject(normal_force)

tangent_force = ObjectsFem.makeConstraintForce(doc, "V12_Local_Tangent_5p204N")
tangent_force.References = [(geom, pad_face)]
tangent_force.Force = f"{FT} N"
tangent_force.Direction = (geom, [tip_face])
# The tip face normal points toward the root; reverse it so the span tangent
# matches the +X direction used in the v12 CalculiX/Load calculation.
tangent_force.Reversed = True
tangent_force.Label = "V12 local span tangent 5.204 N @P8 pad"
analysis.addObject(tangent_force)

# Marker at the true inspection point.
marker = doc.addObject("Part::Feature", "V12_LoadPoint_P8")
marker.Label = "V12 Load Point P8 (local pad demo)"
marker.Shape = Part.makeSphere(0.35, target)
if marker.ViewObject is not None:
    marker.ViewObject.ShapeColor = (1.0, 0.0, 0.0)
    marker.ViewObject.Visibility = True

# Solver.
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
print("mesh nodes:", mesh_obj.FemMesh.NodeCount)
print("pad face:", pad_face)
print("normal force:", normal_force.Force)
print("tangent force:", tangent_force.Force)
