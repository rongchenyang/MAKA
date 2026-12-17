# Generate 16 synthetic blade scans with Open3D.
#
# Input:
#   - nominal single-section Rotor37 blade (same section used by v4/v4c)
#   - v4c 16-part x 30-point path/deflection/wear/process dataset
#
# Output:
#   - open3d_scans/part_01.ply ... part_16.ply
#   - v13_open3d_synthetic_inspection_30points.csv
#   - v13_open3d_scan_summary.csv
#
# This is virtual digital-twin inspection data, NOT GOM/ATOS measurement data.

import csv
import os
from pathlib import Path

import numpy as np
import open3d as o3d
from scipy.interpolate import RegularGridInterpolator

SHARED = Path(r"D:\桌面\MAKA\digital_twin\vmware_share\phase2_servo")
PROFILE = SHARED.parent / "paper_blade_midspan_section.csv"
V4C = SHARED / "v4c_fea_normal_span_tangent_16parts_30points.csv"
V13_CSV = SHARED / "v13_open3d_synthetic_inspection_30points.csv"
SUMMARY_CSV = SHARED / "v13_open3d_scan_summary.csv"
SCAN_DIR = SHARED / "open3d_scans"
SCAN_DIR.mkdir(parents=True, exist_ok=True)

SPAN_IN = 3.0
ROOT_CHORD_IN = 1.0
TIP_CHORD_IN = 0.6
ROOT_TWIST_DEG = 15.0
TIP_TWIST_DEG = 5.0
MID_TWIST_DEG = 10.0
SPAN_STATIONS = [0.10, 0.30, 0.50, 0.70, 0.90]
CHORD_FRACTIONS = [0.20, 0.50, 0.80]

# Platform box dimensions (mm), from the reconstructed part.
PLATFORM_XMIN, PLATFORM_XMAX = -10.16, 0.50
PLATFORM_YMIN, PLATFORM_YMAX = -13.97, 13.97
PLATFORM_ZMIN, PLATFORM_ZMAX = -6.985, 6.985

NU = 101
NF = 101


def load_profile_branches():
    raw = []
    with PROFILE.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            raw.append((float(row["y_mm"]) / 25.4, float(row["z_mm"]) / 25.4))
    n = len(raw)
    best = -1.0
    pair = (0, 0)
    for i in range(n):
        y1, z1 = raw[i]
        for j in range(i + 1, n):
            y2, z2 = raw[j]
            d2 = (y2 - y1) ** 2 + (z2 - z1) ** 2
            if d2 > best:
                best = d2
                pair = (i, j)
    i, j = pair
    chord = (best) ** 0.5
    a = np.radians(-MID_TWIST_DEG)
    ca, sa = np.cos(a), np.sin(a)
    base = [(y * ca - z * sa, y * sa + z * ca) for y, z in raw]

    def ring(start, end):
        out = []
        k = start
        for _ in range(n):
            out.append(k)
            if k == end:
                break
            k = (k + 1) % n
        return out

    branches = []
    for chain in (ring(i, j), ring(j, i)):
        pts = sorted(((base[k][0], base[k][1]) for k in chain), key=lambda p: p[0])
        mean_z = sum(p[1] for p in pts) / len(pts)
        branches.append((mean_z, pts))
    branches.sort(key=lambda item: item[0])
    return branches[0][1], branches[1][1], chord


def interp(points, y):
    if y <= points[0][0]:
        return points[0][1]
    if y >= points[-1][0]:
        return points[-1][1]
    for k in range(len(points) - 1):
        y0, z0 = points[k]
        y1, z1 = points[k + 1]
        if y0 <= y <= y1:
            t = 0.0 if y1 == y0 else (y - y0) / (y1 - y0)
            return z0 + t * (z1 - z0)
    return points[-1][1]


