"""Map MAKA inspection pairs to T2 Operation 9 G-code positions and build compensated G-code.

Pair geometry is read from v14c (renamed from v4c). Compensation values are read from
v14_maka_compensation_15pairs.csv. Only Operation 9 (Blade Finish, T2) is modified.
The mapping convention is a simplified machine-coordinate mapping:
    Y += t_radial_in
    Z += t_axial_in
This is a kinematic demonstration, not a full 25-degree tool-frame transform.
"""
from __future__ import annotations

import csv
import math
import os
import re
from pathlib import Path

import pandas as pd

GCODE = Path(r"D:\桌面\MAKA\digital_twin\vmware_share\rotor37_paper10ops_reconstruction.ngc")
V14C = Path(r"D:\桌面\MAKA\digital_twin\phase3\data\v14c_fea_normal_span_tangent_16parts_30points.csv")
COMP = Path(os.environ.get(
    "COMP_PATH",
    r"D:\桌面\MAKA\digital_twin\phase3\data\v14_maka_compensation_15pairs.csv",
))
OUT_DIR = Path(r"D:\文档\deepseek-harness\default-workspace")
MAPPING_OUT = Path(os.environ.get(
    "MAPPING_OUT",
    str(OUT_DIR / "v15_pair_to_gcode_mapping.csv"),
))
GCODE_OUT = Path(os.environ.get(
    "GCODE_OUT",
    str(OUT_DIR / "rotor37_paper10ops_compensated.ngc"),
))
SOURCE_LABEL = os.environ.get("SOURCE_LABEL", "drift")

SPAN_IN = 3.0
PASS_ORDER = [
    ("pressure", 0.20),
    ("pressure", 0.50),
    ("pressure", 0.80),
    ("suction", 0.20),
    ("suction", 0.50),
    ("suction", 0.80),
]


def parse_gcode():
    lines = GCODE.read_text(encoding="ascii").splitlines(keepends=True)
    op9 = next(i for i, line in enumerate(lines) if "(Operation 9" in line)
    op10 = next(i for i, line in enumerate(lines) if "(Operation 10" in line)
    starts = [
        i for i in range(op9, op10)
        if lines[i].startswith("G0 X") and " A" in lines[i]
    ]
    if len(starts) != 6:
        raise RuntimeError(f"Expected 6 Operation-9 passes, found {len(starts)}: {starts}")
    passes = []
    for start in starts:
        m = re.match(r"G0 X([-\d.]+) Y([-\d.]+) A([-\d.]+)", lines[start].strip())
        if not m:
            raise RuntimeError(lines[start])
        x0, y0, a0 = map(float, m.groups())
        j = start + 1
        mz = re.match(r"G1 Z([-\d.]+)", lines[j].strip())
        if not mz:
            raise RuntimeError(lines[j])
        z0 = float(mz.group(1))
        points = [{
            "line_index": start + 1,  # 1-based line number of G0 X line
            "line_kind": "G0",
            "x": x0, "y": y0, "z": z0, "a": a0,
        }]
        j += 1
        while j < op10 and lines[j].startswith("G1 X"):
            m = re.match(
                r"G1 X([-\d.]+) Y([-\d.]+) Z([-\d.]+) A([-\d.]+) F([-\d.]+)",
                lines[j].strip(),
            )
            if not m:
                raise RuntimeError(lines[j])
            x, y, z, a, f = map(float, m.groups())
            points.append({
                "line_index": j + 1,  # 1-based line number of G1 X line
                "line_kind": "G1",
                "x": x, "y": y, "z": z, "a": a, "f": f,
            })
            j += 1
        if len(points) != 49:
            raise RuntimeError(f"Pass at line {start+1} has {len(points)} points, expected 49")
        passes.append(points)
    return lines, op9, op10, passes


def pair_geometry():
    d = pd.read_csv(V14C)
    pairs = (
        d[["pair_id", "pair_key", "span_u", "chord_fraction"]]
        .drop_duplicates()
        .sort_values("pair_id")
        .reset_index(drop=True)
    )
    # Dify/MAKA pair i+(i+15) with i=2..16 maps to v14c pair_id 1..15.
    pairs["dify_pair_key"] = [f"{i}+{i+15}" for i in range(2, 17)]
    return pairs


def load_comp():
    c = pd.read_csv(COMP)
    return c.set_index("pair_key")[["t_radial_in", "t_axial_in", "Delta_in", "Trc_in", "Tlc_in"]]


def linear_comp(x, xs, vals, x_min=0.1, x_max=2.95):
    """Piecewise linear from zero at x_min, through pair positions, to zero at x_max."""
    x = float(x)
    if x <= x_min or x >= x_max:
        return 0.0
    # pair positions and values; zero anchors at ends
    px = [x_min] + list(xs) + [x_max]
    pv = [0.0] + list(vals) + [0.0]
    for s in range(len(px) - 1):
        if px[s] <= x <= px[s + 1]:
            t = (x - px[s]) / (px[s + 1] - px[s])
            return pv[s] + t * (pv[s + 1] - pv[s])
    return 0.0


