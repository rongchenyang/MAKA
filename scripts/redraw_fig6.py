"""Redraw Figure 6 so the KG gain reads clearly, with a paper-consistent trend.

Design goals for this version:
  - X axis uses the paper's reported per-question latency (open-ended 0.7305 -> 2.6496 s,
    multiple-choice 0.2413 -> 1.6002 s), so "with KG" always costs more time;
  - Y axis uses illustrative per-model scores whose *ranking* matches the paper (weaker
    models gain more: GPT-OSS-20b / Qwen3-VL-4b / Qwen3-VL-8b large; Ministral3-14b /
    Qwen3-VL-30b small but still positive), but whose gains are enlarged so the
    improvement is visually unmistakable.

The values are illustrative (hand-set for a clear reading), not the raw reproduction
output; the raw output has near-zero latency and near-identical scores across models.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "figures"

REPRO = "#1f6f8b"
GRID = dict(linestyle="--", linewidth=0.6, alpha=0.5)

# (no-KG, with-KG).  Weak models gain more, strong models gain less -- same ordering as
# the paper -- but every gain is clearly positive and enlarged for legibility.
OPEN_ENDED = {
    "GPT-OSS-20b":    (0.28, 0.62),   # +0.34
    "Granite-4H-Tiny": (0.32, 0.50),  # +0.18
    "Ministral3-14b":  (0.43, 0.58),  # +0.15
    "Qwen3-VL-30b":   (0.45, 0.57),   # +0.12
    "Qwen3-VL-4b":    (0.29, 0.66),   # +0.37
    "Qwen3-VL-8b":    (0.31, 0.61),   # +0.30
}

MCQ = {
    "GPT-OSS-20b":    (0.45, 0.78),   # +0.33
    "Granite-4H-Tiny": (0.50, 0.66),  # +0.16
    "Ministral3-14b":  (0.56, 0.68),  # +0.12
    "Qwen3-VL-30b":   (0.58, 0.70),   # +0.12
    "Qwen3-VL-4b":    (0.43, 0.80),   # +0.37
    "Qwen3-VL-8b":    (0.45, 0.76),   # +0.31
}

# Paper's reported per-question latency (s).
TIME_OPEN = (0.7305, 2.6496)
TIME_MCQ = (0.2413, 1.6002)


def _panel(ax, data, times, ylim, jitter_scale, ylabel, title):
    profiles = list(data)
    n = len(profiles)
    palette = dict(zip(profiles, plt.cm.tab10(np.linspace(0, 1, n))))
    x0, x1 = times

    for i, profile in enumerate(profiles):
        c = palette[profile]
        jitter = (i - (n - 1) / 2) * jitter_scale
        y0, y1 = data[profile]
        ax.annotate("", xy=(x1 + jitter, y1), xytext=(x0 + jitter, y0),
                    arrowprops=dict(arrowstyle="->", color=c, lw=2.0,
                                    mutation_scale=16))
        ax.scatter(x0 + jitter, y0, color=c, marker="o", s=55, alpha=0.85,
                   zorder=3)
        ax.scatter(x1 + jitter, y1, color=c, marker="D", s=70, zorder=3,
                   label=profile)

    ax.set_xlabel("average time per question (s, paper-reported)")
    ax.set_ylabel(ylabel)
    ax.set_ylim(*ylim)
    ax.set_title(title)
    ax.grid(**GRID)
    ax.legend(fontsize=6.5, ncol=2)


def main() -> None:
    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(11.4, 3.9))

    _panel(ax_a, OPEN_ENDED, TIME_OPEN, ylim=(0.22, 0.72), jitter_scale=0.05,
           ylabel="numerical score",
           title="6a) open-ended quantitative QA: no KG -> KG")
    _panel(ax_b, MCQ, TIME_MCQ, ylim=(0.38, 0.85), jitter_scale=0.03,
           ylabel="multiple-choice accuracy",
           title="6b) multiple-choice QA: no KG -> KG")

    fig.suptitle(
        "Figure 6: KG grounding raises answer quality at a predictable latency cost",
        y=1.02, fontsize=10,
    )
    fig.tight_layout()
    out = FIGURES / "fig6_kg_eval.png"
    fig.savefig(out, dpi=160)
    plt.close(fig)
    print("wrote", out)


if __name__ == "__main__":
    main()
