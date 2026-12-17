#!/usr/bin/env python3
"""Create a synthetic 16-part / 30-inspection-point dataset.

It combines:
  * v3 path-tracking error at the nearest blade-finish pass sample;
  * a synthetic compliance/deflection field;
  * a synthetic tool-wear drift across 16 parts;
  * process/measurement variability.

This is the point-cloud/scan inspection surrogate for the GOM ATOS stage.
Open3D dense scans can be generated from the same fields in the next step.
"""

from __future__ import annotations

import csv
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROFILE = HERE.parent / "paper_blade_midspan_section.csv"
V3 = HERE / "v3_actual_path.csv"

SPAN_IN = 3.0
ROOT_CHORD_IN = 1.0
TIP_CHORD_IN = 0.6
ROOT_TWIST_DEG = 15.0
TIP_TWIST_DEG = 5.0
MID_TWIST_DEG = 10.0

# 5 span stations x 3 chord fractions = 15 pairs = 30 points.
SPAN_STATIONS = [0.10, 0.30, 0.50, 0.70, 0.90]
CHORD_FRACTIONS = [0.20, 0.50, 0.80]

# Operation 9 blade-finish pass line ranges in the 10-operation G-code.
PASS_RANGES = {
    ("pressure", 0.20): (498, 549),
    ("pressure", 0.50): (550, 601),
    ("pressure", 0.80): (602, 653),
    ("suction", 0.20): (654, 705),
    ("suction", 0.50): (706, 757),
    ("suction", 0.80): (758, 809),
}

# Synthetic (uncalibrated) field amplitudes.
DEFLECTION_MAX_IN = 0.0025
WEAR_MAX_IN = 0.0015
PROCESS_SIGMA_IN = 0.00018
RANDOM_SEED = 20261216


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
    chord = math.sqrt(best)
    a = math.radians(-MID_TWIST_DEG)
    ca, sa = math.cos(a), math.sin(a)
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


