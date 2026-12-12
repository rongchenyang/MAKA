"""Draw the paper's Figures 4 to 8 from the tables already written to ``results/``.

    python scripts/make_figures.py                     # all seven PNGs
    python scripts/make_figures.py --only fig7,fig8    # just the Section 5 figures

The plotting layer computes nothing: Figures 4 to 6 read ``results/summary.csv`` (written by
``scripts/run_benchmarks.py``) and Figures 7 to 8 read ``results/case_study/*.csv`` (written
by ``scripts/run_case_study.py``), so a chart can never drift from its benchmark.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from maka.figures import main                                 # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:] or None))
