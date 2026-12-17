"""Generate a four-axis Blade Finish verification path from the exported
Rotor37 single-section profile.

Input:  output/paper_blade_midspan_section.csv
Output: output/blade_finish_rotor37.ngc

The profile is the 50% span section of the paper-dimension blade.  The final
blade is a linear taper/twist of this single section:
  span 3 in, chord 1.0 -> 0.6 in, twist 15 -> 5 deg.
Six passes are emitted: upper/lower surfaces at 20%, 50% and 80% chord.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
OUT = HERE / "output"
PROFILE = OUT / "paper_blade_midspan_section.csv"
GCODE = OUT / "blade_finish_rotor37.ngc"

SPAN_IN = 3.0
SPAN_MM = 76.2
ROOT_CHORD_IN = 1.0
TIP_CHORD_IN = 0.6
ROOT_TWIST_DEG = 15.0
TIP_TWIST_DEG = 5.0
MID_TWIST_DEG = 10.0  # the exported profile was taken at 50% span

TOOL_RADIUS_IN = 0.125  # 1/4 in finishing tool approximation
TOOL_TILT_DEG = 25.0
FEED_IPM = 15.4
SPINDLE_RPM = 3667
CHORD_FRACTIONS = (0.20, 0.50, 0.80)
SAFE_Z_IN = 0.50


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


def main():
    raw = load_profile()
    (i, j), chord = farthest_pair(raw)

    # Remove the 10 deg mid-span design twist.  This recovers the master
    # profile in the same orientation used by the A-axis compensation.
    a = math.radians(-MID_TWIST_DEG)
    ca, sa = math.cos(a), math.sin(a)
    base = [(y * ca - z * sa, y * sa + z * ca) for y, z in raw]

    n = len(base)
    chain_a = ring_indices(i, j, n)
    chain_b = ring_indices(j, i, n)
    branches = []
    for chain in (chain_a, chain_b):
        pts = sorted(((base[k][0], base[k][1]) for k in chain), key=lambda p: p[0])
        mean_z = sum(p[1] for p in pts) / len(pts)
        branches.append((mean_z, pts))
    branches.sort(key=lambda item: item[0])
    lower = branches[0][1]
    upper = branches[1][1]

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

    def profile_z(fraction, side):
        # chord is centered at Y=0 in the master profile.
        y = (fraction - 0.5) * chord
        return interp(upper if side == "pressure" else lower, y)

    n_x = 49
    lines = [
        "%",
        "(PAPER BLADE FINISH - ROTOR37 SINGLE-SECTION MASTER)",
        "(3 in span, root chord 1.0 in, tip chord 0.6 in, twist 15->5 deg)",
        "(Four axes: X/Y/Z/A; A un-twists the blade; tool tilt 25 deg fixed)",
        "(Tool: 1/4 in finishing mill approximated as R=0.125 in)",
        "(Kinematic verification path, not production CAM)",
        "G20",
        "G90",
        "G94",
        "G17",
        "G40 G49 G80",
        "G54",
        "(Tool change omitted for first simulation run; tool is 1/4 in)",
        f"S{SPINDLE_RPM} M3",
    ]

    def add_pass(side, fraction):
        pass_lines = []
        for k in range(n_x):
            x_in = 0.10 + (2.95 - 0.10) * k / (n_x - 1)
            u = x_in / SPAN_IN
            chord_in = ROOT_CHORD_IN + (TIP_CHORD_IN - ROOT_CHORD_IN) * u
            twist = ROOT_TWIST_DEG + (TIP_TWIST_DEG - ROOT_TWIST_DEG) * u
            scale = chord_in * 25.4 / chord
            z_base = profile_z(fraction, side)
            y_contact = (fraction - 0.5) * chord_in * 25.4
            z_contact = z_base * scale
            if side == "pressure":
                y_m, z_m = y_contact, z_contact
                a_deg = -twist
            else:
                # Put the suction surface up with an extra 180 deg.
                y_m, z_m = -y_contact, -z_contact
                a_deg = 180.0 - twist
            tool_r = TOOL_RADIUS_IN * 25.4
            tr = math.radians(TOOL_TILT_DEG)
            y_tool = y_m + tool_r * math.sin(tr)
            z_tool = z_m + tool_r * math.cos(tr)
            pass_lines.append((
                x_in,
                y_tool / 25.4,
                z_tool / 25.4,
                a_deg,
            ))
        max_z = max(p[2] for p in pass_lines)
        safe = max(SAFE_Z_IN, max_z + 0.20)
        lines.append("")
        lines.append(f"({side} side, chord fraction {fraction:.2f})")
        x0, y0, z0, a0 = pass_lines[0]
        lines.append(f"G0 Z{safe:.4f}")
        lines.append(f"G0 X{x0:.4f} Y{y0:.4f} A{a0:.4f}")
        lines.append(f"G1 Z{z0:.4f} F{FEED_IPM:.3f}")
        for x, y, z, a in pass_lines[1:]:
            lines.append(
                f"G1 X{x:.4f} Y{y:.4f} Z{z:.4f} A{a:.4f} F{FEED_IPM:.3f}"
            )
        lines.append(f"G0 Z{safe:.4f}")

    for side in ("pressure", "suction"):
        for fraction in CHORD_FRACTIONS:
            add_pass(side, fraction)

    lines += ["", "M5", "G0 Z1.0000", "M30", "%"]
    OUT.mkdir(exist_ok=True)
    GCODE.write_text("\n".join(lines) + "\n", encoding="ascii")
    print("profile chord_mm:", round(chord, 5))
    print("wrote:", GCODE, "lines:", len(lines))


if __name__ == "__main__":
    main()
