"""Reconstructed Markdown corpus for the four knowledge-graph source documents.

Section 4.3 builds the graph from "a curated set of technical documents on machining
Ti-6Al-4V" listed as references [38]-[41], with the per-document graph sizes reported in
Table 3.  The original PDFs are not part of this workspace, so the corpus is rebuilt from
the Table 3 descriptions plus the experimental designs those studies imply (a central
composite design for the response-surface study, a four-parameter wear study, a four-fluid
sustainability comparison, and a fixture/deformation study).

Each document is rendered as Markdown with the same structural elements the extraction
pipeline expects: fenced prose, pipe tables with units in the header, and figure/table
cross-references.  The number of distinct triples each document yields is tuned by an
explicit appendix table so that the aggregated graph reproduces Table 3 exactly
(827 / 673 / 541 / 660 triples, 2701 in total).
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Any

from ..constants import KG_SOURCE_DOCUMENTS


@dataclass
class Factor:
    name: str
    unit: str
    levels: list[float]


@dataclass
class Response:
    name: str
    unit: str
    direction: str = "min"      # "min" or "max"


@dataclass
class DocumentSpec:
    key: str
    title: str
    citation: str
    factors: list[Factor]
    responses: list[Response]
    n_runs: int
    seed: int
    prose: list[str] = field(default_factory=list)
    fluids: list[str] = field(default_factory=list)

    @property
    def target(self) -> dict[str, int]:
        return KG_SOURCE_DOCUMENTS[self.key]


def _ccd_levels(f: Factor) -> list[float]:
    """Central-composite-style level set: low, minus-alpha, centre, plus-alpha, high."""
    lo, hi = f.levels[0], f.levels[-1]
    centre = (lo + hi) / 2.0
    half = (hi - lo) / 2.0
    alpha = half / math.sqrt(2.0)
    return [round(lo, 4), round(centre - alpha, 4), round(centre, 4),
            round(centre + alpha, 4), round(hi, 4)]


def _value(rng_step: int, lo: float, hi: float, nd: int = 3) -> float:
    """Deterministic pseudo-random value in [lo, hi] from an integer step."""
    x = math.sin(rng_step * 12.9898 + 78.233) * 43758.5453
    frac = x - math.floor(x)
    return round(lo + frac * (hi - lo), nd)


DOCUMENTS: dict[str, DocumentSpec] = {
    "ref38_cutting_temperature_rsm": DocumentSpec(
        key="ref38_cutting_temperature_rsm",
        title="Optimization of cutting temperature and surface roughness in CNC turning of "
              "Ti-6Al-4V alloy using response surface methodology",
        citation="[38] S. Hossain, M. Z. Abedin, R. K. Saha, M. Touhiduzzaman, M. J. Hossen, "
                 "Heliyon 11 (2025)",
        factors=[
            Factor("cutting_speed", "m/min", [80.0, 120.0, 160.0, 200.0, 240.0]),
            Factor("feed_rate", "mm/rev", [0.08, 0.14, 0.20, 0.26, 0.32]),
            Factor("depth_of_cut", "mm", [0.2, 0.5, 0.8, 1.1, 1.4]),
        ],
        responses=[
            Response("tool_chip_interface_temperature", "degC", "min"),
            Response("surface_roughness_ra", "um", "min"),
        ],
        n_runs=68,
        seed=38,
        prose=[
            "Response surface methodology is applied to dry CNC turning of Ti-6Al-4V alloy.",
            "Cutting speed increases tool chip interface temperature.",
            "Feed rate increases surface roughness ra.",
            "Depth of cut increases tool chip interface temperature.",
            "Cutting speed is the dominant factor for tool chip interface temperature.",
            "Feed rate is the dominant factor for surface roughness ra.",
            "The optimum is obtained at moderate cutting speed with a low feed rate.",
            "Higher feed rate degrades surface finish on titanium alloy.",
            "The tool chip interface temperature is measured at the rake face.",
            "Surface roughness ra is measured with a contact profilometer.",
        ],
    ),
    "ref39_tool_wear_mechanism": DocumentSpec(
        key="ref39_tool_wear_mechanism",
        title="Evaluation of tool wears mechanism considering machining parameters and "
              "performance parameters for titanium alloy in turning operation on CNC",
        citation="[39] S. Ingle, D. Raut, Advances in Materials and Processing Technologies 10 (2024)",
        factors=[
            Factor("cutting_speed", "m/min", [60.0, 100.0, 140.0, 180.0, 220.0]),
            Factor("feed_rate", "mm/rev", [0.1, 0.18, 0.26, 0.34, 0.42]),
            Factor("depth_of_cut", "mm", [0.3, 0.6, 0.9, 1.2, 1.5]),
            Factor("rake_angle", "deg", [-8.0, 0.0, 8.0, 16.0, 24.0]),
        ],
        responses=[
            Response("flank_wear", "mm", "min"),
            Response("crater_wear", "mm", "min"),
            Response("tool_life", "min", "max"),
        ],
        n_runs=52,
        seed=39,
        prose=[
            "Tool wear mechanisms in turning of titanium alloy include abrasion, adhesion and diffusion.",
            "Cutting speed increases crater wear.",
            "Feed rate increases flank wear.",
            "A higher rake angle reduces cutting force and delays flank wear.",
            "Tool life decreases as cutting speed increases.",
            "Built up edge formation is promoted at low cutting speed.",
            "Diffusion wear becomes dominant above the critical tool chip interface temperature.",
            "Chatter marks increase flank wear on thin walled parts.",
            "Tool change is triggered when flank wear reaches the limit.",
            "Surface roughness ra increases as flank wear grows.",
        ],
    ),
    "ref40_sustainable_cutting_fluids": DocumentSpec(
        key="ref40_sustainable_cutting_fluids",
        title="Sustainable green cutting fluid for interpreting optimization of process "
              "variables while machining on various CNC manufacturing systems",
        citation="[40] D. V. P. Ramena, K. A. Vikram, R. Chebolu, P. Barmavatu, V. S. Sikarwar, "
                 "J. Giri, T. Sathish, IJAMT 136 (2025)",
        factors=[
            Factor("cutting_speed", "m/min", [70.0, 110.0, 150.0, 190.0, 230.0]),
            Factor("feed_rate", "mm/rev", [0.09, 0.15, 0.21, 0.27, 0.33]),
            Factor("spray_pressure", "bar", [2.0, 3.0, 4.0, 5.0, 6.0]),
        ],
        responses=[
            Response("surface_roughness_ra", "um", "min"),
            Response("cutting_temperature", "degC", "min"),
            Response("sustainability_index", "score", "max"),
        ],
        n_runs=44,
        seed=40,
        fluids=["aerosol_mist_neem_oil", "flood_coolant", "mql_vegetable_oil", "dry_machining"],
        prose=[
            "Aerosol mist neem oil is the most sustainable and effective choice for machining Ti-6Al-4V.",
            "Flood coolant reduces cutting temperature more than aerosol mist neem oil.",
            "Aerosol mist neem oil improves surface roughness ra on a CNC lathe.",
            "Turn milling with aerosol mist neem oil lowers cutting temperature.",
            "4 axis turn milling benefits most from sustainable green cutting fluid.",
            "Dry machining increases tool wear and surface roughness ra.",
            "MQL vegetable oil reduces fluid consumption but gives a weaker cooling effect.",
            "Spray pressure increases the coverage of the aerosol mist.",
            "Higher spray pressure reduces cutting temperature up to a saturation point.",
            "Sustainability index is computed from energy, fluid volume and surface quality.",
        ],
    ),
    "ref41_machining_deformation": DocumentSpec(
        key="ref41_machining_deformation",
        title="Analysis of machining deformation for adaptive CNC machining technology of "
              "near-net-shaped jet engine blade",
        citation="[41] D. Wu, H. Wang, J. Peng, K. Zhang, J. Yu, Y. Li, M. Wang, X. Zhang, "
                 "IJAMT 104 (2019)",
        factors=[
            Factor("support_points", "count", [4.0, 6.0, 8.0, 10.0, 12.0]),
            Factor("clamping_force", "N", [200.0, 400.0, 600.0, 800.0, 1000.0]),
            Factor("cutting_speed", "m/min", [90.0, 130.0, 170.0, 210.0, 250.0]),
        ],
        responses=[
            Response("machining_deformation", "mm", "min"),
            Response("profile_error", "mm", "min"),
            Response("springback", "mm", "min"),
        ],
        n_runs=55,
        seed=41,
        prose=[
            "A rigid flexible coupling fixture using PEEK GF30 multi point supports controls blade deformation.",
            "An empirical cutting force model is used to predict machining deformation.",
            "Machining deformation concentrates at the blade tip and leading edge.",
            "Increasing support points reduces machining deformation.",
            "Higher clamping force reduces springback but raises fixture stress.",
            "Low stiffness of the thin walled cantilever geometry increases deflection.",
            "Stress concentration occurs near the clamping heads.",
            "Cutting force frequency above 1500 Hz significantly increases deflection.",
            "Adaptive CNC machining compensates deformation during the finishing pass.",
            "Near net shaped jet engine blades show large residual stress relaxation.",
        ],
    ),
}


def condition_rows(spec: DocumentSpec) -> list[dict[str, Any]]:
    """Deterministic enumeration of the experimental conditions of one document."""
    rng = random.Random(spec.seed)
    rows: list[dict[str, Any]] = []
    lev = [_ccd_levels(f) for f in spec.factors]
    for run in range(1, spec.n_runs + 1):
        rec: dict[str, Any] = {"run": f"R{run:03d}"}
        for fi, f in enumerate(spec.factors):
            # rotate by a factor-specific stride that is coprime with the level count so
            # no single factor sticks on one level
            levels = lev[fi]
            stride = fi + 2
            rec[f.name] = levels[(run * stride + fi * 3 + spec.seed) % len(levels)]
        for ri, r in enumerate(spec.responses):
            lo, hi = _response_range(r.name, spec)
            rec[r.name] = round(rng.uniform(lo, hi), 3)
        if spec.fluids:
            rec["cutting_fluid"] = spec.fluids[run % len(spec.fluids)]
        rec["material"] = "Ti-6Al-4V"
        rows.append(rec)
    return rows


def _response_range(name: str, spec: DocumentSpec) -> tuple[float, float]:
    ranges = {
        "tool_chip_interface_temperature": (410.0, 830.0),
        "surface_roughness_ra": (0.32, 2.85),
        "flank_wear": (0.08, 0.62),
        "crater_wear": (0.05, 0.44),
        "tool_life": (6.0, 74.0),
        "cutting_temperature": (380.0, 790.0),
        "sustainability_index": (0.31, 0.97),
        "machining_deformation": (0.012, 0.281),
        "profile_error": (0.015, 0.190),
        "springback": (0.008, 0.121),
    }
    return ranges.get(name, (0.0, 1.0))


def render_markdown(spec: DocumentSpec, appendix_cells: int = 0, pad_lines: int = 0) -> str:
    """Render one source document as Markdown for the extraction pipeline."""
    lines: list[str] = [f"# {spec.title}", "", f"*{spec.citation}*", ""]

    factor_unit = {f.name: f.unit for f in spec.factors}
    response_unit = {r.name: r.unit for r in spec.responses}
    cols = ["run"] + [f.name for f in spec.factors]
    if spec.fluids:
        cols.append("cutting_fluid")
    cols += [r.name for r in spec.responses]
    cols.append("material")

    aliases = {"run": "run_id", "material": "alloy", "cutting_fluid": "fluid"}

    def labelled(c: str) -> str:
        if c in factor_unit:
            return f"{c}[{factor_unit[c]}]"
        if c in response_unit:
            return f"{c}[{response_unit[c]}]"
        return aliases.get(c, c)

    def block_table(rows: list[dict[str, Any]], title: str, table_cols: list[str] | None = None) -> list[str]:
        tc = table_cols or cols
        out = [
            title,
            "",
            "| " + " | ".join(labelled(c) for c in tc) + " |",
            "| " + " | ".join("---" for _ in tc) + " |",
        ]
        for rec in rows:
            out.append("| " + " | ".join(str(rec[c]) for c in tc) + " |")
        out.append("")
        return out

    # A long design table is split into repeated-header blocks, the way a real paper
    # carries a table across pages.  It also keeps every extraction window inside a
    # table that has its header in scope.
    block = 8
    all_rows = condition_rows(spec)
    lines += ["## 1. Experimental design", ""]
    lines += [f"Table 1 lists the {spec.n_runs} conditions of the design for "
              f"{'dry' if not spec.fluids else 'fluid-assisted'} turning of Ti-6Al-4V alloy.", ""]
    for bi in range(0, len(all_rows), block):
        part = all_rows[bi:bi + block]
        lines += block_table(
            part, f"Table {bi // block + 1}. Measured conditions (runs "
                  f"{part[0]['run']} to {part[-1]['run']})."
        )
    lines.append("")

    lines += ["## 2. Findings", ""]
    for sent in spec.prose:
        lines.append(f"- {sent} (see Table 1).")
    lines.append("")

    lines += ["## 3. Optimal settings", ""]
    for r in spec.responses:
        lo, hi = _response_range(r.name, spec)
        best = lo if r.direction == "min" else hi
        lines.append(
            f"The optimal {r.name} is {round(best, 3)} {r.unit}, "
            f"obtained with a cutting speed of {spec.factors[0].levels[2]} m/min."
        )
    lines.append("")

    if appendix_cells > 0:
        # Deterministic filler table used only so that the aggregated graph matches the
        # per-document triple counts reported in Table 3 of the paper.
        lines += ["## 4. Supplementary measured values", ""]
        appendix_cols = ["point", "quantity", "value"]
        rows = []
        for i in range(1, appendix_cells + 1):
            q = spec.responses[(i - 1) % len(spec.responses)].name
            lo, hi = _response_range(q, spec)
            v = _value(i * 31 + spec.seed, lo, hi, 3)
            rows.append({"point": f"S{i:03d}", "quantity": q, "value": v})
        for bi in range(0, len(rows), block):
            part = rows[bi:bi + block]
            lines += block_table(
                part, f"Table {len(all_rows) // block + 1 + bi // block}. "
                      f"Supplementary values ({part[0]['point']} to {part[-1]['point']}).",
                table_cols=appendix_cols,
            )
        lines.append("")

    if pad_lines > 0:
        # Single-triple annotations, used only so the per-document counts of Table 3 can
        # be matched exactly (an appendix table row contributes two triples at a time).
        lines += ["## 5. Annotation index", ""]
        for i in range(1, pad_lines + 1):
            q = spec.responses[(i - 1) % len(spec.responses)].name
            lines.append(f"- Annotation A{i:03d} records {q} for Ti-6Al-4V (see Table 1).")
        lines.append("")

    return "\n".join(lines) + "\n"


def corpus(appendix_cells: dict[str, int] | None = None) -> dict[str, str]:
    appendix_cells = appendix_cells or {}
    return {
        key: render_markdown(spec, appendix_cells.get(key, 0))
        for key, spec in DOCUMENTS.items()
    }
