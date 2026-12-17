"""Generate the Dify/MAKA decomposition and compensation results directly from the
same MAKA bridge backend that Dify uses. No LLM/Dify calls are made here.

The backend is the deterministic Table-2 tool library exposed by
scripts/serve_maka.py on port 8800. Each tool is executed separately, matching
the Dify tool-call semantics.
"""
import csv
import json
from pathlib import Path

import pandas as pd
import requests

BASE = "http://127.0.0.1:8800"
ENV_PATH = Path(r"D:\桌面\MAKA\.env.bridge")
OUT_DIR = Path(r"D:\桌面\MAKA\digital_twin\phase3\data")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def read_api_key() -> str:
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        if line.startswith("MAKA_API_KEY="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("MAKA_API_KEY not found")


HEADERS = {"Authorization": f"Bearer {read_api_key()}"}


def tool(name: str, args: dict | None = None) -> dict:
    r = requests.post(
        f"{BASE}/tools/execute",
        headers=HEADERS,
        json={"tool": name, "args": args or {}},
        timeout=120,
    )
    r.raise_for_status()
    data = r.json()
    if not data.get("ok"):
        raise RuntimeError(f"{name} failed: {data.get('error')}")
    return data


calls = {}
calls["pairs"] = tool("compute_inspection_pairs", {})
calls["pathing"] = tool("rb_compute_pathing_dev", {})
p_pathing = calls["pathing"]["values"]["p_pathing_in"]
calls["wear"] = tool("rb_compute_wear_drift", {"p_pathing_in": p_pathing})
calls["process"] = tool("rb_compute_process_variability", {"p_pathing_in": p_pathing})
calls["residual"] = tool(
    "rb_compute_residual_systematic",
    {"p_pathing_in": p_pathing, "target_part": 16},
)
calls["attribution"] = tool(
    "rb_compute_attribution_fractions",
    {"p_pathing_in": p_pathing, "target_part": 16},
)
calls["average"] = tool("rb_compute_average", {})
calls["std"] = tool("rb_compute_std_dev", {})
calls["compensation"] = tool(
    "rb_compute_pair_tool_comp",
    {
        "p_pathing_in": p_pathing,
        "target_part": 16,
        "source": "drift",
        "w_drift_in": calls["wear"]["values"]["w_drift_in"],
        "tilt_deg": 25.0,
        "tilt_convention": "paper_text",
        "max_radius_offset_in": 0.0050,
        "max_length_offset_in": 0.0100,
    },
)

keys = calls["pathing"]["values"]["pair_keys"]

decomp = pd.DataFrame({
    "pair_key": keys,
    "p_pathing_in": calls["pathing"]["values"]["p_pathing_in"],
    "w_drift_in": calls["wear"]["values"]["w_drift_in"],
    "b_drift_in_per_part": calls["wear"]["values"]["b_drift_in_per_part"],
    "w_eps_in": calls["process"]["values"]["w_eps_in"],
    "c_baseline_in": calls["residual"]["values"]["c_baseline_in"],
    "residual_at_part16_in": calls["residual"]["values"]["residual_systematic_in"],
    "phi_pathing": calls["attribution"]["values"]["phi_pathing"],
    "phi_baseline": calls["attribution"]["values"]["phi_compliance"],
    "phi_drift": calls["attribution"]["values"]["phi_drift"],
    "psi_variability": calls["attribution"]["values"]["psi_variability"],
    "mean_s_in": calls["average"]["values"]["mean_per_pair_in"],
    "std_s_in": calls["std"]["values"]["std_per_pair_in"],
})

comp = pd.DataFrame({
    "pair_key": keys,
    "Delta_in": calls["compensation"]["values"]["delta_in"],
    "Trc_in": calls["compensation"]["values"]["Trc_in"],
    "Tlc_in": calls["compensation"]["values"]["Tlc_in"],
    "t_radial_in": [v[0] for v in calls["compensation"]["values"]["t_vectors"]],
    "t_axial_in": [v[1] for v in calls["compensation"]["values"]["t_vectors"]],
    "source": calls["compensation"]["values"]["source"],
    "target_part": calls["compensation"]["values"]["target_part"],
    "theta_deg": calls["compensation"]["values"]["theta_deg"],
    "tilt_convention": calls["compensation"]["values"]["tilt_convention"],
})

decomp_path = OUT_DIR / "v14_maka_decomposition_15pairs.csv"
comp_path = OUT_DIR / "v14_maka_compensation_15pairs.csv"
decomp.to_csv(decomp_path, index=False)
comp.to_csv(comp_path, index=False)

raw_path = OUT_DIR / "v14_maka_direct_results_raw.json"
raw_path.write_text(
    json.dumps(calls, ensure_ascii=False, indent=2), encoding="utf-8"
)

print("saved", decomp_path)
print("saved", comp_path)
print("saved", raw_path)
print("\nPair 2+17 (backend result):")
print(decomp[decomp.pair_key == "2+17"].to_string(index=False))
print(comp[comp.pair_key == "2+17"].to_string(index=False))
