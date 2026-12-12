"""Assembly point: dataset + Table 2 registry + graph + LLM backend -> Orchestrator.

Everything that runs the loop (benchmarks, case study, scripts) goes through
`build_orchestrator()` so the paper's Section 4.1 data setup is identical everywhere.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .config import get_config, load_yaml, project_path
from .data.synthetic import InspectionDataset, generate_dataset, load_dataset
from .kg.graph import KnowledgeGraph
from .llm.base import LLMBackend, make_llm
from .orchestration import Orchestrator
from .tools.registry import ToolContext, default_registry

MODEL_PROFILES_PATH = "configs/model_profiles.yaml"
KG_PATH = "data/kg/machining_kg.sqlite"
DATA_PATH = "data/processed/inspection_pairs.csv"


@dataclass
class Runtime:
    orchestrator: Orchestrator
    dataset: InspectionDataset
    graph: KnowledgeGraph | None
    llm: LLMBackend
    profile: str | None = None

    def ask(self, query: str, **selection: Any) -> Any:
        return self.orchestrator.ask(query, **selection)


def model_profiles() -> dict[str, Any]:
    return load_yaml(project_path(MODEL_PROFILES_PATH))["models"]


def load_graph(cfg: dict[str, Any]) -> KnowledgeGraph | None:
    """Load G_t when it has been built; building it is `scripts/build_kg.py`'s job."""
    path = project_path(cfg["kg_retrieval"].get("store", KG_PATH))
    if not Path(path).exists():
        return None
    kg = KnowledgeGraph.from_sqlite(path)
    from .kg.embeddings import get_embedder

    kg.embed(get_embedder(cfg["kg_retrieval"]))
    return kg


def build_orchestrator(
    *,
    profile: str | None = None,
    backend: str | None = None,
    model: str | None = None,
    seed: int | None = None,
    enable_critic: bool = True,
    mode: str = "maka",
    max_turns: int | None = None,
    dataset: InspectionDataset | None = None,
    dataset_path: str | Path | None = None,
    with_kg: bool = True,
    config: dict[str, Any] | None = None,
) -> Runtime:
    cfg = config or get_config()
    if profile is None and backend in (None, "simulated"):
        profile = cfg["llm"].get("profile")
    if dataset is None:
        path = Path(dataset_path) if dataset_path else project_path(DATA_PATH)
        dataset = load_dataset(path) if path.exists() else generate_dataset()

    graph = load_graph(cfg) if with_kg else None
    llm = make_llm(backend, profile=profile, model=model, seed=seed)
    ctx = ToolContext(
        dataset=dataset,
        knowledge_graph=graph,
        config=cfg,
        extras={"dataset_name": Path(dataset_path).name if dataset_path else "inspection_pairs.csv"},
    )
    orch = Orchestrator(
        llm,
        default_registry(with_kg=with_kg),
        ctx,
        knowledge_graph=graph,
        config=cfg,
        enable_critic=enable_critic,
        mode=mode,
        max_turns=cfg["orchestration"]["max_turns"] if max_turns is None else max_turns,
    )
    return Runtime(orchestrator=orch, dataset=dataset, graph=graph, llm=llm, profile=profile)
