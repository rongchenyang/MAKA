"""Post-processing stage of Section 4.3.

"A post-processing stage enforces TSV consistency, repairs minor formatting errors, and
propagates table references to related cell triples using schema triples."
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

N_FIELDS = 5

_SPLIT = re.compile(r"[\t]|\s{2,}|\s*\|\s*")
_PLACEHOLDERS = {"", "-", "n/a", "na", "none", "nil"}


@dataclass
class RawTriple:
    entity_1: str
    relationship_type: str
    entity_2: str
    description: str
    figure_reference: str


@dataclass
class PostReport:
    kept: list[RawTriple] = field(default_factory=list)
    repaired: int = 0
    dropped: int = 0
    propagated: int = 0
    reasons: dict[str, int] = field(default_factory=dict)

    def note(self, reason: str) -> None:
        self.reasons[reason] = self.reasons.get(reason, 0) + 1


def normalise_line(line: str) -> list[str] | None:
    """Split one emitted triple into exactly five fields, repairing minor format damage."""
    if not line.strip():
        return None
    if "\t" in line:
        parts = line.split("\t")
    elif "|" in line:
        parts = [p for p in line.split("|")]
    else:
        parts = _SPLIT.split(line)
    parts = [p.strip() for p in parts]

    if len(parts) == N_FIELDS:
        return parts
    if len(parts) > N_FIELDS:
        # a description that was split by stray tabs: re-join the surplus into field 4
        head, tail = parts[:3], parts[3:]
        return head + [" ".join(x for x in tail if x)[:1] or " ".join(tail), tail[-1] if _looks_like_ref(tail[-1]) else ""]
    if len(parts) == N_FIELDS - 1:
        # missing figure reference
        return parts + [""]
    return None


def _looks_like_ref(token: str) -> bool:
    return bool(re.fullmatch(r"(TABLE|FIGURE|TAB|FIG)[ _]?[A-Za-z]?\.?\d+[a-z]?", token.strip(), re.I))


def canonical_ref(token: str) -> str:
    token = (token or "").strip().upper().replace(" ", "_").replace(".", "")
    if not token or token.lower() in _PLACEHOLDERS:
        return ""
    m = re.match(r"(TABLE|TAB)[_]?(\d+[a-z]?)", token)
    if m:
        return f"TABLE_{m.group(2)}"
    m = re.match(r"(FIGURE|FIG)[_]?(\d+[a-z]?)", token)
    if m:
        return f"FIGURE_{m.group(2)}"
    return token


def enforce_tsv_consistency(lines: list[str], report: PostReport) -> None:
    for line in lines:
        parts = normalise_line(line)
        if parts is None:
            report.dropped += 1
            report.note("unparseable")
            continue
        e1, rel, e2, desc, ref = parts
        if e1.lower() in _PLACEHOLDERS or e2.lower() in _PLACEHOLDERS or not rel:
            report.dropped += 1
            report.note("empty_key_field")
            continue
        if not re.fullmatch(r"[a-z0-9][a-z0-9 ._\-/%(),+]{0,120}", rel.lower()):
            report.dropped += 1
            report.note("invalid_relationship_type")
            continue
        if len(e1) > 120 or len(e2) > 120:
            report.dropped += 1
            report.note("entity_too_long")
            continue
        fixed_ref = canonical_ref(ref)
        if fixed_ref != ref.strip():
            report.repaired += 1
            report.note("figure_reference_normalised")
        report.kept.append(
            RawTriple(
                entity_1=" ".join(e1.split()).lower(),
                relationship_type=" ".join(rel.split()).lower(),
                entity_2=" ".join(e2.split()).lower(),
                description=" ".join(desc.split()),
                figure_reference=fixed_ref,
            )
        )


def propagate_table_references(triples: list[RawTriple]) -> int:
    """Give cell triples the table reference of the schema triple that defines their column.

    Schema triples look like ``(TABLE_2, has_column, flank_wear)``; any triple whose
    relationship type matches a column name, or whose entity appears as the object of a
    ``has_column`` edge, inherits that table's reference.
    """
    column_to_table: dict[str, str] = {}
    for t in triples:
        if t.relationship_type == "has_column" and t.figure_reference:
            column_to_table[t.entity_2] = t.figure_reference

    propagated = 0
    for t in triples:
        if t.figure_reference:
            continue
        src = column_to_table.get(t.relationship_type) or column_to_table.get(t.entity_2)
        if src:
            t.figure_reference = src
            propagated += 1
    return propagated


def postprocess(lines: list[str]) -> PostReport:
    report = PostReport()
    enforce_tsv_consistency(lines, report)
    report.propagated = propagate_table_references(report.kept)
    return report
