"""Windowing and prompt construction for the Section 4.3 extraction pipeline.

"Each paper was converted to Markdown and processed by a Python pipeline that splits text
into overlapping windows (up to 1000 characters with a 500-character overlap).  For each
window, a prompt marks a central extraction region (CHUNK_MAIN) and surrounding context
windows ...  Triples are extracted from CHUNK_MAIN only; surrounding context is used
solely to resolve references to tables/figures."
"""

from __future__ import annotations

import re
from bisect import bisect_left
from dataclasses import dataclass, field
from typing import Sequence

MAX_WINDOW = 1000
OVERLAP = 500

CHUNK_MAIN = "<CHUNK_MAIN>"
CHUNK_MAIN_END = "</CHUNK_MAIN>"
CONTEXT_OPEN = "<CONTEXT>"
CONTEXT_CLOSE = "</CONTEXT>"

EXTRACTION_PROMPT = """You are a machining-knowledge extraction engine.

Read the surrounding context, then extract triples from the central region ONLY.

{context_block}

Central region to extract from:
{CHUNK_MAIN}
{main_block}
{CHUNK_MAIN_END}

Output one triple per line in this strict five-field TSV format:
ENTITY_1<TAB>RELATIONSHIP_TYPE<TAB>ENTITY_2<TAB>RELATIONSHIP_DESCRIPTION<TAB>FIGURE_REFERENCE

Rules:
- Emit triples only for entities appearing inside CHUNK_MAIN.
- Use the surrounding context solely to resolve table/figure references; never extract
  new facts from the context.
- FIGURE_REFERENCE must be a table/figure identifier such as TABLE_2 or FIGURE_4, or empty.
- No commentary, no header line.
"""


@dataclass
class Window:
    index: int
    main: str
    context_before: str
    context_after: str
    document: str
    main_span: tuple[int, int]
    tables_referred: list[str] = field(default_factory=list)
    clip_start: bool = False
    clip_end: bool = False

    def context_text(self) -> str:
        return (self.context_before + " " + self.context_after).strip()

    def prompt(self) -> str:
        ctx = f"{CONTEXT_OPEN}{self.context_text()}{CONTEXT_CLOSE}" if self.context_text() else ""
        return EXTRACTION_PROMPT.format(
            context_block=ctx, CHUNK_MAIN=CHUNK_MAIN, CHUNK_MAIN_END=CHUNK_MAIN_END,
            main_block=self.main,
        )


def _line_starts(text: str) -> list[int]:
    starts = [0]
    starts.extend(m.end() for m in re.finditer("\n", text))
    return starts


def _snap(p: int, starts: Sequence[int], length: int, tolerance: int = 200) -> int:
    """Nearest line start, so no window edge ever falls inside a sentence or a table row."""
    if p >= length:
        return length
    i = bisect_left(starts, p)
    best, best_d = p, tolerance + 1
    for j in (i - 1, i):
        if 0 <= j < len(starts):
            d = abs(starts[j] - p)
            if d < best_d:
                best, best_d = starts[j], d
    return best if best_d <= tolerance else p


def split_windows(text: str, document: str = "", max_window: int = MAX_WINDOW,
                  overlap: int = OVERLAP) -> list[Window]:
    """Overlapping windows with a central extraction region and surrounding context."""
    text = re.sub(r"\r\n?", "\n", text or "").strip()
    if not text:
        return []

    starts = _line_starts(text)
    n = len(text)
    bounds: list[tuple[int, int]] = []
    start = 0
    while start < n:
        end = _snap(min(start + max_window, n), starts, n)
        if end <= start:
            end = min(start + max_window, n)
        bounds.append((start, end))
        if end >= n:
            break
        nxt = _snap(max(0, end - overlap), starts, n)
        if nxt <= start:          # window shorter than the overlap: move forward anyway
            nxt = end
        start = nxt

    line_starts = set(starts)
    windows: list[Window] = []
    for i, (a, b) in enumerate(bounds):
        main = text[a:b]
        ctx_before = text[max(0, a - overlap):a]
        ctx_after = text[b:min(n, b + overlap)]
        tables = re.findall(r"\b(?:TABLE|Table|Tab\.?)\s*(\d+)", main)
        windows.append(
            Window(
                index=i, main=main, context_before=ctx_before, context_after=ctx_after,
                document=document, main_span=(a, b),
                tables_referred=sorted({f"TABLE_{t}" for t in tables}),
                clip_start=a not in line_starts,
                clip_end=b not in line_starts and b < len(text),
            )
        )
    return windows
