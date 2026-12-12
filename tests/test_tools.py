"""Table 2's tool library, the 25-degree tilt split, and the attribution fractions.

The tools are the deterministic half of the architecture -- the part the paper insists is
not an LLM -- so their contract is what the agents above them can rely on.
"""

from __future__ import annotations

import math

import numpy as np
import pytest

from maka.constants import ALL_TOOLS, TOOL_CATEGORIES
from maka.provenance import make_output_ref
from maka.state import State
from maka.tools.compensation import (CONVENTION_PAPER_TEXT, CONVENTION_TABLE_4,
                                     tilt_components)

TILT_RATIO_COT25 = 2.144507


def test_library_is_the_seventeen_tools_of_table_2_in_seven_categories():
    assert len(TOOL_CATEGORIES) == 7
    assert len(ALL_TOOLS) == 17
    assert set(ALL_TOOLS) == {n for names in TOOL_CATEGORIES.values() for n in names}


def test_registry_registers_every_tool(registry):
    assert set(registry.names) == set(ALL_TOOLS) - set(TOOL_CATEGORIES["knowledge_retrieval"])


def test_tilt_split_follows_section_3_5_text():
    """t_r = Delta cos(theta), t_l = Delta sin(theta), so t_l / t_r = tan(25 deg)."""
    radial, axial = tilt_components(np.array([1.0]), 25.0, CONVENTION_PAPER_TEXT)

    assert radial[0] == pytest.approx(math.cos(math.radians(25)))
    assert axial[0] == pytest.approx(math.sin(math.radians(25)))
    assert axial[0] / radial[0] == pytest.approx(math.tan(math.radians(25)))


def test_tilt_split_can_reproduce_the_printed_table_4_ratio():
    """The paper's own Table 4 rows satisfy Tlc / Trc = cot(25 deg); the swapped
    convention is what reproduces that, which is the inconsistency the reproduction flags."""
    radial, axial = tilt_components(np.array([1.0]), 25.0, CONVENTION_TABLE_4)

    assert axial[0] / radial[0] == pytest.approx(TILT_RATIO_COT25, rel=1e-4)


def test_attribution_fractions_are_normalised_by_the_epsilon_floor(registry, ctx):
    res = registry.execute("rb_compute_attribution_fractions", {}, ctx, State())
    assert res.ok, res.error

    v = res.values
    total = np.array(v["phi_pathing"]) + np.array(v["phi_compliance"]) + np.array(v["phi_drift"])
    eps = float(v["epsilon_floor"])

    assert np.allclose(total, 1.0, atol=1e-9)
    # a_k carries the floor, so it is strictly larger than the bare sum of magnitudes
    assert np.all(np.array(v["a_k_in"]) > eps)


def test_dispersion_tool_refuses_two_parts(registry, ctx):
    res = registry.execute("rb_compute_process_variability", {"parts": [1, 2]}, ctx, State())

    assert not res.ok
    assert "N=2" in res.error


def test_output_reference_is_a_function_of_tool_arguments_and_step(registry, ctx):
    a = registry.execute("rb_compute_average", {"parts": [1, 2, 3]}, ctx, State())
    b = registry.execute("rb_compute_average", {"parts": [4, 5, 6]}, ctx, State())
    again = registry.execute("rb_compute_average", {"parts": [4, 5, 6]}, ctx, State())

    assert a.ok and b.ok
    assert a.output_ref != b.output_ref
    # the same call at the same step is the same resource, which is what makes $from bindings
    # and the provenance map addressable
    assert b.output_ref == again.output_ref
    assert b.output_ref.startswith(f"{b.tool}#{b.step}:")
    assert b.output_ref == make_output_ref(b.tool, {"parts": [4, 5, 6]}, b.step)


def test_unknown_tool_is_a_clean_failure_not_a_crash(registry):
    with pytest.raises(KeyError, match="not in the library"):
        registry.get("rb_compute_nope")


def test_arguments_outside_the_signature_are_rejected_before_the_tool_runs(registry, ctx):
    """An identifier the library does not declare is an argument error, not a Python one, so
    the loop keeps a step record the critic can point at."""
    res = registry.execute("rb_compute_average", {"nparts": 3}, ctx, State())

    assert not res.ok
    assert "unknown argument" in res.error
