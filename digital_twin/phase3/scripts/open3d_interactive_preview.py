# Interactive Open3D preview for the Phase-3 virtual inspection point clouds.
#
# Click-drag rotates the part; mouse wheel zooms; middle/right drag pans.
# Press N for next part, P for previous part, R to reset the view.
#
# Run with the normal Python interpreter (NOT inside FreeCAD):
#   python open3d_interactive_preview.py

import glob
import os

import numpy as np
import open3d as o3d

SHARED = r"D:\桌面\MAKA\digital_twin\phase3"
SCAN_DIR = os.path.join(SHARED, "open3d_scans")
files = sorted(glob.glob(os.path.join(SCAN_DIR, "part_*.ply")))

if not files:
    raise RuntimeError("No Open3D scan PLY files found in " + SCAN_DIR)

state = {"idx": 0}
pcd = o3d.io.read_point_cloud(files[0])

vis = o3d.visualization.VisualizerWithKeyCallback()
vis.create_window(
    window_name="MAKA Phase 3 - Open3D Virtual Inspection",
    width=1600,
    height=1000,
)

vis.add_geometry(pcd)
render_opt = vis.get_render_option()
render_opt.background_color = np.asarray([0.02, 0.03, 0.05])
render_opt.point_size = 2.0
vis.reset_view_point(True)


def load_part(index: int) -> None:
    path = files[index]
    new_pcd = o3d.io.read_point_cloud(path)
    pcd.points = new_pcd.points
    pcd.colors = new_pcd.colors
    pcd.normals = new_pcd.normals
    vis.update_geometry(pcd)
    vis.update_renderer()
    print(f"Showing {os.path.basename(path)} ({len(pcd.points)} points)")


def next_part(_vis) -> bool:
    state["idx"] = (state["idx"] + 1) % len(files)
    load_part(state["idx"])
    return False


def previous_part(_vis) -> bool:
    state["idx"] = (state["idx"] - 1) % len(files)
    load_part(state["idx"])
    return False


def reset_view(_vis) -> bool:
    vis.reset_view_point(True)
    vis.update_renderer()
    return False


vis.register_key_callback(ord("N"), next_part)
vis.register_key_callback(ord("P"), previous_part)
vis.register_key_callback(ord("R"), reset_view)

print("MAKA Open3D viewer")
print("Drag: rotate | Wheel: zoom | Right/Middle drag: pan")
print("Keys: N next part, P previous part, R reset view")
print("Loaded:", files[0], "points:", len(pcd.points))

vis.run()
vis.destroy_window()
