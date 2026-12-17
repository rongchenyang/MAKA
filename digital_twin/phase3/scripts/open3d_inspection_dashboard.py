# Professional Open3D inspection dashboard for Phase 3.
#
# Interactive scene + information panel:
#   - MAKA branding / phase / data type
#   - current part selector (Previous / Next)
#   - point count, RMS, max absolute deviation, mean
#   - blue-white-red deviation color bar with limits
#   - Open3D instructions
#
# Run with normal Python (not FreeCAD):
#   python open3d_inspection_dashboard.py

import csv
import glob
import os

import numpy as np
import open3d as o3d
import open3d.visualization.gui as gui
import open3d.visualization.rendering as rendering

BASE = r"D:\桌面\MAKA\digital_twin\phase3"
SCAN_DIR = os.path.join(BASE, "open3d_scans")
SUMMARY = os.path.join(BASE, "data", "v13_open3d_scan_summary.csv")

files = sorted(glob.glob(os.path.join(SCAN_DIR, "part_*.ply")))
if not files:
    raise RuntimeError("No scan PLY files found in " + SCAN_DIR)

summary = {}
with open(SUMMARY, encoding="utf-8", newline="") as f:
    for row in csv.DictReader(f):
        summary[int(row["part_id"])] = row

max_abs = max(float(r["total_max_abs_in"]) for r in summary.values())


def make_colorbar(width=300, height=18):
    t = np.linspace(-1.0, 1.0, width)
    colors = np.zeros((width, 3))
    neg = t < 0.0
    pos = ~neg
    colors[neg, 0] = 1.0 + t[neg]
    colors[neg, 1] = 1.0 + t[neg]
    colors[neg, 2] = 1.0
    colors[pos, 0] = 1.0
    colors[pos, 1] = 1.0 - t[pos]
    colors[pos, 2] = 1.0 - t[pos]
    rgb = np.repeat(colors[None, :, :], height, axis=0)
    rgb8 = np.asarray(np.clip(rgb * 255.0, 0, 255), dtype=np.uint8)
    return o3d.geometry.Image(rgb8)


class Dashboard:
    def __init__(self):
        self.index = 0
        self.files = files
        self.summary = summary
        self.max_abs = max_abs

        self.app = gui.Application.instance
        self.app.initialize()
        self.window = self.app.create_window(
            "MAKA Phase 3 | Open3D Virtual Inspection", 1500, 950
        )

        self.scene = gui.SceneWidget()
        self.scene.scene = rendering.Open3DScene(self.window.renderer)
        self.scene.scene.set_background([0.015, 0.022, 0.040, 1.0])

        self.material = rendering.MaterialRecord()
        self.material.shader = "defaultUnlit"
        self.material.point_size = 2.0

        self.panel = gui.ScrollableVert(0.6, gui.Margins(24, 22, 24, 22))
        self.panel.background_color = gui.Color(0.055, 0.070, 0.095, 1.0)

        # Header
        title = gui.Label("MAKA  /  PHASE 3")
        title.text_color = gui.Color(0.93, 0.96, 1.0, 1.0)
        self.panel.add_child(title)

        subtitle = gui.Label("Virtual inspection point cloud")
        subtitle.text_color = gui.Color(0.60, 0.75, 0.88, 1.0)
        self.panel.add_child(subtitle)

        self.status = gui.Label("VIRTUAL DIGITAL-TWIN DATA")
        self.status.text_color = gui.Color(0.45, 0.90, 0.62, 1.0)
        self.panel.add_child(self.status)

        self.panel.add_child(gui.Label(""))
        self.panel.add_child(gui.Label("WORKPIECE"))
        self.part_label = gui.Label("Part 01 / 16")
        self.panel.add_child(self.part_label)

        self.panel.add_child(gui.Label(""))
        self.panel.add_child(gui.Label("DEVIATION STATISTICS (in)"))
        self.stats_label = gui.Label(
            "RMS: -\nMax |dev|: -\nMean: -\nPoints: -"
        )
        self.panel.add_child(self.stats_label)

        self.panel.add_child(gui.Label(""))
        self.panel.add_child(gui.Label("COLOR = NORMAL DEVIATION"))
        self.panel.add_child(gui.ImageWidget(make_colorbar()))
        self.limits_label = gui.Label(
            "Blue  -0.014 in     0     +0.014 in  Red"
        )
        self.panel.add_child(self.limits_label)

        self.panel.add_child(gui.Label(""))
        self.panel.add_child(gui.Label("CONTROLS"))
        buttons = gui.Horiz(0.4)
        prev_btn = gui.Button("Previous")
        next_btn = gui.Button("Next")
        reset_btn = gui.Button("Reset view")
        prev_btn.set_on_clicked(self.previous)
        next_btn.set_on_clicked(self.next)
        reset_btn.set_on_clicked(self.reset)
        buttons.add_child(prev_btn)
        buttons.add_child(next_btn)
        self.panel.add_child(buttons)
        self.panel.add_child(reset_btn)

        self.panel.add_child(gui.Label(""))
        self.panel.add_child(gui.Label("Drag: rotate\nScroll: zoom\nRight/middle drag: pan"))
        self.panel.add_child(gui.Label(""))
        self.panel.add_child(gui.Label("Source: CalculiX + v4c 16-part inspection"))
        self.panel.add_child(gui.Label("Open3D 0.20  |  CalculiX 2.23"))

        self.window.add_child(self.scene)
        self.window.add_child(self.panel)
        self.window.set_on_layout(self.on_layout)

        self.pcd = o3d.io.read_point_cloud(self.files[0])
        self.scene.scene.add_geometry("part", self.pcd, self.material)
        self.scene.scene.show_axes(False)
        self._camera_initialized = False
        self.update_labels()

    def on_layout(self, layout_context):
        r = self.window.content_rect
        panel_width = 375
        self.panel.frame = gui.Rect(r.x, r.y, panel_width, r.height)
        self.scene.frame = gui.Rect(
            r.x + panel_width, r.y, r.width - panel_width, r.height
        )
        if not self._camera_initialized:
            self.focus_view()
            self._camera_initialized = True

    def focus_view(self):
        center = np.asarray(self.pcd.get_center(), dtype=float)
        eye = center + np.asarray([-45.0, 90.0, 65.0], dtype=float)
        self.scene.look_at(center, eye, np.asarray([0.0, 0.0, 1.0]))

    def update_labels(self):
        row = self.summary[self.index + 1]
        self.part_label.text = (
            f"Part {self.index + 1:02d} / {len(self.files):02d}\n"
            f"{os.path.basename(row['scan_file'])}"
        )
        self.stats_label.text = (
            f"RMS:        {float(row['total_rms_in']):.4f}\n"
            f"Max |dev|:  {float(row['total_max_abs_in']):.4f}\n"
            f"Mean:       {float(row['total_mean_in']):.4f}\n"
            f"Points:     {int(row['n_points']):,}"
        )

    def show_part(self, index):
        self.index = index % len(self.files)
        new_pcd = o3d.io.read_point_cloud(self.files[self.index])
        self.scene.scene.remove_geometry("part")
        self.pcd = new_pcd
        self.scene.scene.add_geometry("part", self.pcd, self.material)
        self.update_labels()
        self.scene.force_redraw()
        self.window.set_needs_layout()

    def next(self):
        self.show_part(self.index + 1)

    def previous(self):
        self.show_part(self.index - 1)

    def reset(self):
        self.focus_view()
        self.scene.force_redraw()

    def run(self):
        self.app.run()


if __name__ == "__main__":
    Dashboard().run()