def nominal_point(u, f, side, lower, upper, chord):
    chord_in = ROOT_CHORD_IN + (TIP_CHORD_IN - ROOT_CHORD_IN) * u
    twist = np.radians(ROOT_TWIST_DEG + (TIP_TWIST_DEG - ROOT_TWIST_DEG) * u)
    scale = chord_in / chord
    y0 = (f - 0.5) * chord_in
    z0 = interp(upper if side == "pressure" else lower, (f - 0.5) * chord) * scale
    ca, sa = np.cos(twist), np.sin(twist)
    y = y0 * ca - z0 * sa
    z = y0 * sa + z0 * ca
    if side == "pressure":
        normal = (0.0, -sa, ca)
    else:
        normal = (0.0, sa, -ca)
    return u * SPAN_IN, y, z, normal


def platform_points():
    # A modest dense scan of the plate; platform has zero deviation.
    n = 21
    xs = np.linspace(PLATFORM_XMIN, PLATFORM_XMAX, n)
    ys = np.linspace(PLATFORM_YMIN, PLATFORM_YMAX, n)
    zs = np.linspace(PLATFORM_ZMIN, PLATFORM_ZMAX, n)
    pts = []
    for y in ys:
        for z in zs:
            pts.append((PLATFORM_XMIN, y, z))
            pts.append((PLATFORM_XMAX, y, z))
    for x in xs:
        for z in zs:
            pts.append((x, PLATFORM_YMIN, z))
            pts.append((x, PLATFORM_YMAX, z))
    for x in xs:
        for y in ys:
            pts.append((x, y, PLATFORM_ZMIN))
            pts.append((x, y, PLATFORM_ZMAX))
    return np.asarray(pts, dtype=float)


def deviation_colors(values, max_abs):
    # Blue (negative) -> white (zero) -> red (positive).
    v = np.clip(np.asarray(values) / max_abs, -1.0, 1.0)
    colors = np.zeros((len(v), 3))
    neg = v < 0
    pos = v >= 0
    colors[neg, 0] = 1.0 + v[neg]
    colors[neg, 1] = 1.0 + v[neg]
    colors[neg, 2] = 1.0
    colors[pos, 0] = 1.0
    colors[pos, 1] = 1.0 - v[pos]
    colors[pos, 2] = 1.0 - v[pos]
    return colors


lower, upper, chord = load_profile_branches()

with V4C.open(encoding="utf-8", newline="") as f:
    v4c_rows = list(csv.DictReader(f))

# Build per part/side 5x3 interpolation arrays for total deviation.
by_part = {}
for r in v4c_rows:
    part = int(r["part_id"])
    side = r["side"]
    u = float(r["span_u"])
    f = float(r["chord_fraction"])
    total_in = float(r["total_deviation_in"])
    by_part.setdefault(part, {}).setdefault(side, {})[(u, f)] = total_in

u_dense = np.linspace(0.0, 1.0, NU)
f_dense = np.linspace(0.0, 1.0, NF)
U, F = np.meshgrid(u_dense, f_dense, indexing="ij")

# Nominal dense blade points and normals, computed once.
nominal = {}
for side in ("pressure", "suction"):
    xyz = []
    normals = []
    for u in u_dense:
        for f in f_dense:
            x, y, z, n = nominal_point(float(u), float(f), side, lower, upper, chord)
            xyz.append((x * 25.4, y * 25.4, z * 25.4))
            normals.append(n)
    nominal[side] = (np.asarray(xyz, dtype=float), np.asarray(normals, dtype=float))

platform = platform_points()

max_abs_total = max(abs(float(r["total_deviation_in"])) for r in v4c_rows)
print("max abs total deviation (in):", max_abs_total)
print("Open3D version:", o3d.__version__)

summary_rows = []
v13_rows = []
point_meta = {}
for r in v4c_rows:
    part = int(r["part_id"])
    point_id = int(r["point_id"])
    point_meta[(part, point_id)] = r

