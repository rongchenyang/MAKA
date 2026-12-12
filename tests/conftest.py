"""Shared fixtures: one runtime and one dataset, both built the way Section 4.1 describes."""

from __future__ import annotations

import pytest

from maka.data.synthetic import generate_dataset
from maka.runtime import build_orchestrator
from maka.tools.registry import ToolContext


@pytest.fixture(scope="session")
def dataset():
    return generate_dataset()


@pytest.fixture(scope="session")
def ctx(dataset):
    from maka.config import get_config

    return ToolContext(dataset=dataset, knowledge_graph=None, config=get_config(), extras={})


@pytest.fixture(scope="session")
def registry():
    from maka.tools.registry import default_registry

    return default_registry(with_kg=False)


@pytest.fixture(scope="session")
def runtime():
    return build_orchestrator(profile="GPT-OSS-20b", seed=1, with_kg=False, max_turns=4)
