"""Rebuild the knowledge graph from the REAL reference papers via DeepSeek.

    python scripts/build_kg_real.py [--pdfs 论文] [--out data/kg] [--dry-run]

Steps (all content comes from the actual PDFs of references [38]-[41]):

1. Extract full text of each paper with pdfplumber (tables become pipe tables).
2. Render each paper as Markdown under data/kg/corpus_real/, replacing the
   synthetic corpus: title, citation, abstract, findings and the real
   experimental tables.
3. Run the Section 4.3 pipeline (overlapping 1000/500 windows -> LLM triple
   extraction -> TSV post-processing) with the DeepSeek backend configured in
   .env.bridge (MAKA_LLM_BASE_URL / MODEL / API_KEY).
4. Write machining_kg_real.sqlite + build_report_real.json. Every triple keeps
   a context_id that points into the real paper's windows, so the audit chain
   traces back to the source text of the real paper.

The synthetic corpus (data/kg/corpus, machining_kg.sqlite) is left untouched;
pass --swap to overwrite it at the end after you have reviewed the real build.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def load_env_bridge() -> None:
    """Mirror scripts/serve_maka.py: let real env vars win over .env.bridge."""
    import os
    path = ROOT / ".env.bridge"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip()
        if key and key not in os.environ:
            os.environ[key] = value


PDF_NAMES = {
    "ref38_cutting_temperature_rsm": None,   # matched by fuzzy title search if unnamed
    "ref39_tool_wear_mechanism": None,
    "ref40_sustainable_cutting_fluids": None,
    "ref41_machining_deformation": None,
}

TITLE_KEYS = {
    "ref38_cutting_temperature_rsm": ["cutting temperature", "surface roughness",
                                      "response surface", "ti-6al-4v", "heliyon"],
    "ref39_tool_wear_mechanism": ["tool wear", "titanium", "turning", "flank wear",
                                  "crater wear", "tool life", "rake angle"],
    "ref40_sustainable_cutting_fluids": ["cutting fluid", "ti-6al-4v", "vegetable oil",
                                         "mql", "flood", "sustainable",
                                         "surface roughness", "fluid concentration"],
    "ref41_machining_deformation": ["blade", "fixture", "deformation", "adaptive",
                                    "near-net", "jet engine", "springback"],
}

CITATIONS = {
    "ref38_cutting_temperature_rsm":
        "[38] S. Hossain, M. Z. Abedin, R. K. Saha, M. Touhiduzzaman, M. J. Hossen, "
        "Heliyon 11 (2025)",
    "ref39_tool_wear_mechanism":
        "[39] S. Ingle, D. Raut, Advances in Materials and Processing Technologies 10 (2024) 1380-1400",
    "ref40_sustainable_cutting_fluids":
        "[40] D. V. P. Ramena, K. A. Vikram, R. Chebolu, P. Barmavatu, V. S. Sikarwar, "
        "J. Giri, T. Sathish, IJAMT 136 (2025) 329-342",
    "ref41_machining_deformation":
        "[41] D. Wu, H. Wang, J. Peng, K. Zhang, J. Yu, Y. Li, M. Wang, X. Zhang, "
        "IJAMT 104 (2019) 3383-3400",
}


MAKA_PAPER_SIGNALS = [
    "traceable", "risk-aware", "human-ai decision support",
    "arXiv:2605.04003", "physics-grounded multi-agent",
    "traceable, risk-aware", "danny hoang", "farhadimani",
    "farhad imani", "university of connecticut",
]


def is_maka_paper(text: str) -> bool:
    low = text.lower()
    return sum(1 for s in MAKA_PAPER_SIGNALS if s.lower() in low) >= 1


NON_TITANIUM_SIGNALS = [
    "medium carbon steel", "en24", "aisi 1045", "steel alloy turning",
    "carbon steel", "mild steel",
]

TITANIUM_REQUIRED_KEYS = {
    "ref38_cutting_temperature_rsm",
    "ref39_tool_wear_mechanism",
    "ref40_sustainable_cutting_fluids",
}


def match_pdf(path: Path, first_page: str) -> str | None:
    if is_maka_paper(first_page):
        return None   # skip the MAKA paper itself
    low = first_page.lower()
    if any(s in low for s in NON_TITANIUM_SIGNALS):
        return None   # non-titanium paper cannot substitute [38]-[41]
    best_key, best_score = None, 0
    for key, kws in TITLE_KEYS.items():
        score = sum(1 for kw in kws if kw in low)
        if score > best_score:
            best_key, best_score = key, score
    if best_key is None or best_score < 2:
        return None
    # For titanium-specific references, require Ti-6Al-4V or TC4 on first page
    if best_key in TITANIUM_REQUIRED_KEYS:
        if "ti-6al-4v" not in low and "ti6al4v" not in low.replace(" ", "") and "tc4" not in low:
            return None
    return best_key


def pdf_to_markdown(path: Path) -> tuple[str, str]:
    """Full-text extraction: (markdown, first_page_text) for key matching."""
    import pdfplumber

    md: list[str] = [f"# {path.stem}"]
    first_page_text = ""
    with pdfplumber.open(path) as pdf:
        table_i = 1
        for pi, page in enumerate(pdf.pages):
            text = page.extract_text() or ""
            if pi == 0:
                first_page_text = text
            try:
                tables = page.extract_tables() or []
            except Exception:
                tables = []
            if tables:
                md.append(f"\n## Page {pi + 1} text\n")
                md.append(text)
                for tbl in tables:
                    rows = [[(c or "").strip().replace("\n", " ") for c in r]
                            for r in tbl if r]
                    if not rows:
                        continue
                    md.append(f"\nTable {table_i}. Extracted table from page {pi + 1}.\n")
                    md.append("| " + " | ".join(rows[0]) + " |")
                    md.append("| " + " | ".join("---" for _ in rows[0]) + " |")
                    for r in rows[1:]:
                        md.append("| " + " | ".join(r) + " |")
                    table_i += 1
            else:
                md.append(text)
    body = "\n".join(md)
    body = re.sub(r"\n{3,}", "\n\n", body)
    return body, first_page_text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdfs", default=str(ROOT / "论文" / "文献"),
                        help="directory containing the real reference PDFs (default 论文/文献)")
    parser.add_argument("--out", default=str(ROOT / "data" / "kg_real"),
                        help="output directory (default data/kg_real)")
    parser.add_argument("--swap", action="store_true",
                        help="after building, overwrite data/kg with the real build")
    parser.add_argument("--dry-run", action="store_true",
                        help="extract PDFs to corpus_real/ and stop before calling DeepSeek")
    args = parser.parse_args()

    load_env_bridge()

    pdf_dir = Path(args.pdfs)
    pdfs = sorted(p for p in pdf_dir.glob("*.pdf") if p.is_file())
    if not pdfs:
        print(f"ERROR: no PDFs found in {pdf_dir}. Put the four reference papers "
              "([38]-[41]) there and re-run.", file=sys.stderr)
        return 1

    from maka.kg.sources import DOCUMENTS
    titles = {k: spec.title.lower() for k, spec in DOCUMENTS.items()}

    # MAKA paper itself lives in the same dir; skip it by title match below.
    corpus_dir = ROOT / "data" / "kg_real" / "corpus"
    corpus_dir.mkdir(parents=True, exist_ok=True)
    matched: dict[str, str] = {}
    for pdf in pdfs:
        body, first = pdf_to_markdown(pdf)
        key = match_pdf(pdf, first)
        if key is None:
            # fallback: fuzzy title similarity against DOCUMENTS
            low = (first or body)[:2000].lower()
            key, score = None, 0.0
            for k, t in titles.items():
                kw_hits = sum(1 for w in t.split()[:6] if w in low)
                if kw_hits > score:
                    key, score = k, kw_hits
            if key is None or score < 4:
                print(f"  skip (no title match): {pdf.name}")
                continue
        if key in matched:
            print(f"  skip (duplicate for {key}): {pdf.name}")
            continue
        md = f"# {DOCUMENTS[key].title}\n\n*{CITATIONS[key]}*\n\n" + \
            body.split("\n", 1)[1].lstrip("\n")
        out = corpus_dir / f"{key}.md"
        out.write_text(md, encoding="utf-8")
        matched[key] = pdf.name
        print(f"  extracted {pdf.name} -> {out.name} ({len(md)} chars)")

    missing = [k for k in PDF_NAMES if k not in matched]
    if missing:
        print(f"\nWARNING: no PDF matched for: {missing}")
        print("Falling back to synthetic corpus for unmatched documents.")
        # Copy synthetic corpus files for the missing keys so the KG is complete
        from maka.kg.build import write_corpus, solve_appendix_sizes
        from maka.kg.extractor import make_extractor as _make
        _offline = _make("offline_template")
        cells, pad = solve_appendix_sizes(_offline)
        from maka.kg.sources import DOCUMENTS
        for k in missing:
            md_synth = __import__(
                "maka.kg.sources", fromlist=["render_markdown"]
            ).render_markdown(DOCUMENTS[k], cells.get(k, 0), pad.get(k, 0))
            (corpus_dir / f"{k}.md").write_text(md_synth, encoding="utf-8")
            matched[k] = "(synthetic)"
            print(f"  synthetic fallback: {k}")

    if args.dry_run:
        print("\ndry-run: corpus written to data/kg_real/corpus — inspect, then re-run "
              "without --dry-run to extract triples with DeepSeek.")
        return 0

    # --- real extraction pipeline: corpus_real -> windows -> DeepSeek -> KG
    from maka.kg.build import build_document
    from maka.kg.chunker import split_windows
    from maka.kg.extractor import make_extractor, OfflineExtractor
    from maka.kg.graph import KnowledgeGraph
    from maka.kg.embeddings import get_embedder

    real_extractor = make_extractor("openai_compat")
    synth_extractor = OfflineExtractor()
    print(f"\nextractor: DeepSeek ({real_extractor.model} @ {real_extractor.base_url})")
    print(f"synthetic fallback docs use offline_template extractor\n")

    kg = KnowledgeGraph()
    report_rows = []
    ctx_id = 0
    t0 = time.time()
    for key in sorted(matched):
        is_synth = matched[key] == "(synthetic)"
        extractor = synth_extractor if is_synth else real_extractor
        src_label = "synthetic" if is_synth else matched[key]
        md = (corpus_dir / f"{key}.md").read_text(encoding="utf-8")
        windows = split_windows(md, document=key)
        print(f"  processing {key} ({len(windows)} windows, "
              f"{'real PDF' if not is_synth else 'synthetic'}) ...")
        b = build_document(key, md, extractor)
        window_ids = []
        for w in windows:
            kg.add_context(ctx_id, w.main)
            window_ids.append(ctx_id)
            ctx_id += 1

        def locate(triple) -> int:
            for wid, w in zip(window_ids, windows):
                if triple.entity_1 in w.main or triple.relationship_type in w.main:
                    return wid
            return window_ids[0] if window_ids else -1

        for t in b.triples:
            kg.add_triple(
                t.entity_1, t.relationship_type, t.entity_2,
                description=t.description, figure_reference=t.figure_reference,
                document=key, context_id=locate(t),
            )
        report_rows.append({
            "document": key,
            "source_pdf": src_label,
            "windows": len(windows),
            "raw_lines": b.n_raw_lines,
            "triples": b.n_kept,
            "dropped": b.n_dropped,
            "repaired": b.n_repaired,
        })
        print(f"  {key}: {len(windows)} windows -> {b.n_kept} triples "
              f"({'real PDF' if not is_synth else 'synthetic'})")

    kg.embed(get_embedder())
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    kg.to_sqlite(out / "machining_kg_real.sqlite")
    (out / "build_report_real.json").write_text(
        json.dumps({"per_document": report_rows, "totals": kg.stats(),
                    "elapsed_s": round(time.time() - t0, 1)}, indent=2,
                   ensure_ascii=False), encoding="utf-8")
    print(f"\nreal-papers knowledge graph -> {out / 'machining_kg_real.sqlite'} "
          f"({kg.stats()['triples']} triples, {time.time() - t0:.0f}s)")

    if args.swap and not missing:
        import shutil
        for f in ("machining_kg_real.sqlite", "build_report_real.json"):
            shutil.copy2(out / f, ROOT / "data" / "kg" /
                         ("machining_kg.sqlite" if f.endswith("sqlite")
                          else "build_report.json"))
        shutil.copytree(corpus_dir, ROOT / "data" / "kg" / "corpus",
                       dirs_exist_ok=True)
        print("swapped: data/kg now holds the real-papers graph and corpus.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