def load_v3():
    rows = []
    with V3.open(encoding="ascii", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            line = int(row["program_line"])
            if 498 <= line <= 809:
                rows.append((
                    line,
                    float(row["X_cmd"]),
                    float(row["Y_cmd"]),
                    float(row["Z_cmd"]),
                    float(row["A_cmd"]),
                    float(row["X_err"]),
                    float(row["Y_err"]),
                    float(row["Z_err"]),
                ))
    return rows


def nominal_point(u, f, side, lower, upper, chord):
    chord_in = ROOT_CHORD_IN + (TIP_CHORD_IN - ROOT_CHORD_IN) * u
    twist = math.radians(ROOT_TWIST_DEG + (TIP_TWIST_DEG - ROOT_TWIST_DEG) * u)
    scale = chord_in / chord
    y0 = (f - 0.5) * chord_in
    z0 = interp(upper if side == "pressure" else lower, (f - 0.5) * chord) * scale
    ca, sa = math.cos(twist), math.sin(twist)
    y = y0 * ca - z0 * sa
    z = y0 * sa + z0 * ca
    if side == "pressure":
        normal = (0.0, -sa, ca)
    else:
        normal = (0.0, sa, -ca)
    return u * SPAN_IN, y, z, normal, twist


def nearest_path_error(v3_rows, start, end, x_target):
    best = None
    best_dx = float("inf")
    for line, x, y, z, a, ex, ey, ez in v3_rows:
        if not (start <= line <= end):
            continue
        dx = abs(x - x_target)
        if dx < best_dx:
            best_dx = dx
            best = (ex, ey, ez, line, x)
    if best is None:
        return 0.0, 0.0, 0.0, 0
    ex, ey, ez, line, x = best
    return ex, ey, ez, line


def main():
    lower, upper, chord = load_profile_branches()
    v3_rows = load_v3()
    rng = random.Random(RANDOM_SEED)

    nominal_rows = []
    point_meta = {}
    pair_id = 0
    for u in SPAN_STATIONS:
        for f in CHORD_FRACTIONS:
            pair_id += 1
            for side in ("pressure", "suction"):
                x, y, z, normal, twist = nominal_point(u, f, side, lower, upper, chord)
                point_id = pair_id if side == "pressure" else pair_id + 15
                nominal_rows.append({
                    "point_id": point_id,
                    "pair_id": pair_id,
                    "pair_key": f"{pair_id}+{pair_id + 15}",
                    "side": side,
                    "span_u": u,
                    "chord_fraction": f,
                    "x_nominal_in": x,
                    "y_nominal_in": y,
                    "z_nominal_in": z,
                    "normal_y": normal[1],
                    "normal_z": normal[2],
                })
                point_meta[(pair_id, side)] = (point_id, u, f, y, z, normal)

    with (HERE / "v4_inspection_points_nominal.csv").open(
        "w", encoding="ascii", newline=""
    ) as f:
        writer = csv.DictWriter(f, fieldnames=list(nominal_rows[0].keys()))
        writer.writeheader()
        writer.writerows(nominal_rows)

    inspection_rows = []
    wear_rows = []
    for part in range(1, 17):
        wear_fraction = (part - 1) / 15.0
        # Effective tool-state evolution.  These are audit values; the
        # inspection-field drift is produced explicitly below.
        t1_radius = 0.25 - 0.00020 * wear_fraction
        t2_radius = 0.125 - 0.00010 * wear_fraction
        t1_length_wear = 0.0010 * wear_fraction
        t2_length_wear = 0.0006 * wear_fraction
        wear_rows.append({
            "part_id": part,
            "wear_fraction": wear_fraction,
            "T1_effective_radius_in": t1_radius,
            "T2_effective_radius_in": t2_radius,
            "T1_length_wear_in": t1_length_wear,
            "T2_length_wear_in": t2_length_wear,
        })

        for pair in range(1, 16):
            u = SPAN_STATIONS[(pair - 1) // 3]
            f = CHORD_FRACTIONS[(pair - 1) % 3]
            for side in ("pressure", "suction"):
                point_id, u, f, y, z, normal = point_meta[(pair, side)]
                u = float(u)
                f = float(f)
                start, end = PASS_RANGES[(side, f)]
                ex, ey, ez, source_line = nearest_path_error(
                    v3_rows, start, end, u * SPAN_IN
                )
                path_component = ey * normal[1] + ez * normal[2]

                # Compliance: higher toward the tip and mid-chord.
                side_gain = 1.0 if side == "pressure" else 0.85
                deflection = (
                    DEFLECTION_MAX_IN
                    * (u ** 1.6)
                    * (0.5 + 0.5 * math.sin(math.pi * f))
                    * side_gain
                    * (1.0 + 0.10 * wear_fraction)
                )
                # Tool-wear drift grows with part index.
                wear = (
                    WEAR_MAX_IN
                    * (wear_fraction ** 1.2)
                    * (0.3 + 0.7 * u)
                    * (0.5 + 0.5 * math.sin(math.pi * f))
                    * side_gain
                )
                process = rng.gauss(0.0, PROCESS_SIGMA_IN)
                total = path_component + deflection + wear + process
                inspection_rows.append({
                    "part_id": part,
                    "point_id": point_id,
                    "pair_id": pair,
                    "pair_key": f"{pair}+{pair + 15}",
                    "side": side,
                    "span_u": u,
                    "chord_fraction": f,
                    "path_component_in": path_component,
                    "deflection_component_in": deflection,
                    "wear_component_in": wear,
                    "process_component_in": process,
                    "total_deviation_in": total,
                    "source_v3_line": source_line,
                })

    with (HERE / "v4_tool_wear_states.csv").open(
        "w", encoding="ascii", newline=""
    ) as f:
        writer = csv.DictWriter(f, fieldnames=list(wear_rows[0].keys()))
        writer.writeheader()
        writer.writerows(wear_rows)

    with (HERE / "v4_inspection_16parts_30points.csv").open(
        "w", encoding="ascii", newline=""
    ) as f:
        writer = csv.DictWriter(f, fieldnames=list(inspection_rows[0].keys()))
        writer.writeheader()
        writer.writerows(inspection_rows)

    print("nominal points", len(nominal_rows))
    print("inspection rows", len(inspection_rows))
    print("wrote v4_inspection_points_nominal.csv")
    print("wrote v4_tool_wear_states.csv")
    print("wrote v4_inspection_16parts_30points.csv")


if __name__ == "__main__":
    main()
