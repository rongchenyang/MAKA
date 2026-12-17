"""Generate a paper-workflow 10-operation kinematic reconstruction.

The paper (MAKA, arXiv:2605.04003) specifies ten operations and two tools:
  T1: four-flute 1/2 in TiAlN-coated carbide ball end mill (rough/semi-finish)
  T2: six-flute 1/4 in solid carbide undercutting end mill (finish)

The original NX CAM paths and stock model are not available.  This program
uses the current Rotor37 single-section blade and paper operation names to
produce a runnable operation-sequence / tool-change baseline.  It is not the
original CCAT CAM program.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
OUT = HERE / "output"
PROFILE = OUT / "paper_blade_midspan_section.csv"
GCODE = OUT / "rotor37_paper10ops_reconstruction.ngc"

SPAN_IN = 3.0
ROOT_CHORD_IN = 1.0
TIP_CHORD_IN = 0.6
ROOT_TWIST_DEG = 15.0
TIP_TWIST_DEG = 5.0
MID_TWIST_DEG = 10.0

T1_RADIUS_IN = 0.25
T2_RADIUS_IN = 0.125
TOOL_TILT_DEG = 25.0
SAFE_Z_IN = 1.0

T1_SPINDLE_RPM = 917
T1_FEED_IPM = 22.8
T2_SPINDLE_RPM = 3667
T2_FEED_IPM = 15.4

ROUGH_ALLOWANCE_IN = 0.040
SEMI_ALLOWANCE_IN = 0.015

PLATFORM_X0_IN = -0.40
PLATFORM_X1_IN = 0.02
PLATFORM_Y0_IN = -0.55
PLATFORM_Y1_IN = 0.55
PLATFORM_TOP_Z_IN = 0.275


def load_profile():
    points = []
    with PROFILE.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            points.append((float(row["y_mm"]), float(row["z_mm"])))
    if len(points) < 10:
        raise RuntimeError("Profile is too short")
    return points


def farthest_pair(points):
    best = -1.0
    pair = (0, 0)
    for i in range(len(points)):
        y1, z1 = points[i]
        for j in range(i + 1, len(points)):
            y2, z2 = points[j]
            d2 = (y2 - y1) ** 2 + (z2 - z1) ** 2
            if d2 > best:
                best = d2
                pair = (i, j)
    return pair, math.sqrt(best)


def ring_indices(start, end, n):
    out = []
    k = start
    for _ in range(n):
        out.append(k)
        if k == end:
            break
        k = (k + 1) % n
    return out


def load_branches():
    raw = load_profile()
    (i, j), chord = farthest_pair(raw)
    a = math.radians(-MID_TWIST_DEG)
    ca, sa = math.cos(a), math.sin(a)
    base = [(y * ca - z * sa, y * sa + z * ca) for y, z in raw]

    n = len(base)
    branches = []
    for chain in (ring_indices(i, j, n), ring_indices(j, i, n)):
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
            if y1 == y0:
                return 0.5 * (z0 + z1)
            t = (y - y0) / (y1 - y0)
            return z0 + t * (z1 - z0)
    return points[-1][1]


class Program:
    def __init__(self, lower, upper, base_chord):
        self.lower = lower
        self.upper = upper
        self.base_chord = base_chord
        self.lines = [
            "%",
            "(PAPER ROTOR BLADE - 10 OPERATION KINEMATIC RECONSTRUCTION)",
            "(MAKA paper workflow: 10 operations, T1 rough/semi, T2 finish)",
            "(NOT the original CCAT/NX CAM program; paths use the current)",
            "(Rotor37 single-section surrogate and paper operation names)",
            "G20",
            "G90",
            "G94",
            "G17",
            "G40 G49 G80",
            "G54",
        ]
        self._tool = None

    def tool_change(self, tool, rpm, diameter):
        self.lines += [
            "",
            f"(--- T{tool} change; {diameter} in tool ---)",
            f"G0 Z{SAFE_Z_IN:.4f}",
            "M5",
            "G49",
            f"T{tool} M6",
            f"G43 H{tool}",
            f"S{rpm} M3",
        ]
        self._tool = tool

    def profile_z(self, fraction, side):
        y = (fraction - 0.5) * self.base_chord
        return interp(self.upper if side == "pressure" else self.lower, y)

    def blade_pass(self, tool_radius, feed, side, fraction, x0, x1, n,
                   allowance):
        pts = []
        for k in range(n):
            x_in = x0 + (x1 - x0) * k / (n - 1)
            u = x_in / SPAN_IN
            chord_in = ROOT_CHORD_IN + (TIP_CHORD_IN - ROOT_CHORD_IN) * u
            twist = ROOT_TWIST_DEG + (TIP_TWIST_DEG - ROOT_TWIST_DEG) * u
            scale = chord_in * 25.4 / self.base_chord
            z_base = self.profile_z(fraction, side) * scale
            y_contact = (fraction - 0.5) * chord_in * 25.4
            if side == "pressure":
                y_m = y_contact
                z_m = z_base + allowance
                a_deg = -twist
            else:
                y_m = -y_contact
                z_m = -z_base + allowance
                a_deg = 180.0 - twist
            tr = math.radians(TOOL_TILT_DEG)
            y_tool = y_m / 25.4 + tool_radius * math.sin(tr)
            z_tool = z_m / 25.4 + tool_radius * math.cos(tr)
            pts.append((x_in, y_tool, z_tool, a_deg))
        x0p, y0p, z0p, a0p = pts[0]
        self.lines += [
            f"G0 Z{SAFE_Z_IN:.4f}",
            f"G0 X{x0p:.4f} Y{y0p:.4f} A{a0p:.4f}",
            f"G1 Z{z0p:.4f} F{feed:.3f}",
        ]
        for x, y, z, a in pts[1:]:
            self.lines.append(
                f"G1 X{x:.4f} Y{y:.4f} Z{z:.4f} A{a:.4f} F{feed:.3f}"
            )
        self.lines.append(f"G0 Z{SAFE_Z_IN:.4f}")

    def platform_outer(self, tool_radius, feed, z_contact, tool_id):
        # Simple rectangular outside contour, offset by tool radius.
        x0 = PLATFORM_X0_IN - tool_radius
        x1 = PLATFORM_X1_IN + tool_radius
        y0 = PLATFORM_Y0_IN - tool_radius
        y1 = PLATFORM_Y1_IN + tool_radius
        tr = math.radians(TOOL_TILT_DEG)
        z_tool = z_contact + tool_radius * math.cos(tr)
        yoff = tool_radius * math.sin(tr)
        pts = [
            (x0, y0 + yoff),
            (x1, y0 + yoff),
            (x1, y1 + yoff),
            (x0, y1 + yoff),
            (x0, y0 + yoff),
        ]
        self.lines += [
            f"G0 Z{SAFE_Z_IN:.4f}",
            f"G0 X{pts[0][0]:.4f} Y{pts[0][1]:.4f} A0.0000",
            f"G1 Z{z_tool:.4f} F{feed:.3f}",
        ]
        for x, y in pts[1:]:
            self.lines.append(f"G1 X{x:.4f} Y{y:.4f} F{feed:.3f}")
        self.lines.append(f"G0 Z{SAFE_Z_IN:.4f}")

    def platform_top(self, tool_radius, feed):
        tr = math.radians(TOOL_TILT_DEG)
        z_tool = PLATFORM_TOP_Z_IN + tool_radius * math.cos(tr)
        yoff = tool_radius * math.sin(tr)
        y_values = [-0.40, -0.20, 0.0, 0.20, 0.40]
        x0 = PLATFORM_X0_IN + 0.05
        x1 = PLATFORM_X1_IN - 0.05
        for y in y_values:
            self.lines += [
                f"G0 Z{SAFE_Z_IN:.4f}",
                f"G0 X{x0:.4f} Y{y + yoff:.4f} A0.0000",
                f"G1 Z{z_tool:.4f} F{feed:.3f}",
                f"G1 X{x1:.4f} Y{y + yoff:.4f} F{feed:.3f}",
                f"G0 Z{SAFE_Z_IN:.4f}",
            ]

    def op(self, title):
        self.lines += ["", f"({title})"]

    def finish(self):
        self.lines += [
            "",
            "M5",
            "G49",
            f"G0 Z{SAFE_Z_IN:.4f}",
            "M30",
            "%",
        ]


def main():
    lower, upper, chord = load_branches()
    p = Program(lower, upper, chord)

    # T1: operations 1-6; paper roughing/semi-finishing tool.
    p.tool_change(1, T1_SPINDLE_RPM, "1/2")
    p.op("Operation 1 - Tip Engage, T1 1/2 in ball end mill")
    p.blade_pass(
        T1_RADIUS_IN, T1_FEED_IPM, "pressure", 0.50,
        2.80, 3.00, 15, ROUGH_ALLOWANCE_IN,
    )
    p.op("Operation 2 - Top Half Rough, T1")
    for fraction in (0.20, 0.50, 0.80):
        p.blade_pass(
            T1_RADIUS_IN, T1_FEED_IPM, "pressure", fraction,
            0.10, 2.95, 29, ROUGH_ALLOWANCE_IN,
        )
    p.op("Operation 3 - Top Half Semi Finish, T1")
    for fraction in (0.20, 0.50, 0.80):
        p.blade_pass(
            T1_RADIUS_IN, T1_FEED_IPM, "pressure", fraction,
            0.10, 2.95, 29, SEMI_ALLOWANCE_IN,
        )
    p.op("Operation 4 - Bottom Half Rough, T1")
    for fraction in (0.20, 0.50, 0.80):
        p.blade_pass(
            T1_RADIUS_IN, T1_FEED_IPM, "suction", fraction,
            0.10, 2.95, 29, ROUGH_ALLOWANCE_IN,
        )
    p.op("Operation 5 - Bottom Half Semi Finish, T1")
    for fraction in (0.20, 0.50, 0.80):
        p.blade_pass(
            T1_RADIUS_IN, T1_FEED_IPM, "suction", fraction,
            0.10, 2.95, 29, SEMI_ALLOWANCE_IN,
        )
    p.op("Operation 6 - Platform Outer Rough, T1")
    p.platform_outer(T1_RADIUS_IN, T1_FEED_IPM, -0.10, 1)
    p.platform_outer(T1_RADIUS_IN, T1_FEED_IPM, 0.05, 1)

    # T2: operations 7-10; paper finishing tool.
    p.tool_change(2, T2_SPINDLE_RPM, "1/4")
    p.op("Operation 7 - Platform Outer Finish, T2")
    p.platform_outer(T2_RADIUS_IN, T2_FEED_IPM, -0.05, 2)
    p.op("Operation 8 - Platform Top Finish, T2")
    p.platform_top(T2_RADIUS_IN, T2_FEED_IPM)
    p.op("Operation 9 - Blade Finish, T2")
    for side in ("pressure", "suction"):
        for fraction in (0.20, 0.50, 0.80):
            p.blade_pass(
                T2_RADIUS_IN, T2_FEED_IPM, side, fraction,
                0.10, 2.95, 49, 0.0,
            )
    p.op("Operation 10 - Tip Finish, T2")
    for side in ("pressure", "suction"):
        p.blade_pass(
            T2_RADIUS_IN, T2_FEED_IPM, side, 0.50,
            2.90, 3.00, 15, 0.0,
        )
    p.finish()

    OUT.mkdir(exist_ok=True)
    GCODE.write_text("\n".join(p.lines) + "\n", encoding="ascii")
    print("wrote:", GCODE, "lines:", len(p.lines))


if __name__ == "__main__":
    main()
