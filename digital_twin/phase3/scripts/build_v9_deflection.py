# Use the 30x30 CalculiX compliance matrix and the 2.602 N T2 finishing
# normal force to produce a full 30-point deflection field.
import os
import pandas as pd

base = r"D:\桌面\MAKA\digital_twin\vmware_share\phase2_servo"
C = pd.read_csv(os.path.join(base, "v7_fea_compliance_30x30_normal.csv"))
C["load_point_id"] = C["load_point_id"].astype(str)
C = C.set_index("load_point_id")
pts = pd.read_csv(os.path.join(base, "v4_inspection_points_nominal.csv"))
points = list(pts.itertuples(index=False))
ids = [str(p.point_id) for p in points]
C = C.loc[ids, ids]
Cn = C.astype(float)
Fn = 2.602

passes = {}
for side in ("pressure", "suction"):
    for f in (0.2, 0.5, 0.8):
        sel = [str(p.point_id) for p in points
               if p.side == side and abs(float(p.chord_fraction) - f) < 1e-9]
        passes[f"{side}_f{f:.1f}"] = sel

rows = []
for p in points:
    jj = str(p.point_id)
    col = Cn[jj]
    full_abs = col.abs()
    full_load = full_abs.idxmax()
    row = {
        "point_id": p.point_id,
        "pair_id": p.pair_id,
        "pair_key": p.pair_key,
        "side": p.side,
        "span_u": p.span_u,
        "chord_fraction": p.chord_fraction,
        "u_normal_local_mm": float(Cn.loc[jj, jj] * Fn),
        "u_normal_midspan_P50_mm": float(col["8"] * Fn),
        "u_normal_full_envelope_mm": float(col[full_load] * Fn),
        "full_envelope_load_point": full_load,
    }
    for name, sel in passes.items():
        sub = col[sel]
        k = sub.abs().idxmax()
        row[f"u_normal_{name}_mm"] = float(sub.loc[k] * Fn)
        row[f"{name}_governing_load_point"] = k
    rows.append(row)

out = pd.DataFrame(rows)
out.to_csv(os.path.join(base, "v9_fea_T2finish_deflection_30points.csv"), index=False)
print(out[["point_id", "side", "span_u", "chord_fraction",
           "u_normal_local_mm", "u_normal_midspan_P50_mm",
           "u_normal_full_envelope_mm", "full_envelope_load_point"]].to_string(index=False))
print("max full envelope:", out.u_normal_full_envelope_mm.abs().max())
print("max local:", out.u_normal_local_mm.abs().max())
print("max midspan:", out.u_normal_midspan_P50_mm.abs().max())
