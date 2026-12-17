# Combine the T2 finishing normal load with one tangential component at point 8.
# The two tangential directions are local chordwise and spanwise.
import os
import pandas as pd

base = r"D:\桌面\MAKA\digital_twin\vmware_share\phase2_servo"
pts = pd.read_csv(os.path.join(base, "v4_inspection_points_nominal.csv"))
ids = [str(x) for x in pts["point_id"].tolist()]

Cnn = pd.read_csv(os.path.join(base, "v7_fea_compliance_30x30_normal.csv"),
                  dtype={"load_point_id": str}).set_index("load_point_id")
Cc = pd.read_csv(os.path.join(base, "v11_tangential_compliance_chord_normal.csv"),
                 dtype={"load_point_id": str}).set_index("load_point_id")
Cs = pd.read_csv(os.path.join(base, "v11_tangential_compliance_span_normal.csv"),
                 dtype={"load_point_id": str}).set_index("load_point_id")

Cnn = Cnn.loc[ids, ids].astype(float)
Cc = Cc.loc[ids, ids].astype(float)
Cs = Cs.loc[ids, ids].astype(float)
Fn, Ft = 2.602, 5.204

col = "8"
normal_only = Cnn[col].to_numpy() * Fn
chord_only = Cc[col].to_numpy() * Ft
span_only = Cs[col].to_numpy() * Ft

out = pd.DataFrame({
    "point_id": pts["point_id"].to_numpy(),
    "pair_id": pts["pair_id"].to_numpy(),
    "pair_key": pts["pair_key"].to_numpy(),
    "side": pts["side"].to_numpy(),
    "span_u": pts["span_u"].to_numpy(),
    "chord_fraction": pts["chord_fraction"].to_numpy(),
    "u_normal_normal_only_mm": normal_only,
    "u_normal_chord_tangent_only_mm": chord_only,
    "u_normal_span_tangent_only_mm": span_only,
    "u_normal_normal_plus_chord_mm": normal_only + chord_only,
    "u_normal_normal_plus_span_mm": normal_only + span_only,
})
path = os.path.join(base, "v12_fea_T2finish_midspan_normal_plus_tangent_30points.csv")
out.to_csv(path, index=False)
print(out[["point_id", "side", "span_u", "chord_fraction",
           "u_normal_normal_only_mm", "u_normal_chord_tangent_only_mm",
           "u_normal_normal_plus_chord_mm"]].to_string(index=False))
print("max normal-only:", abs(normal_only).max())
print("max chord combined:", abs(normal_only + chord_only).max())
print("max span combined:", abs(normal_only + span_only).max())
print("saved:", path)
