# Repair material/fixed-constraint references, then run CalculiX static analysis.
# Execute in FreeCAD's Python console:
# exec(open(r"D:\文档\deepseek-harness\default-workspace\run_blade_solver.py", encoding="utf-8").read())

import os
import FreeCAD as App
import FreeCADGui
import ObjectsFem

doc = App.ActiveDocument
analysis = doc.getObject("Analysis")
geom = doc.getObject("Rotor37PaperBSpline")
mesh = doc.getObject("FEMMeshGmsh")

if analysis is None:
    raise RuntimeError("Analysis object not found")
if geom is None:
    raise RuntimeError("Rotor37PaperBSpline object not found")
if mesh is None:
    raise RuntimeError("FEMMeshGmsh object not found")
if mesh.FemMesh.NodeCount == 0:
    raise RuntimeError("FEMMeshGmsh has no nodes; generate the mesh first")

# --- Repair material ---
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

# --- Rebuild fixed constraint on platform/root faces ---
for name in ("FixedPlatform", "TipLoad10N"):
    if doc.getObject(name) is not None:
        doc.removeObject(name)

bbox = geom.Shape.BoundBox
platform_limit = bbox.XMin + 11.0
platform_faces = []
for i, face in enumerate(geom.Shape.Faces, 1):
    if face.BoundBox.XMax <= platform_limit:
        platform_faces.append(f"Face{i}")

if not platform_faces:
    raise RuntimeError(
        "No platform faces found. Geometry bbox={}; limit={}".format(
            bbox, platform_limit
        )
    )

faces = geom.Shape.Faces
tip_face_index = max(
    range(1, len(faces) + 1),
    key=lambda i: faces[i - 1].BoundBox.Center.x,
)
tip_face = f"Face{tip_face_index}"

fixed = ObjectsFem.makeConstraintFixed(doc, "FixedPlatform")
fixed.References = [(geom, platform_faces)]
analysis.addObject(fixed)

force = ObjectsFem.makeConstraintForce(doc, "TipLoad10N")
force.References = [(geom, tip_face)]
force.Force = "10.0 N"
analysis.addObject(force)

# --- CalculiX solver ---
ccx_path = r"D:\digital_twin\bin\ccx.exe"
if not os.path.exists(ccx_path):
    raise RuntimeError("CalculiX executable not found: " + ccx_path)

App.ParamGet(
    "User parameter:BaseApp/Preferences/Mod/Fem/Ccx"
).SetString("ccxBinaryPath", ccx_path)

solver = doc.getObject("CalculiXCcxTools")
if solver is None:
    solver = ObjectsFem.makeSolverCalculiXCcxTools(doc, "CalculiXCcxTools")
    analysis.addObject(solver)

solver.AnalysisType = "static"
solver.GeometricalNonlinearity = False
solver.ThermoMechSteadyState = False
solver.MatrixSolverType = "default"
solver.SplitInputWriter = False

doc.recompute()
doc.save()

print("material:", mat_obj.Material)
print("platform faces:", len(platform_faces), platform_faces)
print("fixed refs:", fixed.References)
print("force refs:", force.References)
print("mesh nodes:", mesh.FemMesh.NodeCount)
print("solver:", solver.Name)

FreeCADGui.Selection.clearSelection()
FreeCADGui.Selection.addSelection(doc.Name, solver.Name)
FreeCADGui.runCommand("FEM_SolverRun")
print("Solver run command sent.")
