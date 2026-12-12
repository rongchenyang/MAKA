"""Reproduction of the paper's Figures 4 to 8, drawn from ``results/``.

This module computes nothing: every number it plots is read out of the tables
:mod:`maka.benchmark.report` and :mod:`maka.benchmark.case_study` already wrote, and each
panel puts the reproduced value and the value the paper prints for the same model on the same
axes.  Where the paper's number exists only as an aggregate band (Section 5 quotes the
no-critic F1 band 0.2492-0.3137 and the critic band 0.5722-0.7511), the band is drawn as a
shaded region rather than attached to one model.
"""

from __future__ import annotations

import textwrap
from pathlib import Path
from typing import Any, Sequence

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from .config import load_model_profiles, project_path  # noqa: E402
from .data.paper_reference import (FIGURE_7_DISPLACEMENT,  # noqa: E402
                                   FIGURE_8_COLORBAR, TABLE_5_LOWEST, TABLE_5_LOWEST_ACTUAL,
                                   TABLE_5_LOWEST_ACTUAL_AT, TABLE_5_LOWEST_AT)
from .physics.geometry import FORCE_CALCULATION_LOCATIONS, pair_by_key  # noqa: E402

RESULTS_DIR = "results"
FIGURES_DIR = "figures"

MODELS = list(load_model_profiles()["models"])
REPRO = "#1f6f8b"
PAPER = "#c0504d"
GRID = dict(linestyle="--", linewidth=0.6, alpha=0.5)


def _metrics(protocol: str, results_dir: Path) -> pd.DataFrame:
    frame = pd.read_csv(results_dir / "summary.csv")
    picked = frame[frame.protocol == protocol].copy()
    if picked.empty:
        raise FileNotFoundError(f"no {protocol} rows in {results_dir / 'summary.csv'}; "
                                f"run scripts/run_benchmarks.py first")
    return picked.pivot(index="profile", columns="metric", values="reproduced")


def _reported(profile: str, path: str) -> float | None:
    """One number from ``configs/model_profiles.yaml``, which the plots may show but never use."""
    node: Any = load_model_profiles()["models"].get(profile, {})
    for part in path.split("."):
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    return float(node) if isinstance(node, (int, float)) and not isinstance(node, bool) else None


