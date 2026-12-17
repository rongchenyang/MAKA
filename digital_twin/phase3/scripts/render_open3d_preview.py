import numpy as np
import open3d as o3d
pcd = o3d.io.read_point_cloud(r"D:\桌面\MAKA\digital_twin\phase3\open3d_scans\part_01.ply")
pts = np.asarray(pcd.points)
cols = np.asarray(pcd.colors)
# First 2 * 101 * 101 points are blade pressure and suction surfaces.
nu, nf = 101, 101
sizes = nu * nf
blade = pts[:2*sizes]
bcols = cols[:2*sizes]
tris = []
for s in range(2):
    base = s * sizes
    for i in range(nu - 1):
        for j in range(nf - 1):
            a = base + i * nf + j
            b = base + (i + 1) * nf + j
            c = base + i * nf + (j + 1)
            d = base + (i + 1) * nf + (j + 1)
            tris.append((a, b, c))
            tris.append((b, d, c))
mesh = o3d.geometry.TriangleMesh()
mesh.vertices = o3d.utility.Vector3dVector(blade)
mesh.vertex_colors = o3d.utility.Vector3dVector(bcols)
mesh.triangles = o3d.utility.Vector3iVector(np.asarray(tris, dtype=np.int32))
mesh.compute_vertex_normals()

platform = o3d.geometry.TriangleMesh.create_box(10.66, 27.94, 13.97)
platform.translate([-10.16, -13.97, -6.985])
platform.paint_uniform_color([0.45, 0.45, 0.45])
platform.compute_vertex_normals()

renderer = o3d.visualization.rendering.OffscreenRenderer(1800, 1100)
renderer.scene.set_background([0.02, 0.03, 0.05, 1.0])
mat = o3d.visualization.rendering.MaterialRecord()
mat.shader = "defaultUnlit"
renderer.scene.add_geometry("blade", mesh, mat)
renderer.scene.add_geometry("platform", platform, mat)
allpts = np.vstack([blade, np.asarray(platform.vertices)])
center = (allpts.min(axis=0) + allpts.max(axis=0)) / 2.0
eye = [center[0] - 45.0, center[1] + 90.0, center[2] + 65.0]
up = [0.0, 0.0, 1.0]
renderer.setup_camera(40.0, center, eye, up)
img = renderer.render_to_image()
out = r"D:\桌面\MAKA\digital_twin\phase3\docs\open3d_part01_preview.png"
o3d.io.write_image(out, img)
print("saved", out)