def main():
    lines, op9, op10, passes = parse_gcode()
    pairs = pair_geometry()
    comp = load_comp()

    # Validate every pair has a compensation row.
    missing = [k for k in pairs["dify_pair_key"] if k not in comp.index]
    if missing:
        raise RuntimeError(f"Missing compensation rows: {missing}")

    mapping_rows = []
    # Build pass lookup and pair compensation arrays.
    pass_info = []
    for pass_index, (points, (side, fraction)) in enumerate(zip(passes, PASS_ORDER)):
        # pair geometry for this chord fraction sorted by span
        pp = pairs[(pairs["chord_fraction"] - fraction).abs() < 1e-9].sort_values("span_u")
        xs = [float(v) * SPAN_IN for v in pp["span_u"]]
        dy = [float(comp.loc[k, "t_radial_in"]) for k in pp["dify_pair_key"]]
        dz = [float(comp.loc[k, "t_axial_in"]) for k in pp["dify_pair_key"]]
        for pair_index, row in pp.iterrows():
            target_x = float(row["span_u"]) * SPAN_IN
            # nearest bracketing G1 segment on this pass
            pts = [p for p in points if p["line_kind"] == "G1"]
            # choose nearest two points around target_x
            before = max((p for p in pts if p["x"] <= target_x), key=lambda p: p["x"])
            after = min((p for p in pts if p["x"] >= target_x), key=lambda p: p["x"])
            if before["x"] == after["x"]:
                t = 0.0
            else:
                t = (target_x - before["x"]) / (after["x"] - before["x"])
            key = row["dify_pair_key"]
            mapping_rows.append({
                "pair_key": key,
                "v14c_pair_key": row["pair_key"],
                "side": side,
                "span_u": float(row["span_u"]),
                "chord_fraction": float(row["chord_fraction"]),
                "target_x_in": target_x,
                "operation": 9,
                "pass_index": pass_index,
                "line_before": before["line_index"],
                "line_after": after["line_index"],
                "x_before": before["x"],
                "x_after": after["x"],
                "interp_t": t,
                "t_radial_in": float(comp.loc[key, "t_radial_in"]),
                "t_axial_in": float(comp.loc[key, "t_axial_in"]),
            })
        pass_info.append({
            "side": side,
            "fraction": fraction,
            "xs": xs,
            "dy": dy,
            "dz": dz,
            "points": points,
        })

    mapping = pd.DataFrame(mapping_rows)
    mapping.to_csv(MAPPING_OUT, index=False)

    # Modify every G1 X point in Operation 9 by interpolated compensation.
    changed = 0
    max_abs_dy = 0.0
    max_abs_dz = 0.0
    for info in pass_info:
        for p in info["points"]:
            if p["line_kind"] != "G1":
                continue
            dy_val = linear_comp(p["x"], info["xs"], info["dy"])
            dz_val = linear_comp(p["x"], info["xs"], info["dz"])
            if abs(dy_val) < 1e-15 and abs(dz_val) < 1e-15:
                continue
            new_y = p["y"] + dy_val
            new_z = p["z"] + dz_val
            max_abs_dy = max(max_abs_dy, abs(dy_val))
            max_abs_dz = max(max_abs_dz, abs(dz_val))
            lines[p["line_index"] - 1] = (
                f"G1 X{p['x']:.4f} Y{new_y:.6f} Z{new_z:.6f} "
                f"A{p['a']:.4f} F{p['f']:.3f}\n"
            )
            changed += 1

    header_comments = [
        "(COMPENSATED VERSION: Operation 9 T2 blade-finish passes only)\n",
        f"(Compensation: MAKA backend, source={SOURCE_LABEL}, target_part=16, tilt=25 deg)\n",
        "(Simplified machine-coordinate mapping: Y += t_radial, Z += t_axial)\n",
        f"(Mapping: pair -> Operation 9 G1 segment, see {MAPPING_OUT.name})\n",
    ]
    # Insert the compensated banner after the original '%' so the file stays a valid
    # single LinuxCNC program (the '%' must not be duplicated).
    if lines[0].strip() != "%":
        raise RuntimeError("G-code must start with %")
    new_lines = [lines[0]] + header_comments + lines[1:]
    GCODE_OUT.write_text("".join(new_lines), encoding="ascii")

    print("mapping rows:", len(mapping))
    print("G1 lines changed:", changed)
    print("max |dY| in:", max_abs_dy)
    print("max |dZ| in:", max_abs_dz)
    print("wrote", MAPPING_OUT)
    print("wrote", GCODE_OUT)
    print(mapping.head(8).to_string(index=False))


if __name__ == "__main__":
    main()
