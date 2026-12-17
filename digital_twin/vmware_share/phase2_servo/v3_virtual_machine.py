#!/usr/bin/env python3
"""v3 virtual-machine simulator.

Input: LinuxCNC command samples (the v2 sampler CSV).
Output: simulated executed trajectory with explicit error components.

Model chain per axis:
    position command
      -> discrete PID position controller
      -> second-order motor/load plant (mass = 1, damping via Kd)
      -> Coulomb + viscous friction disturbance
      -> backlash/hysteresis operator
      -> simplified axis geometric error map

The parameter file is explicitly marked synthetic/measured.  The current
numbers are uncalibrated scenario values for pipeline development.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
AXIS_NAMES = ("X", "Y", "Z", "A")
COLS = ("sample", "Xc", "Yc", "Zc", "Ac", "Xf", "Yf", "Zf", "Af", "line")


class AxisState:
    def __init__(self, name, initial, cfg, dt):
        self.name = name
        self.x = initial
        self.v = 0.0
        self.integral = 0.0
        self.e_prev = 0.0
        self.load = initial
        self.started = False
        self.cfg = cfg
        self.dt = dt
        self.f0 = cfg["f0"]
        self.zeta = cfg["zeta"]
        self.ki_factor = cfg["ki_factor"]

    def step(self, command):
        c = self.cfg
        dt = self.dt
        w = 2.0 * math.pi * self.f0
        kp = w * w
        kd = 2.0 * self.zeta * w
        ki = self.ki_factor * w ** 3

        e = command - self.x
        if not self.started:
            self.e_prev = e
            self.started = True
        self.integral += e * dt
        # Bound the integral contribution to avoid windup on the initial
        # command step and during reversals.
        if abs(ki * self.integral) > 50.0:
            self.integral = math.copysign(50.0 / max(ki, 1e-12), self.integral)
        de = (e - self.e_prev) / dt
        self.e_prev = e
        u = kp * e + ki * self.integral + kd * de

        friction = (
            c["fc"] * math.tanh(self.v / c["vs"]) + c["fv"] * self.v
        )
        a = u - friction
        self.v += a * dt
        self.x += self.v * dt

        # Backlash/hysteresis operator: the load side follows the servo
        # position through a deadband of width c["backlash"].
        b = c["backlash"]
        if self.x > self.load + b / 2.0:
            self.load = self.x - b / 2.0
        elif self.x < self.load - b / 2.0:
            self.load = self.x + b / 2.0
        return self.x, self.load


def read_command_rows(path):
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s:
                continue
            parts = s.split()
            if len(parts) != len(COLS):
                raise RuntimeError(f"unexpected row: {line!r}")
            rows.append(parts)
    if not rows:
        raise RuntimeError("empty command file")
    program = [i for i, r in enumerate(rows) if int(float(r[9])) > 0]
    if not program:
        raise RuntimeError("no program rows (program_line > 0)")
    return rows, program[0], program[-1]


def geometric_transform(load, geom):
    X, Y, Z, A = load["X"], load["Y"], load["Z"], load["A"]
    gx = geom["X"]
    gy = geom["Y"]
    gz = geom["Z"]
    ga = geom["A"]
    return {
        "X": (1.0 + gx["scale"]) * X + gx["kxy"] * Y + gx["kxz"] * Z
        + gx["quad"] * X * X + gx["offset"],
        "Y": (1.0 + gy["scale"]) * Y + gy["kyx"] * X + gy["kyz"] * Z
        + gy["quad"] * Y * Y + gy["offset"],
        "Z": (1.0 + gz["scale"]) * Z + gz["kzx"] * X + gz["kzy"] * Y
        + gz["quad"] * Z * Z + gz["offset"],
        "A": (1.0 + ga["scale"]) * A
        + ga["cyclic"] * math.sin(math.radians(A)) + ga["offset"],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=HERE / "servo_10op_v2_path.csv")
    parser.add_argument("--params", type=Path, default=HERE / "v3_params.json")
    parser.add_argument("--outdir", type=Path, default=HERE)
    args = parser.parse_args()

    params = json.loads(args.params.read_text(encoding="utf-8"))
    dt = float(params["dt"])
    off = params["work_offset"]
    rows, start, end = read_command_rows(args.data)
    args.outdir.mkdir(parents=True, exist_ok=True)

    first = rows[start]
    initial = {
        name: float(first[i]) - float(off[name])
        for i, name in enumerate(AXIS_NAMES, 1)
    }
    states = {
        name: AxisState(name, initial[name], params["axes"][name], dt)
        for name in AXIS_NAMES
    }

    component = {
        name: {k: [] for k in ("servo", "backlash", "geom", "total")}
        for name in AXIS_NAMES
    }
    outputs = []
    for r in rows[start:end + 1]:
        sample = int(float(r[0]))
        cmd = {
            name: float(r[i]) - float(off[name])
            for i, name in enumerate(AXIS_NAMES, 1)
        }
        servo, load = {}, {}
        for name in AXIS_NAMES:
            servo[name], load[name] = states[name].step(cmd[name])
        actual = geometric_transform(load, params["geometry"])
        out = {
            "sample": sample,
            "time_s": sample * dt,
            "program_line": int(float(r[9])),
        }
        for name in AXIS_NAMES:
            out[name + "_cmd"] = cmd[name]
            out[name + "_servo"] = servo[name]
            out[name + "_load"] = load[name]
            out[name + "_actual"] = actual[name]
            out[name + "_err"] = cmd[name] - actual[name]
            component[name]["servo"].append(cmd[name] - servo[name])
            component[name]["backlash"].append(servo[name] - load[name])
            component[name]["geom"].append(load[name] - actual[name])
            component[name]["total"].append(cmd[name] - actual[name])
        outputs.append(out)

    out_csv = args.outdir / "v3_actual_path.csv"
    with out_csv.open("w", encoding="ascii", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(outputs[0].keys()))
        writer.writeheader()
        writer.writerows(outputs)

    summary_rows = []
    for name in AXIS_NAMES:
        row = {"axis": name}
        for comp, values in component[name].items():
            row[comp + "_rms"] = math.sqrt(sum(v * v for v in values) / len(values))
            row[comp + "_maxabs"] = max(abs(v) for v in values)
        summary_rows.append(row)
    with (args.outdir / "v3_error_summary.csv").open(
        "w", encoding="ascii", newline=""
    ) as f:
        writer = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        writer.writeheader()
        writer.writerows(summary_rows)

    print("samples", len(rows), "program", start, end, "simulated", len(outputs))
    for row in summary_rows:
        print(row)
    print("wrote", out_csv)
    print("wrote", args.outdir / "v3_error_summary.csv")


if __name__ == "__main__":
    main()
