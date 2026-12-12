"""Run the Section 4.4 benchmarks and write the reproduction's result tables.

    python scripts/run_benchmarks.py --quick                 # smoke run, seconds
    python scripts/run_benchmarks.py                          # the full 75 x 3 + 450 trials
    python scripts/run_benchmarks.py --profiles GPT-OSS-20b,Qwen3-VL-8b --seed 7

Writes ``results/`` (see src/maka/benchmark/report.py): a reproduced-vs-reported summary
table, one JSON of full trial records per protocol per model, the per-level tables as CSV,
the mechanism calibration with its out-of-sample L3 residual, and a run report.

Track A (a live LM Studio server) is selected through ``configs/default.yaml``'s ``llm``
section or ``MAKA_LLM_BACKEND=openai_compat``; the deterministic track is the default so the
numbers regenerate without a GPU.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from maka.benchmark.report import main                       # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:] or None))
