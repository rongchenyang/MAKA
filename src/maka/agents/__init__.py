"""The four agents of Figure 1."""

from __future__ import annotations

from .analysis import AnalysisAgent, AnalysisResult, StepRecord
from .central import CentralAgent, RouterDecision, integrate_knowledge, needs_evidence
from .critic import CriticAgent, Critique
from .knowledge import EvidenceContext, KnowledgeGraphAgent

__all__ = [
    "AnalysisAgent", "AnalysisResult", "CentralAgent", "CriticAgent", "EvidenceContext",
    "KnowledgeGraphAgent", "RouterDecision", "StepRecord", "integrate_knowledge",
    "needs_evidence",
]
