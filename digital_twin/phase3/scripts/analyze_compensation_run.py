"""Compare the compensated LinuxCNC run against the phase-2 v2 baseline."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(r"D:\桌面\MAKA\digital_twin\vmware_share\phase2_servo\servo_10op_v2_path.csv")
COMP = Path(r"D:\桌面\MAKA\digital_twin\vmware_share\phase4_compensation\servo_compensated_10op_path.csv")
MAPPING = Path(r"D:\文档\deepseek-harness\default-workspace\v15_pair_to_gcode_mapping.csv")
OUT_DIR = Path(r"D:\文档\deepseek-harness\default-workspace")

COLS = ["sample", "X_cmd", "Y_cmd", "Z_cmd", "A_cmd",
        "X_fb", "Y_fb", "Z_fb", "A_fb", "program_line"]
OFFSET = 4  # compensated file has four extra header comment lines


def load(path, skiprows=0):
    df = pd.read_csv(path, sep=r"\s+", header=None, names=COLS, skiprows=skiprows,
                     usecols=range(10), engine="python")
    return df


base = load(BASE)
comp = load(COMP, skiprows=1)  # first line is the halsampler 'overrun' warning

summary = {
    "baseline_rows": int(len(base)),
    "compensated_rows": int(len(comp)),
    "baseline_program_lines": [int(base.program_line.min()), int(base.program_line.max())],
    "compensated_program_lines": [int(comp.program_line.min()), int(comp.program_line.max())],
}

for name, df in (("baseline", base), ("compensated", comp)):
    d = {
        "X": float((df.X_cmd - df.X_fb).abs().max()),
        "Y": float((df.Y_cmd - df.Y_fb).abs().max()),
        "Z": float((df.Z_cmd - df.Z_fb).abs().max()),
        "A": float((df.A_cmd - df.A_fb).abs().max()),
    }
    summary[f"{name}_max_cmd_fb_abs_in_deg"] = d

# Last sample at each program line = command endpoint for that line.
b = base[base.program_line > 0].groupby("program_line").last()
c = comp[comp.program_line > 0].groupby("program_line").last()

# Shift compensated line number back by 4 to align to the original file.
c2 = c.copy()
c2.index = c2.index - OFFSET
common = b.index.intersection(c2.index)
common = common[common > 0]

d = c2.loc[common, ["X_cmd", "Y_cmd", "Z_cmd", "A_cmd"]] - b.loc[common, ["X_cmd", "Y_cmd", "Z_cmd", "A_cmd"]]
summary["aligned_program_lines"] = int(len(common))
summary["aligned_cmd_delta"] = {
    "X_maxabs": float(d["X_cmd"].abs().max()),
    "Y_maxabs": float(d["Y_cmd"].abs().max()),
    "Z_maxabs": float(d["Z_cmd"].abs().max()),
    "A_maxabs_deg": float(d["A_cmd"].abs().max()),
}
summary["op9_cmd_delta"] = {
    "Y_min_max": [float(d["Y_cmd"].min()), float(d["Y_cmd"].max())],
    "Z_min_max": [float(d["Z_cmd"].min()), float(d["Z_cmd"].max())],
}
summary["aligned_lines_with_Y_delta_gt_1e-6"] = int((d["Y_cmd"].abs() > 1e-6).sum())
summary["aligned_lines_with_Z_delta_gt_1e-6"] = int((d["Z_cmd"].abs() > 1e-6).sum())

# Inspect the mapped pair segments. The target x lies between two G1 points,
# so interpolate both command and feedback differences to the target x.
mapping = pd.read_csv(MAPPING)
seg = []
for _, row in mapping.iterrows():
    before = int(row["line_before"])
    after = int(row["line_after"])
    if before in b.index and after in b.index and (before + OFFSET) in c.index and (after + OFFSET) in c.index:
        t = float(row["interp_t"])
        def interp(col, source):
            before_delta = float(source.loc[before + OFFSET, col] - b.loc[before, col]) if source is c else float(source.loc[before, col])
            after_delta = float(source.loc[after + OFFSET, col] - b.loc[after, col]) if source is c else float(source.loc[after, col])
            return (1.0 - t) * before_delta + t * after_delta

        ym_before = float(c.loc[before + OFFSET, "Y_cmd"] - b.loc[before, "Y_cmd"])
        ym_after = float(c.loc[after + OFFSET, "Y_cmd"] - b.loc[after, "Y_cmd"])
        zm_before = float(c.loc[before + OFFSET, "Z_cmd"] - b.loc[before, "Z_cmd"])
        zm_after = float(c.loc[after + OFFSET, "Z_cmd"] - b.loc[after, "Z_cmd"])
        ym = (1.0 - t) * ym_before + t * ym_after
        zm = (1.0 - t) * zm_before + t * zm_after

        yfb_before = float(c.loc[before + OFFSET, "Y_fb"] - b.loc[before, "Y_fb"])
        yfb_after = float(c.loc[after + OFFSET, "Y_fb"] - b.loc[after, "Y_fb"])
        zfb_before = float(c.loc[before + OFFSET, "Z_fb"] - b.loc[before, "Z_fb"])
        zfb_after = float(c.loc[after + OFFSET, "Z_fb"] - b.loc[after, "Z_fb"])
        yfb = (1.0 - t) * yfb_before + t * yfb_after
        zfb = (1.0 - t) * zfb_before + t * zfb_after

        # Feedback-vs-command error at the existing baseline/compensated G-code points.
        be_y = float(b.loc[before, "Y_fb"] - b.loc[before, "Y_cmd"])
        be_ya = float(b.loc[after, "Y_fb"] - b.loc[after, "Y_cmd"])
        ce_y = float(c.loc[before + OFFSET, "Y_fb"] - c.loc[before + OFFSET, "Y_cmd"])
        ce_ya = float(c.loc[after + OFFSET, "Y_fb"] - c.loc[after + OFFSET, "Y_cmd"])
        base_err_y = (1.0 - t) * be_y + t * be_ya
        comp_err_y = (1.0 - t) * ce_y + t * ce_ya

        be_z = float(b.loc[before, "Z_fb"] - b.loc[before, "Z_cmd"])
        be_za = float(b.loc[after, "Z_fb"] - b.loc[after, "Z_cmd"])
        ce_z = float(c.loc[before + OFFSET, "Z_fb"] - c.loc[before + OFFSET, "Z_cmd"])
        ce_za = float(c.loc[after + OFFSET, "Z_fb"] - c.loc[after + OFFSET, "Z_cmd"])
        base_err_z = (1.0 - t) * be_z + t * be_za
        comp_err_z = (1.0 - t) * ce_z + t * ce_za

        seg.append({
            "pair_key": row["pair_key"],
            "side": row["side"],
            "line": before,
            "expected_t_radial": float(row["t_radial_in"]),
            "expected_t_axial": float(row["t_axial_in"]),
            "target_x_in": float(row["target_x_in"]),
            "measured_Y_cmd_delta_at_target": ym,
            "measured_Z_cmd_delta_at_target": zm,
            "measured_Y_fb_delta_at_target": yfb,
            "measured_Z_fb_delta_at_target": zfb,
            "baseline_Y_tracking_error_at_target": base_err_y,
            "compensated_Y_tracking_error_at_target": comp_err_y,
            "baseline_Z_tracking_error_at_target": base_err_z,
            "compensated_Z_tracking_error_at_target": comp_err_z,
        })
seg_df = pd.DataFrame(seg)
summary["mapping_segments_checked"] = int(len(seg_df))
summary["mapping_segment_max_abs_measured_Y_cmd"] = float(seg_df["measured_Y_cmd_delta_at_target"].abs().max()) if len(seg_df) else None
summary["mapping_segment_max_abs_measured_Z_cmd"] = float(seg_df["measured_Z_cmd_delta_at_target"].abs().max()) if len(seg_df) else None
summary["mapping_segment_max_abs_measured_Y_fb"] = float(seg_df["measured_Y_fb_delta_at_target"].abs().max()) if len(seg_df) else None
summary["mapping_segment_max_abs_measured_Z_fb"] = float(seg_df["measured_Z_fb_delta_at_target"].abs().max()) if len(seg_df) else None
summary["mapping_segment_mean_abs_Y_cmd_error_vs_expected"] = float((seg_df["measured_Y_cmd_delta_at_target"] - seg_df["expected_t_radial"]).abs().mean()) if len(seg_df) else None
summary["mapping_segment_mean_abs_Z_cmd_error_vs_expected"] = float((seg_df["measured_Z_cmd_delta_at_target"] - seg_df["expected_t_axial"]).abs().mean()) if len(seg_df) else None
summary["mapping_segment_mean_abs_Y_tracking_error_change"] = float((seg_df["compensated_Y_tracking_error_at_target"] - seg_df["baseline_Y_tracking_error_at_target"]).abs().mean()) if len(seg_df) else None
summary["mapping_segment_mean_abs_Z_tracking_error_change"] = float((seg_df["compensated_Z_tracking_error_at_target"] - seg_df["baseline_Z_tracking_error_at_target"]).abs().mean()) if len(seg_df) else None

(OUT_DIR / "phase4_compensation_analysis.json").write_text(
    json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
)
seg_df.to_csv(OUT_DIR / "phase4_compensation_mapping_check.csv", index=False)

print(json.dumps(summary, ensure_ascii=False, indent=2))
print("\nMapped segment check (first rows):")
print(seg_df.head(12).to_string(index=False))
