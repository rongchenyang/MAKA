"""Build the machining knowledge graph described in Section 4.3.

    python scripts/build_kg.py [--backend offline_template|deepseek|lm_studio] [--out data/kg]

Writes ``machining_kg.sqlite``, ``build_report.json`` and the Markdown ``corpus/`` the
extraction windows were taken from, so every triple in the graph can be traced back to the
source text that produced it.

Backend choices:
  offline_template  Deterministic rule-based extractor (no LLM required, default).
  deepseek          Real model extraction via the DeepSeek API in .env.bridge.
  lm_studio         LM Studio on localhost:1234 (original paper setup).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def _load_env_bridge() -> None:
    path = ROOT / ".env.bridge"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        k, v = k.strip(), v.strip()
        if k and k not in os.environ:
            os.environ[k] = v


_load_env_bridge()

from maka.config import get_config, project_path                       # noqa: E402
from maka.constants import KG_SOURCE_DOCUMENTS                          # noqa: E402
from maka.kg.build import build_and_save                                # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--backend",
        default=get_config()["kg_construction"]["backend"],
        choices=("offline_template", "lm_studio", "deepseek", "openai_compat"),
    )
    parser.add_argument("--out", default=None, help="output directory (default data/kg)")
    parser.add_argument("--model", default=None,
                        help="LLM model (default: MAKA_LLM_MODEL env or profile default)")
    parser.add_argument("--base-url", default=None,
                        help="LLM base URL (default: MAKA_LLM_BASE_URL env)")
    args = parser.parse_args()

    out = Path(args.out) if args.out else project_path(get_config()["paths"]["kg"])
    llm_kwargs: dict = {}
    if args.backend in ("lm_studio", "deepseek", "openai_compat"):
        if args.base_url:
            llm_kwargs["base_url"] = args.base_url
        if args.model:
            llm_kwargs["model"] = args.model
        if args.backend in ("deepseek", "openai_compat"):
            args.backend = "openai_compat"

    t0 = time.time()
    kg, report = build_and_save(out, backend=args.backend, llm_kwargs=llm_kwargs)
    dt = time.time() - t0

    print(f"knowledge graph -> {out / 'machining_kg.sqlite'}  ({dt:.1f} s)\n")
    hdr = f"{'document':34s} {'triples':>15s} {'entities':>15s} {'relations':>15s}"
    print(hdr)
    print("-" * len(hdr))
    for row in report["per_document"]:
        print(
            f"{row['document']:34s} "
            f"{str(row['triples']) + '/' + str(row['target_triples']):>15s} "
            f"{str(row['entities']) + '/' + str(row['target_entities']):>15s} "
            f"{str(row['relations']) + '/' + str(row['target_relations']):>15s}"
        )
    tot = report["totals"]
    print("-" * len(hdr))
    print(
        f"{'TOTAL (Table 3)':34s} "
        f"{str(tot['triples']) + '/' + str(tot['target_triples']):>15s} "
        f"{str(tot['entities']) + '/' + str(tot['target_entities']):>15s} "
        f"{str(tot['relations']) + '/' + str(tot['target_relations']):>15s}"
    )
    print(f"\nsum of per-document entity/relation counts (Table 3) = "
          f"{sum(d['entities'] for d in KG_SOURCE_DOCUMENTS.values())} / "
          f"{sum(d['relations'] for d in KG_SOURCE_DOCUMENTS.values())}")
    print(f"windows per document: "
          f"{[r['windows'] for r in report['per_document']]}")
    print(f"appendix sizing: {json.dumps(report['sizing'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
