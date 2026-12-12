"""Mechanism calibration for Section 4.4.1.

Two parameters generate every tool-use number in this reproduction:

``r_step``   P(one tool call is emitted with the right identifier and valid arguments),
``o_chain``  P(the dependency order of one extra step is emitted correctly in a single shot).

With ``n_L`` calls demanded at level L, a one-shot answer passes with probability

    P(L) = r_step**n_L * o_chain**(n_L - 1).

Fitting the paper's reported single-shot L1 and L2 rates therefore fixes both parameters in
closed form, and the L3 rate becomes a *prediction* rather than an input:

    r_step  = P(L1)
    o_chain = P(L2) / P(L1)**2
    P_hat(L3) = r_step**n3 * o_chain**(n3 - 1)

The residual between the predicted and the reported L3 is the finding this module exists to
report: two mechanistic parameters cannot drive three levels, because the paper's L3
single-shot rate is 0.0 for all six models while the fit predicts a positive rate.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from ..config import load_model_profiles


def n_calls_for(level: str, questions: list | None = None) -> float:
    """Mean number of gold tool calls the level's questions ask for."""
    from .questions import tool_use_questions

    questions = questions if questions is not None else tool_use_questions()
    sel = [q for q in questions if q.level == level]
    return sum(q.n_gold_calls for q in sel) / max(1, len(sel))


@dataclass
class Calibration:
    profile: str
    n1: float
    n2: float
    n3: float
    reported: dict[str, float] = field(default_factory=dict)
    r_step: float = 0.0
    o_chain: float = 0.0
    predicted_l3: float = 0.0

    @property
    def residual_l3(self) -> float:
        return self.predicted_l3 - self.reported.get("L3", float("nan"))

    def as_dict(self) -> dict[str, Any]:
        return {"profile": self.profile, "n_calls": [self.n1, self.n2, self.n3],
                "reported_single_shot": {k: round(v, 4) for k, v in self.reported.items()},
                "r_step": round(self.r_step, 4), "o_chain": round(self.o_chain, 4),
                "predicted_l3": round(self.predicted_l3, 4),
                "residual_l3": round(self.residual_l3, 4)}


def p_pass(n_calls: float, r_step: float, o_chain: float) -> float:
    return (r_step ** n_calls) * (o_chain ** max(0.0, n_calls - 1))


def params_for(profile: str) -> dict[str, float]:
    """The two fitted mechanism parameters of a model profile.

    These override the shared defaults of ``configs/model_profiles.yaml`` for the six
    benchmarked models: ``r_step`` and ``o_chain`` are inverted from the paper's reported
    *single-shot* L1 and L2 rates only, so the predicted L3 rate -- and every MAKA-assisted
    rate the loop measures -- is an out-of-sample consequence of the mechanism.
    """
    if profile not in load_model_profiles()["models"]:
        return {}
    rep = load_model_profiles()["models"][profile]["reported"].get("tool_use_pass_rate")
    if not rep:
        return {}
    from .questions import tool_use_questions

    questions = tool_use_questions()
    n_calls = {lvl: n_calls_for(lvl, questions) for lvl in ("L1", "L2", "L3")}
    cal = calibrate(profile, n_calls)
    out = {"r_step": cal.r_step, "o_chain": cal.o_chain}
    if cal.n3 > 1:
        # what per-step state-fidelity would have to be for the loop to land on the
        # paper's MAKA-assisted L3 rate; a diagnostic, never used to generate a number
        maka_l3 = float(rep["L3"]["maka"]) / 100.0
        out["s_state_implied"] = round(maka_l3 ** (1.0 / (cal.n3 - 1.0)), 4) if maka_l3 else 0.0
    return out


def calibrate(profile: str, n_calls: dict[str, float] | None = None,
              profiles: dict[str, Any] | None = None) -> Calibration:
    profiles = profiles or load_model_profiles()["models"]
    rep = profiles[profile]["reported"]["tool_use_pass_rate"]
    single = {lvl: float(rep[lvl]["single"]) / 100.0 for lvl in ("L1", "L2", "L3")}
    if n_calls is None:
        from .questions import tool_use_questions

        questions = tool_use_questions()
        n_calls = {lvl: n_calls_for(lvl, questions) for lvl in ("L1", "L2", "L3")}

    p1, p2 = single["L1"], single["L2"]
    r_step = min(1.0, max(1e-6, p1 ** (1.0 / max(1e-6, n_calls["L1"]))) if p1 > 0 else 1e-6)
    # P(L2) = r**n2 * o**(n2-1) inverts to a closed form for the ordering parameter
    excess = max(1e-6, n_calls["L2"] - 1.0)
    o_chain = min(1.0, max(0.0, (p2 / r_step ** n_calls["L2"]) ** (1.0 / excess)))

    return Calibration(
        profile=profile, n1=n_calls["L1"], n2=n_calls["L2"], n3=n_calls["L3"],
        reported=single, r_step=r_step, o_chain=o_chain,
        predicted_l3=p_pass(n_calls["L3"], r_step, o_chain),
    )


def table(profiles: list[str] | None = None,
          measured: dict[str, dict[str, float]] | None = None) -> pd.DataFrame:
    """Per-model calibration rows, with the loop-measured rates joined when available."""
    all_profiles = load_model_profiles()["models"]
    names = profiles or list(all_profiles)
    from .questions import tool_use_questions

    questions = tool_use_questions()
    n_calls = {lvl: n_calls_for(lvl, questions) for lvl in ("L1", "L2", "L3")}
    rows = []
    for name in names:
        cal = calibrate(name, n_calls, all_profiles)
        row = {
            "profile": name,
            "n_L1": round(cal.n1, 2), "n_L2": round(cal.n2, 2), "n_L3": round(cal.n3, 2),
            "r_step_fit": round(cal.r_step, 4), "o_chain_fit": round(cal.o_chain, 4),
            "reported_L1": cal.reported["L1"], "reported_L2": cal.reported["L2"],
            "reported_L3": cal.reported["L3"],
            "predicted_L3": round(cal.predicted_l3, 4),
            "residual_L3": round(cal.residual_l3, 4),
        }
        for lvl, value in (measured or {}).get(name, {}).items():
            row[f"measured_{lvl}"] = round(value, 4)
        rows.append(row)
    return pd.DataFrame(rows)


__all__ = ["Calibration", "calibrate", "n_calls_for", "p_pass", "table"]