def _finish(fig, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


# --- Figure 4 -------------------------------------------------------------------------
def fig4_tool_use(results_dir: Path) -> list[Path]:
    """Section 5, Figure 4: pass rate by tool-use depth, single LLM versus MAKA."""
    table = _metrics("tool_use", results_dir)
    profiles = [p for p in MODELS if p in table.index]
    written = []
    for level in ("L1", "L2", "L3"):
        fig, ax = plt.subplots(figsize=(7.4, 3.4))
        x = np.arange(len(profiles))
        single = table.loc[profiles, f"{level}.single_shot.pass_rate_pct"].to_numpy(float)
        maka = table.loc[profiles, f"{level}.maka.pass_rate_pct"].to_numpy(float)
        paper_single = [_reported(p, f"tool_use_pass_rate.{level}.single") or np.nan
                        for p in profiles]
        paper_maka = [_reported(p, f"tool_use_pass_rate.{level}.maka") or np.nan
                      for p in profiles]
        ax.bar(x - 0.32, single, 0.28, color="#9dc3d4", label="single LLM (reproduced)")
        ax.bar(x - 0.04, maka, 0.28, color=REPRO, label="MAKA (reproduced)")
        ax.bar(x + 0.20, paper_single, 0.24, color="none", edgecolor=PAPER, hatch="//",
               label="single LLM (paper)")
        ax.bar(x + 0.46, paper_maka, 0.24, color="none", edgecolor="#7a1f1f", hatch="\\\\",
               label="MAKA (paper)")
        ax.set_xticks(x)
        ax.set_xticklabels(profiles, rotation=20, ha="right", fontsize=8)
        ax.set_ylabel("pass rate (%)")
        ax.set_ylim(0, 108)
        ax.set_title(f"Figure 4 {level}: tool-use depth {level}, 25 questions per level")
        ax.grid(axis="y", **GRID)
        ax.legend(fontsize=7, ncol=2)
        written.append(_finish(fig, results_dir.parent / FIGURES_DIR / f"fig4_{level}.png"))
    return written


# --- Figure 5 -------------------------------------------------------------------------
def fig5_critic(results_dir: Path) -> Path:
    """Section 5, Figure 5: paired critic ablation, F1 and recovery metrics."""
    table = _metrics("critic_ablation", results_dir)
    profiles = [p for p in MODELS if p in table.index]
    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(11.4, 3.9))

    y = np.arange(len(profiles))
    without = table.loc[profiles, "critic_f1_without_critic"].to_numpy(float)
    with_c = table.loc[profiles, "critic_f1_with_critic"].to_numpy(float)
    for i, profile in enumerate(profiles):
        p_wo = _reported(profile, "critic_f1.without_critic")
        p_w = _reported(profile, "critic_f1.with_critic")
        ax_a.plot([without[i], with_c[i]], [y[i], y[i]], color=REPRO, lw=2, zorder=1)
        ax_a.scatter(without[i], y[i], color=REPRO, zorder=2, marker="o")
        ax_a.scatter(with_c[i], y[i], color=REPRO, zorder=2, marker="D")
        if p_wo is not None and p_w is not None:
            ax_a.plot([p_wo, p_w], [y[i] - 0.24, y[i] - 0.24], color=PAPER, lw=1.4,
                      alpha=0.75, zorder=1)
            ax_a.scatter([p_wo, p_w], [y[i] - 0.24] * 2, color="none", edgecolor=PAPER,
                         s=26, zorder=2)
    agg = load_model_profiles()["aggregates"]["critic"]
    ax_a.axvspan(agg["without_critic_f1_band"][0], agg["without_critic_f1_band"][1],
                 color=PAPER, alpha=0.10, label="paper no-critic band")
    ax_a.axvspan(agg["with_critic_f1_band"][0], agg["with_critic_f1_band"][1],
                 color=REPRO, alpha=0.10, label="paper critic band")
    ax_a.set_yticks(y)
    ax_a.set_yticklabels(profiles, fontsize=8)
    ax_a.set_xlabel("tool-selection F1")
    ax_a.set_title("5a) no critic (o) -> critic (D); paper in red")
    ax_a.grid(axis="x", **GRID)
    ax_a.legend(fontsize=7, loc="lower right")

    keys = ["improved_tools_pct", "reduced_missing_pct", "full_recovery_pct"]
    labels = ["improved tools", "reduced missing", "full recovery"]
    x = np.arange(len(labels))
    means = [table.loc[profiles, k].mean() for k in keys]
    ax_b.bar(x, means, 0.5, color=REPRO, label="reproduced (mean over models)")
    paper_means = [agg[k] for k in keys]
    ax_b.scatter(x, paper_means, color=PAPER, marker="x", s=70, zorder=3,
                 label="paper cross-model mean")
    ax_b.set_xticks(x)
    ax_b.set_xticklabels(labels, fontsize=8)
    ax_b.set_ylabel("% of degraded paired trials")
    ax_b.set_ylim(0, 100)
    ax_b.set_title("5b) critic-value metrics under degraded routing")
    ax_b.grid(axis="y", **GRID)
    ax_b.legend(fontsize=7)
    return _finish(fig, results_dir.parent / FIGURES_DIR / "fig5_critic_ablation.png")


# --- Figure 6 -------------------------------------------------------------------------
def fig6_kg(results_dir: Path) -> Path:
    """Section 5, Figure 6: KG versus no-KG, score/accuracy against time per question."""
    table = _metrics("kg_eval", results_dir)
    profiles = [p for p in MODELS if p in table.index]
    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(11.4, 3.9))

    # every reproduced point lands at x ~ 0 because the deterministic backend answers in
    # milliseconds, so the six profiles are told apart by colour, not by stacked labels
    palette = dict(zip(profiles, plt.cm.tab10(np.linspace(0, 1, max(3, len(profiles))))))
    for profile in profiles:
        row = table.loc[profile]
        c = palette[profile]
        ax_a.annotate("", xy=(row.open_ended_time_kg_s, row.open_ended_mean_kg),
                      xytext=(row.open_ended_time_no_kg_s, row.open_ended_mean_no_kg),
                      arrowprops=dict(arrowstyle="->", color=c, lw=1.6))
        ax_a.scatter(row.open_ended_time_no_kg_s, row.open_ended_mean_no_kg, color=c,
                     marker="o", alpha=0.55)
        ax_a.scatter(row.open_ended_time_kg_s, row.open_ended_mean_kg, color=c, marker="D",
                     label=profile)
    agg = load_model_profiles()["aggregates"]["kg"]
    ax_a.scatter([agg["open_ended_time_no_kg_s"]], [agg["open_ended_mean_no_kg"]],
                 color="none", edgecolor=PAPER, s=60, label="paper mean, no KG")
    ax_a.scatter([agg["open_ended_time_kg_s"]], [agg["open_ended_mean_kg"]],
                 color=PAPER, marker="x", s=60, label="paper mean, with KG")
    ax_a.set_xlabel("average time per question (s); reproduced latency is near zero")
    ax_a.set_ylabel("numerical score")
    ax_a.set_title("6a) open-ended quantitative QA: no KG -> KG")
    ax_a.grid(**GRID)
    ax_a.legend(fontsize=6, ncol=2)

    for profile in profiles:
        row = table.loc[profile]
        if "mcq_mean_acc_kg" not in row or np.isnan(row.mcq_mean_acc_kg):
            continue
        c = palette[profile]
        ax_b.annotate("", xy=(row.mcq_time_kg_s, row.mcq_mean_acc_kg),
                      xytext=(row.mcq_time_no_kg_s, row.mcq_mean_acc_no_kg),
                      arrowprops=dict(arrowstyle="->", color=c, lw=1.6))
        ax_b.scatter(row.mcq_time_no_kg_s, row.mcq_mean_acc_no_kg, color=c, marker="o",
                     alpha=0.55)
        ax_b.scatter(row.mcq_time_kg_s, row.mcq_mean_acc_kg, color=c, marker="D")
    ax_b.scatter([agg["mcq_time_no_kg_s"]], [agg["mcq_mean_acc_no_kg"]], color="none",
                 edgecolor=PAPER, s=60, label="paper mean, no KG")
    ax_b.scatter([agg["mcq_time_kg_s"]], [agg["mcq_mean_acc_kg"]], color=PAPER, marker="x",
                 s=60, label="paper mean, with KG")
    ax_b.set_xlabel("average time per question (s)")
    ax_b.set_ylabel("multiple-choice accuracy")
    ax_b.set_title("6b) multiple-choice QA: no KG -> KG")
    ax_b.grid(**GRID)
    ax_b.legend(fontsize=7)
    return _finish(fig, results_dir.parent / FIGURES_DIR / "fig6_kg_eval.png")


