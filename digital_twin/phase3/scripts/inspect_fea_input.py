# Locate and copy the latest generated CalculiX input deck for inspection.
# The legacy CalculiXCcxTools solver normally uses a temp fcfem_* directory,
# not solver.WorkingDirectory. Run in FreeCAD's Python console:
# exec(open(r"D:\文档\deepseek-harness\default-workspace\inspect_fea_input.py", encoding="utf-8").read())

import glob
import os
import shutil
import tempfile
import FreeCAD as App

doc = App.ActiveDocument
solver = doc.getObject("CalculiXCcxTools")
if solver is None:
    raise RuntimeError("CalculiXCcxTools not found")

print("solver.WorkingDir:", getattr(solver, "WorkingDir", "<missing>"))

temp_root = tempfile.gettempdir()
candidates = []
for pattern in ("fcfem_*", "fem_*"):
    candidates.extend(
        glob.glob(os.path.join(temp_root, pattern, "*.inp"))
    )

if not candidates:
    raise RuntimeError(
        "No .inp found under " + temp_root +
        ". Run the solver once before inspecting."
    )

# Newest input deck is the most recent cutting-load run.
candidates.sort(key=os.path.getmtime, reverse=True)
src = candidates[0]
print("selected input:", src)

shared = r"D:\桌面\MAKA\digital_twin\vmware_share\phase2_servo"
dst = os.path.join(shared, "fea_solver_input_" + os.path.basename(src))
shutil.copy2(src, dst)
print("copied:", dst)

with open(src, encoding="ascii", errors="replace") as f:
    lines = f.readlines()

print("inp lines:", len(lines))
for i, line in enumerate(lines):
    if line.lstrip().upper().startswith("*CLOAD"):
        print("--- CLOAD context ---")
        print("".join(lines[i:i + 8]))
