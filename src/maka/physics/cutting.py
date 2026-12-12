"""Cutting parameter relations (Section 4.1 / Figure 7 / Table 5).

The two parameter sets reported in Figure 7 and Table 5 are internally consistent with

    rpm  = SFM * 12 / (pi * D)
    ipm  = feed_per_tooth * z * rpm

for a D = 0.25 in, z = 6 flute cutter, which is how the reproduction resolves the
reported numbers:

    SFM  60 -> 917 rpm, 22.8 ipm, 0.0041 in/tooth
    SFM 240 -> 3667 rpm, 15.4 ipm, 0.0007 in/tooth

Note that Figure 3 lists a 1/2 in 4-flute ball end mill (roughing/semi-finishing) and a
3/8 in 6-flute end mill (finishing); the diameters implied by the Figure 7 headers do not
match either of those, so the simulation is treated as having used a 1/4 in 6-flute
finishing cutter.  This discrepancy is documented in the reproduction report.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Cutter:
    diameter_in: float = 0.25
    n_flutes: int = 6
    name: str = "carbide finishing end mill"


DEFAULT_CUTTER = Cutter()


def rpm_from_sfm(sfm: float, cutter: Cutter = DEFAULT_CUTTER) -> float:
    """Surface feet per minute to spindle speed (rpm)."""
    return sfm * 12.0 / (math.pi * cutter.diameter_in)


def sfm_from_rpm(rpm: float, cutter: Cutter = DEFAULT_CUTTER) -> float:
    return rpm * math.pi * cutter.diameter_in / 12.0


def feed_rate(ft: float, rpm: float, cutter: Cutter = DEFAULT_CUTTER) -> float:
    """Inches per minute from feed per tooth."""
    return ft * cutter.n_flutes * rpm


def feed_per_tooth(ipm: float, rpm: float, cutter: Cutter = DEFAULT_CUTTER) -> float:
    return ipm / (cutter.n_flutes * max(rpm, 1e-9))


@dataclass(frozen=True)
class ParameterSet:
    """One candidate operating point screened by the digital twin."""

    sfm: float
    feed_per_tooth_in: float
    spindle_rpm: float
    feed_rate_ipm: float
    axial_engagement_in: float = 0.05
    radial_engagement_in: float = 0.10

    @property
    def label(self) -> str:
        return f"SFM {self.sfm:g}"

    @classmethod
    def from_sfm(cls, sfm: float, feed_rate_ipm: float, **kw: float) -> "ParameterSet":
        rpm = round(rpm_from_sfm(sfm))
        ft = round(feed_per_tooth(feed_rate_ipm, rpm), 4)
        return cls(sfm=sfm, feed_per_tooth_in=ft, spindle_rpm=rpm, feed_rate_ipm=feed_rate_ipm, **kw)


# The two sets compared in Figure 7 / Table 5.
FIGURE7_SETS: tuple[ParameterSet, ParameterSet] = (
    ParameterSet.from_sfm(60.0, 22.8),
    ParameterSet.from_sfm(240.0, 15.4),
)

# The ten operations of Section 4.1.
ROUGHING_SET = ParameterSet.from_sfm(45.0, 30.0, axial_engagement_in=0.12, radial_engagement_in=0.18)
FINISHING_SET = FIGURE7_SETS[1]
