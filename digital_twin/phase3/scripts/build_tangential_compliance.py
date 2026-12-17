# Build 30x30 tangential-load compliance matrices:
#   - local chordwise tangent t = normalize(n x X)
#   - spanwise tangent t = X
# Response is the surface-normal displacement at all 30 inspection points.
# One 1 N tangential load is applied at each inspection point.

import csv
import glob
import math
import os
import subprocess
import tempfile

WORK = r"D:\文档\deepseek-harness\default-workspace"
OUT = os.path.join(WORK, "tangent_compliance30")
os.makedirs(OUT, exist_ok=True)
shared = r"D:\桌面\MAKA\digital_twin\vmware_share\phase2_servo"
v4 = os.path.join(shared, "v4_inspection_points_nominal.csv")
ccx = r"D:\digital_twin\bin\ccx.exe"

cands = []
for pat in ("fcfem_*", "fem_*"):
    cands.extend(glob.glob(os.path.join(tempfile.gettempdir(), pat, "*.inp")))
cands.sort(key=os.path.getmtime, reverse=True)
if not cands:
    raise RuntimeError("No CalculiX .inp found in temp")
base = open(cands[0], encoding="ascii", errors="replace").readlines()
print("base input:", cands[0])

# Nodes.
nodes = {}
inside = False
for line in base:
    s = line.strip()
    if s.upper().startswith("*NODE"):
        inside = True
        continue
    if inside:
        if s.startswith("*"):
            break
        if s:
            p = [v.strip() for v in s.split(",")]
            if len(p) >= 4:
                nodes[int(p[0])] = (float(p[1]), float(p[2]), float(p[3]))

# Points.
pts = list(csv.DictReader(open(v4, encoding="utf-8", newline="")))
def nn(xyz):
    nid, nxyz = min(
        nodes.items(),
        key=lambda it: sum((it[1][k] - xyz[k]) ** 2 for k in range(3)),
    )
    return nid, nxyz

info = []
for p in pts:
    xyz = tuple(float(p[k]) * 25.4 for k in ("x_nominal_in", "y_nominal_in", "z_nominal_in"))
    nid, nxyz = nn(xyz)
    n = (0.0, float(p["normal_y"]), float(p["normal_z"]))
    # chordwise tangent: n cross X = (0, nz, -ny)
    t_chord = (0.0, n[2], -n[1])
    t_span = (1.0, 0.0, 0.0)
    info.append({
        "p": p, "node": nid, "n": n,
        "t_chord": t_chord, "t_span": t_span,
    })

# CLOAD range.
cs = next(i for i, l in enumerate(base) if l.strip().upper().startswith("*CLOAD"))
ce = next(i for i in range(cs + 1, len(base))
          if base[i].strip().upper().startswith("*NODE FILE"))


def parse_disp(path):
    out = {}
    lines = open(path, encoding="ascii", errors="replace").readlines()
    i = 0
    while i < len(lines):
        if "-4  DISP" in lines[i]:
            i += 1
            while i < len(lines):
                line = lines[i]
                s = line.lstrip()
                if s.startswith("-3") or s.startswith("-4"):
                    break
                if s.startswith("-1"):
                    try:
                        nid = int(line[3:13])
                        out[nid] = (float(line[13:25]), float(line[25:37]), float(line[37:49]))
                    except ValueError:
                        pass
                i += 1
            break
        i += 1
    return out

rows = []
for direction_type in ("chord", "span"):
    for li, ld in enumerate(info, 1):
        direction = ld["t_" + direction_type]
        new = ["*CLOAD\n"]
        for comp, value in ((1, direction[0]), (2, direction[1]), (3, direction[2])):
            if abs(value) > 1e-12:
                new.append(f"{ld['node']},{comp},{value:.12G}\n")
        new.append("\n")
        case_lines = base[:cs] + new + base[ce:]
        case_name = f"{direction_type}_{ld['p']['point_id'].zfill(2)}"
        with open(os.path.join(OUT, case_name + ".inp"), "w", encoding="ascii", newline="\n") as f:
            f.writelines(case_lines)
        proc = subprocess.run(
            [ccx, "-i", case_name],
            cwd=OUT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        if proc.returncode != 0:
            print("FAILED", case_name, proc.returncode)
            print(proc.stdout[-1000:])
            print(proc.stderr[-1000:])
            raise SystemExit(proc.returncode)
        disp = parse_disp(os.path.join(OUT, case_name + ".frd"))
        for rd in info:
            ux, uy, uz = disp.get(rd["node"], (0.0, 0.0, 0.0))
            ny, nz = rd["n"][1], rd["n"][2]
            rows.append({
                "direction": direction_type,
                "load_point_id": ld["p"]["point_id"],
                "load_side": ld["p"]["side"],
                "load_span_u": ld["p"]["span_u"],
                "load_chord_fraction": ld["p"]["chord_fraction"],
                "response_point_id": rd["p"]["point_id"],
                "response_side": rd["p"]["side"],
                "response_span_u": rd["p"]["span_u"],
                "response_chord_fraction": rd["p"]["chord_fraction"],
                "ux_mm_per_N": ux,
                "uy_mm_per_N": uy,
                "uz_mm_per_N": uz,
                "u_normal_mm_per_N": uy * ny + uz * nz,
            })
        print("done", case_name)

long = os.path.join(shared, "v11_tangential_compliance_30x30_long.csv")
with open(long, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

# Wide normal-response matrices per direction.
ids = [ld["p"]["point_id"] for ld in info]
for direction_type in ("chord", "span"):
    mat = {}
    for r in rows:
        if r["direction"] == direction_type:
            mat.setdefault(r["load_point_id"], {})[r["response_point_id"]] = r["u_normal_mm_per_N"]
    path = os.path.join(shared, f"v11_tangential_compliance_{direction_type}_normal.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["load_point_id"] + ids)
        for lid in ids:
            w.writerow([lid] + [mat[lid][rid] for rid in ids])
    print("saved:", path)

print("saved:", long)
print("max abs chord normal:", max(abs(r["u_normal_mm_per_N"]) for r in rows if r["direction"] == "chord"))
print("max abs span normal:", max(abs(r["u_normal_mm_per_N"]) for r in rows if r["direction"] == "span"))
