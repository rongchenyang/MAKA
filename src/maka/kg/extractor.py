"""Triple extraction (Section 4.3).

Two interchangeable extractors emit the strict five-field TSV format

    ENTITY_1 <TAB> RELATIONSHIP_TYPE <TAB> ENTITY_2 <TAB> RELATIONSHIP_DESCRIPTION
                 <TAB> FIGURE_REFERENCE

``LlmExtractor`` sends the CHUNK_MAIN / context prompt of ``chunker.EXTRACTION_PROMPT``
to an OpenAI-compatible server (the paper uses gpt-oss-120b served by LM Studio).

``OfflineExtractor`` is a deterministic Markdown grammar parser used when no model server
is available.  It is a stand-in for the language model, not a claim that the model was
reproduced: it produces the same TSV contract from the same windowing, so the chunking,
post-processing, aggregation and retrieval stages are all exercised identically.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Iterable, Sequence

from .chunker import Window

TAB = "\t"


def _clean(entity: str) -> str:
    e = re.sub(r"\s*\(see\s+Table[^)]*\)", "", entity, flags=re.I)
    e = e.strip(" .,;:!")
    e = re.sub(r"\s+", " ", e)
    return e.lower()


@dataclass
class ParsedTable:
    name: str
    columns: list[str]
    units: dict[str, str]
    rows: list[dict[str, str]]
    char_span: tuple[int, int] = (0, 0)


_HEADER_RE = re.compile(r"^\s*\|.*\|\s*$")
_SEP_RE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
_UNIT_RE = re.compile(r"^(?P<name>[a-z0-9_]+)\[(?P<unit>[^\]]+)\]$", re.I)


def parse_markdown_tables(text: str, start_table_index: int = 1) -> list[ParsedTable]:
    tables: list[ParsedTable] = []
    lines = text.split("\n")
    i = 0
    idx = start_table_index
    while i < len(lines) - 1:
        if _HEADER_RE.match(lines[i]) and _SEP_RE.match(lines[i + 1]):
            cols = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            units: dict[str, str] = {}
            names: list[str] = []
            for c in cols:
                m = _UNIT_RE.match(c)
                if m:
                    names.append(m.group("name").lower())
                    units[m.group("name").lower()] = m.group("unit")
                else:
                    names.append(c.lower())
            rows: list[dict[str, str]] = []
            j = i + 2
            while j < len(lines) and _HEADER_RE.match(lines[j]):
                cells = [c.strip() for c in lines[j].strip().strip("|").split("|")]
                if len(cells) == len(names):
                    rows.append(dict(zip(names, cells)))
                j += 1
            tables.append(
                ParsedTable(name=f"TABLE_{idx}", columns=names, units=units, rows=rows,
                            char_span=(i, j))
            )
            idx += 1
            i = j
        else:
            i += 1
    return tables


# --- prose relation grammar --------------------------------------------------------
# (pattern, relationship_type, group layout)  group 1 = subject, group 2 = object
VERB_PATTERNS: tuple[tuple[str, str], ...] = (
    (r"^(?P<a>.+?)\s+increases?\s+(?P<b>.+?)\.?$", "increases"),
    (r"^(?P<a>.+?)\s+(?:reduces|lowers|decreases|suppresses)\s+(?P<b>.+?)\.?$", "reduces"),
    (r"^(?P<a>.+?)\s+improves\s+(?P<b>.+?)\.?$", "improves"),
    (r"^(?P<a>.+?)\s+degrades\s+(?P<b>.+?)\.?$", "degrades"),
    (r"^(?P<a>.+?)\s+is\s+the\s+dominant\s+factor\s+for\s+(?P<b>.+?)\.?$", "dominant_factor_for"),
    (r"^(?P<a>.+?)\s+concentrates?\s+(?:at|in|near)\s+(?P<b>.+?)\.?$", "concentrates_at"),
    (r"^(?P<a>.+?)\s+occurs?\s+near\s+(?P<b>.+?)\.?$", "occurs_near"),
    (r"^(?P<a>.+?)\s+is\s+measured\s+with\s+(?P<b>.+?)\.?$", "measured_with"),
    (r"^(?P<a>.+?)\s+is\s+measured\s+at\s+(?P<b>.+?)\.?$", "measured_at"),
    (r"^(?P<a>.+?)\s+is\s+used\s+to\s+(?P<b>.+?)\.?$", "used_to"),
    (r"^(?P<a>.+?)\s+is\s+applied\s+to\s+(?P<b>.+?)\.?$", "applied_to"),
    (r"^(?P<a>.+?)\s+benefits?\s+most\s+from\s+(?P<b>.+?)\.?$", "benefits_most_from"),
    (r"^(?P<a>.+?)\s+becomes\s+dominant\s+above\s+(?P<b>.+?)\.?$", "dominant_above"),
    (r"^(?P<a>.+?)\s+is\s+computed\s+from\s+(?P<b>.+?)\.?$", "computed_from"),
    (r"^(?P<a>.+?)\s+is\s+obtained\s+at\s+(?P<b>.+?)\.?$", "obtained_at"),
    (r"^(?P<a>.+?)\s+is\s+compensated\s+during\s+(?P<b>.+?)\.?$", "compensated_during"),
    (r"^(?P<a>.+?)\s+is\s+triggered\s+when\s+(?P<b>.+?)\s+reaches\s+the\s+limit\.?$", "limit_triggers"),
    (r"^(?P<a>.+?)\s+is\s+promoted\s+at\s+(?P<b>.+?)\.?$", "promoted_at"),
    (r"^(?P<a>.+?)\s+grows\s+as\s+(?P<b>.+?)\s+grows\.?$", "grows_with"),
    (r"^(?P<a>.+?)\s+is\s+the\s+most\s+\w+\s+choice\s+for\s+machining\s+(?P<b>.+?)\.?$", "preferred_for"),
    (r"^(?P<a>.+?)\s+with\s+(?P<c>.+?)\s+lowers\s+(?P<b>.+?)\.?$", "lowers"),
    (r"^(?P<a>.+?)\s+up\s+to\s+a\s+(?P<b>.+?)\s+point\.?$", "saturates_at"),
    (r"^(?P<a>.+?)\s+but\s+(?:gives\s+a\s+weaker\s+)?(?P<b>.+?)\.?$", "contrasts_with"),
    (r"^(?P<a>.+?)\s+controls\s+(?P<b>.+?)\.?$", "controls"),
    (r"^(?P<a>.+?)\s+predicts?\s+(?P<b>.+?)\.?$", "predicts"),
    (r"^(?P<a>.+?)\s+include\s+(?P<b>.+?)\.?$", "includes"),
    (r"^(?P<a>.+?)\s+is\s+defined\s+as\s+(?P<b>.+?)\.?$", "defined_as"),
    (r"^(?P<a>.+?)\s+records\s+(?P<b>.+?)\.?$", "records"),
    (r"^(?P<a>.+?)\s+raises\s+(?P<b>.+?)\.?$", "raises"),
)

_OPTIMAL_RE = re.compile(
    r"The\s+optimal\s+(?P<q>[a-z0-9_]+)\s+is\s+(?P<v>[\d.]+)\s+(?P<u>\S+),"
    r"\s+obtained\s+with\s+a\s+(?P<p>[a-z_]+)\s+of\s+(?P<pv>[\d.]+)", re.I
)
_LIMIT_RE = re.compile(r"when\s+(?P<w>[a-z_ ]+)\s+reaches\s+the\s+limit", re.I)


class OfflineExtractor:
    """Deterministic Markdown grammar extractor."""

    name = "offline_template"

    def extract_lines(self, window: Window) -> list[str]:
        out: list[str] = []
        main = window.main
        tables = parse_markdown_tables(main)
        seen_tables = set(window.tables_referred)
        for tbl in tables:
            seen_tables.add(tbl.name)
            for col in tbl.columns:
                out.append(TAB.join([tbl.name, "has_column", col,
                                     f"{tbl.name} defines column {col}", tbl.name]))
                if col in tbl.units:
                    out.append(TAB.join([col, "has_unit", tbl.units[col],
                                         f"{col} is reported in {tbl.units[col]}", tbl.name]))
            key_col = tbl.columns[0]
            for row in tbl.rows:
                subj = row[key_col]
                for col in tbl.columns[1:]:
                    val = row[col]
                    unit = tbl.units.get(col, "")
                    out.append(
                        TAB.join([
                            _clean(subj), col, _clean(f"{val} {unit}".strip()),
                            f"{_clean(subj)} has {col} = {val}{(' ' + unit) if unit else ''}",
                            tbl.name,
                        ])
                    )

        lines = main.split("\n")
        last = len(lines) - 1
        for i, line in enumerate(lines):
            if (window.clip_start and i == 0) or (window.clip_end and i == last):
                # A window edge falling inside a line leaves a fragment here; the
                # overlapping neighbour carries the whole sentence, so extracting from
                # the fragment would only invent a truncated entity name.
                continue
            s = line.strip().lstrip("-* ").strip()
            if not s or _HEADER_RE.match(s) or _SEP_RE.match(s):
                continue
            s = re.sub(r"\s*\(see\s+Table[^)]*\)", "", s, flags=re.I).strip()
            ref = ""
            m = re.search(r"Table\s+(\d+)", s)
            if m:
                ref = f"TABLE_{m.group(1)}"
            for sent in re.split(r"(?<=[a-z0-9])\s+(?=(?:[A-Z]))", s):
                for pat, rel in VERB_PATTERNS:
                    mm = re.match(pat, sent.strip())
                    if not mm:
                        continue
                    a = _clean(mm.group("a"))
                    b = _clean(mm.group("b"))
                    if not a or not b or len(a) > 90 or len(b) > 90:
                        break
                    extra = _clean(mm.group("c")) if "c" in mm.groupdict() and mm.group("c") else ""
                    subj = f"{a} {extra}".strip() if extra else a
                    out.append(TAB.join([subj, rel, b, f"{subj} {rel.replace('_', ' ')} {b}", ref]))
                    break

        for mm in _OPTIMAL_RE.finditer(main):
            q, v, u, p, pv = (mm.group(x).lower() for x in ("q", "v", "u", "p", "pv"))
            out.append(TAB.join([q, "optimal_value", f"{v} {u}",
                                 f"optimal {q.replace('_',' ')} is {v} {u}", ""]))
            out.append(TAB.join([q, "optimal_at", f"{p} {pv}",
                                 f"{q} is optimal at {p} {pv}", ""]))
        for mm in _LIMIT_RE.finditer(main):
            w = _clean(mm.group("w"))
            out.append(TAB.join([w, "has_wear_limit", "tool_change_threshold",
                                 f"tool change is triggered when {w} reaches the limit", ""]))

        return out


class LlmExtractor:  # pragma: no cover - requires a running model server
    """OpenAI-compatible extractor, i.e. the configuration used in the paper.

    Falls back to environment variables (MAKA_LLM_BASE_URL, MAKA_LLM_MODEL,
    MAKA_LLM_API_KEY) so that the DeepSeek backend wired in .env.bridge is used
    automatically when no explicit kwargs are passed.
    """

    name = "lm_studio"

    def __init__(self, base_url: str | None = None,
                 model: str | None = None,
                 api_key: str | None = None,
                 timeout_s: int = 180):
        import os
        from ..config import get_config
        cfg = get_config()["llm"]
        env = os.environ
        self.base_url = (base_url or env.get("MAKA_LLM_BASE_URL") or cfg.get("base_url",
                         "http://localhost:1234/v1")).rstrip("/")
        self.model = model or env.get("MAKA_LLM_MODEL") or "gpt-oss-120b"
        self.api_key = api_key or env.get("MAKA_LLM_API_KEY") or cfg.get("api_key")
        self.timeout_s = timeout_s

    def extract_lines(self, window: Window) -> list[str]:
        import time
        import requests

        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": window.prompt()}],
            "temperature": 0.0,
        }
        last_exc = None
        for attempt in range(3):
            try:
                resp = requests.post(
                    f"{self.base_url}/chat/completions",
                    json=payload,
                    headers=headers,
                    timeout=self.timeout_s,
                )
                resp.raise_for_status()
                content = resp.json()["choices"][0]["message"]["content"]
                # strip any markdown code-fence the model may add
                content = re.sub(r"```[a-z]*\n?", "", content)
                return [ln for ln in content.split("\n")
                        if ln.strip() and "\t" in ln]
            except Exception as exc:
                last_exc = exc
                wait = 5 * (attempt + 1)
                print(f"    [retry {attempt+1}/3 in {wait}s] {type(exc).__name__}: {exc}")
                time.sleep(wait)
        print(f"    [window {window.index} failed after 3 attempts, skipping]")
        return []


def make_extractor(backend: str = "offline_template", **kw):
    if backend in ("lm_studio", "openai_compat", "deepseek"):
        return LlmExtractor(**kw)
    return OfflineExtractor()
