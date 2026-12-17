"""Generate a larger compensation vector using MAKA source=uncompensated_total.

The previous G-code used source=drift, which only covered the wear-drift proxy.
This version keeps the same pair mapping and G-code injection logic, but changes
the MAKA compensation source to all non-pathing deviation at target part 16.
"""
import json
from pathlib import Path

import pandas as pd
import requests

BASE = "http://127.0.0.1:8800"
ENV_PATH = Path(r"D:\桌面\MAKA\.env.bridge")
OUT_DIR = Path(r"D:\桌面\MAKA\digital_twin\phase3\data")


def read_api_key():
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        if line.startswith("MAKA_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("MAKA_API_KEY not found")


headers = {"Authorization": f"Bearer {read_api_key()}"}
base_url = BASE


def tool(name, args=None):
    r = requests.post(
        f"{base_url}/tools/execute",
        headers=headers,
        json={"tool": name, "args": args or {}},
        timeout=120,
    )
    r.raise_for_status()
    data = r.json()
    if not data.get("ok"):
        raise RuntimeError(f"{name}: {data.get('error')}")
    return data


pathing = tool("rb_compute_pathing_dev", {})
p = pathing["values"]["p_pathing_in"]
comp = tool("rb_compute_pair_tool_comp", {
    "p_pathing_in": p,
    "target_part": 16,
    "source": "uncompensated_total",
    "tilt_deg": 25.0,
    "tilt_convention": "paper_text",
    "max_radius_offset_in": 0.0050,
    "max_length_offset_in": 0.0100,
})

df = pd.DataFrame({
    "pair_key": comp["values"]["pair_keys"],
    "Delta_in": comp["values"]["delta_in"],
    "Trc_in": comp["values"]["Trc_in"],
    "Tlc_in": comp["values"]["Tlc_in"],
    "t_radial_in": [v[0] for v in comp["values"]["t_vectors"]],
    "t_axial_in": [v[1] for v in comp["values"]["t_vectors"]],
    "source": comp["values"]["source"],
    "target_part": comp["values"]["target_part"],
    "theta_deg": comp["values"]["theta_deg"],
    "tilt_convention": comp["values"]["tilt_convention"],
})

out = OUT_DIR / "v16_maka_compensation_total_15pairs.csv"
df.to_csv(out, index=False)
(OUT_DIR / "v16_maka_compensation_total_raw.json").write_text(
    json.dumps({"pathing": pathing, "compensation": comp}, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
print("saved", out)
print("bounded_keys:", comp["values"].get("bounded_keys"))
print(df.to_string(index=False))
