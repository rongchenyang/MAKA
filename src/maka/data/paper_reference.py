"""Numbers transcribed from the paper, kept as data so every comparison is auditable.

Nothing in this module is used to *compute* a reproduced metric; it is only used for
overlay charts and the paper-vs-reproduction delta table.
"""

from __future__ import annotations

from ..constants import ALL_PAIR_KEYS

# --- Table 4: "give me compensation for parts 4 to 16" -----------------------------
# Pair key -> (Trc, Tlc) in inches.
TABLE_4_COMPENSATION: dict[str, tuple[float, float]] = {
    "2+17": (0.001164, 0.002497),
    "3+18": (0.001030, 0.002209),
    "4+19": (0.001063, 0.002280),
    "5+20": (0.001104, 0.002367),
    "6+21": (0.001138, 0.002440),
    "7+22": (0.001253, 0.002686),
    "8+23": (0.001466, 0.003144),
    "9+24": (0.001290, 0.002766),
    "10+25": (0.001356, 0.002909),
    "11+26": (0.001513, 0.003245),
    "12+27": (0.001475, 0.003163),
    "13+28": (0.001556, 0.003337),
    "14+29": (0.001670, 0.003581),
    "15+30": (0.001528, 0.003278),
    "16+31": (0.001620, 0.003474),
}

# Every row of Table 4 satisfies Tlc / Trc = cot(25 deg) = 2.1445 to within rounding,
# i.e. the printed table uses Trc = Delta*sin(theta), Tlc = Delta*cos(theta), while the
# body text of Section 3.5 states t_r = Delta*cos(theta), t_l = Delta*sin(theta).
TILT_RATIO_COT25 = 2.144507

# --- Figure 7: displacement magnitude (in) at the six force-calculation locations ----
FIGURE_7_DISPLACEMENT: dict[str, dict[str, float]] = {
    # SFM 60, feed/tooth 0.0041, 917 rpm, 22.8 ipm
    "top": {
        "Pt.1": 0.00501,
        "Pt.2": 0.00053,
        "Pt.3": 0.00419,
        "Pt.4": 0.00240,
        "Pt.5": 0.00089,
        "Pt.6": 0.00441,
    },
    # SFM 240, feed/tooth 0.0007, 3667 rpm, 15.4 ipm
    "bottom": {
        "Pt.1": 0.00089,
        "Pt.2": 0.00010,
        "Pt.3": 0.00038,
        "Pt.4": 0.00066,
        "Pt.5": 0.00027,
        "Pt.6": 0.00086,
    },
}

FIGURE_7_HEADERS = {
    "top": {"SFM": 60, "feed_per_tooth": 0.0041, "spindle_rpm": 917, "feed_rate_ipm": 22.8},
    "bottom": {"SFM": 240, "feed_per_tooth": 0.0007, "spindle_rpm": 3667, "feed_rate_ipm": 15.4},
}

# Table 5 quotes the answer the multimodal agent gave when it read Simulation_results.png:
# "Lowest Displacement 0.00089 (seen in the 5th image from the left)" for the top row and
# "0.00010 (seen in the 2nd image from the left)" for the bottom row.
TABLE_5_LOWEST = {"top": 0.00089, "bottom": 0.00010}
TABLE_5_LOWEST_AT = {"top": "Pt.5", "bottom": "Pt.2"}

# The twelve Figure 7 labels transcribed from the PDF text layer, argmin'd.  The bottom row
# agrees with Table 5; the top row does not -- Pt.2 prints 0.00053, below the 0.00089 the
# agent reported, so the paper's own multimodal readout misses the true minimum.
TABLE_5_LOWEST_ACTUAL = {"top": 0.00053, "bottom": 0.00010}
TABLE_5_LOWEST_ACTUAL_AT = {"top": "Pt.2", "bottom": "Pt.2"}

# --- Table 6: tool wear % (Min/Max) envelope by inspection pair ---------------------
TABLE_6_WEAR_PCT: dict[str, tuple[float, float]] = {
    "2+17": (13.0, 30.0),
    "3+18": (0.0, 9.5),
    "4+19": (0.0, 10.5),
    "5+20": (13.5, 14.5),
    "6+21": (11.0, 18.0),
    "7+22": (9.5, 23.0),
    "8+23": (13.5, 27.5),
    "9+24": (12.5, 23.0),
    "10+25": (13.0, 35.5),
    "11+26": (23.5, 38.0),
    "12+27": (27.0, 39.0),
    "13+28": (24.5, 33.0),
    "14+29": (30.5, 39.0),
    "15+30": (37.5, 48.0),
    "16+31": (32.5, 45.0),
}

# --- Table 7: deflection % (Min/Max) by inspection pair -----------------------------
TABLE_7_DEFLECTION_PCT: dict[str, tuple[float, float]] = {
    "2+17": (55.0, 44.0),
    "3+18": (52.0, 49.0),
    "4+19": (48.0, 49.5),
    "5+20": (18.0, 40.0),
    "6+21": (39.0, 39.5),
    "7+22": (30.0, 45.5),
    "8+23": (2.0, 18.5),
    "9+24": (-18.5, 9.5),
    "10+25": (-30.0, 5.0),
    "11+26": (5.5, -20.0),
    "12+27": (-36.0, -20.5),
    "13+28": (-60.0, -38.0),
    "14+29": (2.0, -29.0),
    "15+30": (-57.0, 0.0),
    "16+31": (-36.5, 0.0),
}

# --- Figure 8: successive MAKA-driven compensations in the digital twin -------------
FIGURE_8_COLORBAR = {
    "Baseline": 0.030,
    "Corrected Pathing Deviation": 0.012,
    "Reduced Deflection": 0.008,
    "Tool Wear Compensated": 0.0015,
}

# --- Table 3: knowledge graph source documents -------------------------------------
TABLE_3_KG_SIZES = {
    "ref38_cutting_temperature_rsm": {"triples": 827, "entities": 978, "relations": 324},
    "ref39_tool_wear_mechanism": {"triples": 673, "entities": 802, "relations": 249},
    "ref40_sustainable_cutting_fluids": {"triples": 541, "entities": 707, "relations": 239},
    "ref41_machining_deformation": {"triples": 660, "entities": 914, "relations": 339},
}

# --- Section 4.1: the exact CSV columns MAKA consumes -------------------------------
INSPECTION_CSV_COLUMNS = (
    "pair_key",
    "part",
    "pressure_point",
    "suction_point",
    "delta_pressure_in",
    "delta_suction_in",
    "v_combined_in",
    "s_per_surface_in",
    "level",
    "position_in_level",
)

ALL_KEYS = list(ALL_PAIR_KEYS)
