"""Replay the Section 5 end-to-end case study: four CLI transcripts, Tables 4 to 7 and Figure 8.

    python scripts/run_case_study.py
    python scripts/run_case_study.py --profile Qwen3-VL-8b --no-kg

Writes ``results/case_study/``: ``table_4_compensation.csv``, ``table_5_simulation.csv``,
``table_6_wear_envelope.csv``, ``table_7_deflection.csv``, ``figure_8_stages.csv``,
``loop_transcripts.csv`` and ``case_study.json``.  Every loop runs through the real
orchestrator, so the provenance references are the ones the agents actually produced.
Run ``scripts/run_benchmarks.py`` first if the figures need these tables.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from maka.benchmark.case_study import main                     # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:] or None))