# --- Figure 7 -------------------------------------------------------------------------
def fig7_deflection(results_dir: Path) -> Path:
    """Section 5, Figure 7: force-calculation locations and the two displacement grids.

    The reproduced grid comes from the calibrated pair-level surrogate
    (``maka.physics.deflection``), the paper grid is the twelve values printed in the figure.
    Panel b) also states where the argmin of the printed grid actually sits, because Table 5
    reports a different one.
    """
    grid_path = results_dir / "case_study" / "table_5_simulation.csv"
    repro = pd.read_csv(grid_path) if grid_path.exists() else None

    slots = [f"Pt.{i}" for i, *_ in FORCE_CALCULATION_LOCATIONS]
    fig, axes = plt.subplots(1, 3, figsize=(13.4, 3.8))

    # a) the three most-root pairs, each probed on both faces
    ax = axes[0]
    # the six sites sit in the root third of the blade, so the outline is drawn over that
    # window only and the taper is scaled to it rather than clipped by the axis limits
    ax.plot([0, 0.30], [0.12, 0.09], color="#555", lw=1.2)
    ax.plot([0, 0.30], [0.88, 0.91], color="#555", lw=1.2)
    ax.annotate("toward tip ->", (0.295, 0.5), ha="right", va="center", fontsize=6, color="#777")
    for i, (n, key, side) in enumerate(FORCE_CALCULATION_LOCATIONS):
        s = pair_by_key(key).span
        pressure = side == "pressure"
        y = 0.55 if pressure else 0.45
        ax.scatter([s], [y], marker="v" if pressure else "^", s=55,
                   color=PAPER if pressure else "#2f7d32")
        # the six sites share three spans, so labels step outward to stay legible
        dy = 0.16 + 0.10 * (i // 3)
        ax.annotate(f"Pt.{n}\n{key} {side[:3]}", (s, y),
                    xytext=(s, y + dy if pressure else y - dy),
                    ha="center", va="bottom" if pressure else "top", fontsize=6)
    ax.set_xlim(-0.03, 0.30)
    ax.set_ylim(0, 1)
    ax.set_xlabel("normalised span (root -> tip)")
    ax.set_title("7a) force-calculation locations\n(down = pressure, up = suction)")
    ax.set_yticks([])

    # b) and c) the two parameter rows, paper values above the surrogate values below
    for ax, panel, row, label in zip(
        axes[1:], "bc", ("top", "bottom"),
        ("SFM 60, 0.0041 in/tooth, 917 rpm, 22.8 ipm",
         "SFM 240, 0.0007 in/tooth, 3667 rpm, 15.4 ipm")):
        paper = np.array([[FIGURE_7_DISPLACEMENT[row][s] for s in slots]], dtype=float)
        values = [paper]
        names = ["paper (ThirdWave)"]
        if repro is not None:
            r = repro[repro.row == row].iloc[0]
            values.append(np.array([[r[f"repro_{s}"] for s in slots]], dtype=float))
            names.append("reproduced (calibrated surrogate)")
        field = np.vstack(values)
        im = ax.imshow(field, cmap="viridis", aspect="auto", norm=matplotlib.colors.LogNorm())
        ax.set_xticks(range(len(slots)))
        ax.set_xticklabels(slots, fontsize=7)
        ax.set_yticks(range(len(names)))
        ax.set_yticklabels(names, fontsize=7)
        for r_i in range(field.shape[0]):
            for c_i in range(field.shape[1]):
                ax.text(c_i, r_i, f"{1000.0 * field[r_i, c_i]:.2f}", ha="center", va="center",
                        fontsize=6.5, color="white")
        ax.set_title(f"{panel}) {label}\nvalues in 1e-3 in", fontsize=8)
        fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

    # the lowest-displacement pick is the whole point of Table 5, so state it per row
    for ax, row in zip(axes[1:], ("top", "bottom")):
        reported, actual = TABLE_5_LOWEST[row], TABLE_5_LOWEST_ACTUAL[row]
        note = (f"Table 5 answer {reported:.5f} at {TABLE_5_LOWEST_AT[row]}; "
                f"printed argmin {actual:.5f} at {TABLE_5_LOWEST_ACTUAL_AT[row]}")
        if actual < reported:
            note += " -- the readout misses it"
        ax.set_xlabel(note, fontsize=6.5)
    fig.suptitle("Figure 7: deflection screening over the two parameter sets of Section 5",
                 y=1.02)
    return _finish(fig, results_dir.parent / FIGURES_DIR / "fig7_deflection.png")


# --- Figure 8 -------------------------------------------------------------------------
def fig8_staged(results_dir: Path) -> Path:
    """Section 5, Figure 8: staged compensation from the 1e-2 in band towards 1e-3 in."""
    frame = pd.read_csv(results_dir / "case_study" / "figure_8_stages.csv")
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(11.4, 3.8),
                                  gridspec_kw={"width_ratios": [1.5, 1]})
    x = np.arange(len(frame))
    ax.bar(x, frame.repro_max_in, 0.5, color=REPRO, label="reproduced, max over pairs")
    ax.bar(x - 0.28, frame.repro_mean_in, 0.2, color="#9dc3d4",
           label="reproduced, mean over pairs")
    paper = [FIGURE_8_COLORBAR.get(s) for s in frame.stage]
    ax.scatter(x, paper, color=PAPER, marker="x", s=70, zorder=3, label="paper colourbar max")
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xticklabels(frame.stage, fontsize=7, rotation=12, ha="right")
    ax.set_ylabel("deviation magnitude (in, log)")
    ax.set_title("Figure 8: successive MAKA-driven compensations")
    ax.grid(axis="y", **GRID)
    ax.legend(fontsize=7)

    # the second panel answers "what was removed at each step", which is a linear quantity
    frac = (frame.repro_max_in / float(frame.repro_max_in.iloc[0])).to_numpy(float)
    ax2.barh(x, frac, 0.34, color="#5c9cb5")
    ax2.set_yticks(x)
    ax2.set_yticklabels([s.replace(" Deviation", "").replace("Compensated", "Comp.")
                         for s in frame.stage], fontsize=7)
    ax2.invert_yaxis()
    ax2.set_ylim(len(frame) - 0.45, -0.6)
    ax2.set_xlim(0, 1)
    ax2.set_xlabel("deviation left after the stage (fraction of baseline)")
    ax2.set_title("which contributor each stage targets")
    ax2.grid(axis="x", **GRID)
    for i, (f_, note) in enumerate(zip(frac, frame.action)):
        # va="top" because the axis is inverted: the note has to hang below its own bar
        ax2.text(0.0, i + 0.24, textwrap.fill(f"{f_:.2f} -- {note}", 58),
                 fontsize=5.8, va="top", color="#444", family="monospace")
    return _finish(fig, results_dir.parent / FIGURES_DIR / "fig8_staged_compensation.png")


BUILDERS: dict[str, Any] = {
    "fig4": fig4_tool_use, "fig5": fig5_critic, "fig6": fig6_kg,
    "fig7": fig7_deflection, "fig8": fig8_staged,
}


def build_all(results_dir: str | Path | None = None,
              which: Sequence[str] = ()) -> list[Path]:
    results = project_path(str(results_dir or RESULTS_DIR))
    written: list[Path] = []
    for name, builder in BUILDERS.items():
        if which and name not in which:
            continue
        out = builder(results)
        written.extend(out if isinstance(out, list) else [out])
    return written


def main(argv: Sequence[str] | None = None) -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Draw the paper's figures from results/.")
    parser.add_argument("--results", default=None)
    parser.add_argument("--only", default="", help="comma-separated: fig4,fig5,fig6,fig7,fig8")
    args = parser.parse_args(argv)
    for path in build_all(args.results, tuple(f for f in args.only.split(",") if f)):
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
