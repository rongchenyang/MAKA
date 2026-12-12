"""Blade inspection geometry and the pair-key convention (Section 4.1).

"We defined 30 inspection points distributed across the blade surface and arranged them
into matched pairs across the pressure and suction sides using a consistent pair-key
convention of the form i + (i+15) (e.g., 2+17, 3+18, ..., 16+31)".

The pressure side therefore carries points ``i`` and the suction side ``i+15``, and the
fifteen matched pairs are keyed ``2+17`` ... ``16+31`` exactly as printed in Tables 4, 6
and 7.  Spanwise levels and within-level positions (used by ``rb_compute_level`` and
``rb_compute_position_in_level``) group those fifteen pairs into three bands of five.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..constants import (
    PAIR_INDEX_END,
    PAIR_INDEX_START,
    PAIR_OFFSET,
    parse_pair_key,
    pair_key,
)

N_LEVELS = 3
PAIRS_PER_LEVEL = 5


@dataclass(frozen=True)
class InspectionPair:
    """One matched pressure/suction inspection pair on the nominal CAD model."""

    index: int                  # i, the pressure-side point number (2..16)
    key: str                    # "i+(i+15)"
    pressure_point: int
    suction_point: int
    level: int                  # 1 = platform/root, 2 = mid-span, 3 = tip/leading edge
    position_in_level: int      # 1..5, root-ward to tip-ward within the level
    span: float                 # normalised 0 (root) .. 1 (tip)
    pitch_axis: float           # chordwise position of the pair, 0 leading .. 1 trailing

    @property
    def is_tip_region(self) -> bool:
        return self.level == 3


def build_pairs() -> tuple[InspectionPair, ...]:
    pairs: list[InspectionPair] = []
    idx = list(range(PAIR_INDEX_START, PAIR_INDEX_END + 1))
    for pos, i in enumerate(idx):
        level = pos // PAIRS_PER_LEVEL + 1
        within = pos % PAIRS_PER_LEVEL + 1
        span = (pos + 1) / len(idx)
        # pairs advance root -> tip while zig-zagging across the chord
        pitch_axis = (0.15 + 0.11 * within + 0.07 * (level - 1)) % 1.0
        p, s = parse_pair_key(pair_key(i))
        pairs.append(
            InspectionPair(
                index=i,
                key=pair_key(i),
                pressure_point=p,
                suction_point=s,
                level=level,
                position_in_level=within,
                span=span,
                pitch_axis=pitch_axis,
            )
        )
    return tuple(pairs)


PAIRS: tuple[InspectionPair, ...] = build_pairs()
PAIR_KEYS: tuple[str, ...] = tuple(p.key for p in PAIRS)
_PAIR_BY_KEY = {p.key: p for p in PAIRS}


def pair_by_key(key: str) -> InspectionPair:
    return _PAIR_BY_KEY[key]


def pairs_in_level(level: int) -> tuple[InspectionPair, ...]:
    return tuple(p for p in PAIRS if p.level == level)


def level_of(key: str) -> int:
    return _PAIR_BY_KEY[key].level


def position_in_level_of(key: str) -> int:
    return _PAIR_BY_KEY[key].position_in_level


# Figure 7a shows six "Force Calculation" locations, Pt.1 .. Pt.6.  The figure labels each
# one with the inspection point it probes: Pt.1 -> 4, Pt.2 -> 3, Pt.3 -> 2 on the pressure
# side and Pt.4 -> 17, Pt.5 -> 18, Pt.6 -> 19 on the suction side, i.e. the three pairs
# nearest the root are visited twice, once per face.
FORCE_CALCULATION_LOCATIONS: tuple[tuple[int, str, str], ...] = (
    (1, "4+19", "pressure"),
    (2, "3+18", "pressure"),
    (3, "2+17", "pressure"),
    (4, "2+17", "suction"),
    (5, "3+18", "suction"),
    (6, "4+19", "suction"),
)