for part in range(1, 17):
    all_points = []
    all_colors = []

    for side in ("pressure", "suction"):
        # 5 x 3 grid at the inspection stations.
        grid_u = SPAN_STATIONS
        grid_f = CHORD_FRACTIONS
        values = np.zeros((len(grid_u), len(grid_f)), dtype=float)
        for iu, u in enumerate(grid_u):
            for jf, f in enumerate(grid_f):
                values[iu, jf] = by_part[part][side][(u, f)]

        interp_obj = RegularGridInterpolator(
            (grid_u, grid_f),
            values,
            method="linear",
            bounds_error=False,
            fill_value=None,
        )
        total_dense = interp_obj((U, F)).reshape(NU, NF)

        xyz_nom, normals = nominal[side]
        dense_xyz = xyz_nom + normals * (total_dense.reshape(-1)[:, None] * 25.4)
        dense_colors = deviation_colors(total_dense.reshape(-1), max_abs_total)
        all_points.append(dense_xyz)
        all_colors.append(dense_colors)

        # Save a small interpolation lookup for the 30-point export.
        by_part[part].setdefault("dense", {})[side] = total_dense

    # Platform points, zero deviation.
    all_points.append(np.asarray(platform, dtype=float))
    all_colors.append(np.ones((len(platform), 3)))

    points = np.vstack(all_points)
    colors = np.vstack(all_colors)
    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(points)
    pcd.colors = o3d.utility.Vector3dVector(colors)
    ply = SCAN_DIR / f"part_{part:02d}.ply"
    o3d.io.write_point_cloud(str(ply), pcd, write_ascii=False)

    blade_total = np.concatenate([
        by_part[part]["dense"]["pressure"].reshape(-1),
        by_part[part]["dense"]["suction"].reshape(-1),
    ])
    summary_rows.append({
        "part_id": part,
        "scan_file": str(ply),
        "n_points": int(len(points)),
        "total_rms_in": float(np.sqrt(np.mean(blade_total ** 2))),
        "total_max_abs_in": float(np.max(np.abs(blade_total))),
        "total_mean_in": float(np.mean(blade_total)),
    })
    print("wrote", ply, "points", len(points))

# 30-point sample from the dense grids (at the known u/f stations).
for part in range(1, 17):
    for side in ("pressure", "suction"):
        dense = by_part[part]["dense"][side]
        for iu, u in enumerate(SPAN_STATIONS):
            for jf, f in enumerate(CHORD_FRACTIONS):
                # Find nearest dense-grid index.
                ni = int(np.argmin(np.abs(u_dense - u)))
                nj = int(np.argmin(np.abs(f_dense - f)))
                scan_total = float(dense[ni, nj])
                point_id = None
                for pid in range(1, 31):
                    r = point_meta[(part, pid)]
                    if r["side"] == side and abs(float(r["span_u"]) - u) < 1e-9 and abs(float(r["chord_fraction"]) - f) < 1e-9:
                        point_id = pid
                        break
                if point_id is None:
                    continue
                r = point_meta[(part, point_id)]
                v13_rows.append({
                    "part_id": part,
                    "point_id": point_id,
                    "pair_id": r["pair_id"],
                    "pair_key": r["pair_key"],
                    "side": side,
                    "span_u": u,
                    "chord_fraction": f,
                    "v4c_total_in": r["total_deviation_in"],
                    "scan_total_in": scan_total,
                    "difference_in": scan_total - float(r["total_deviation_in"]),
                    "scan_file": str(SCAN_DIR / f"part_{part:02d}.ply"),
                })

with V13_CSV.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(v13_rows[0].keys()))
    writer.writeheader()
    writer.writerows(v13_rows)

with SUMMARY_CSV.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
    writer.writeheader()
    writer.writerows(summary_rows)

print("saved", V13_CSV)
print("saved", SUMMARY_CSV)
print("scan directory", SCAN_DIR)
