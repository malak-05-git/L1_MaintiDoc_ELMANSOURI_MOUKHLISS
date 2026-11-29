"""
MAINTiDOC - Module VLM, Analyse Visuelle et Generation Documentaire Sourciee.
Semaine 3 : Integrateur d'IA generative multimodale.
"""

from .schemas import (
    Citation,
    MaintenanceAnswer,
    VisualIndicator,
    GaugeReading,
    VisualAnalysisResult,
    TicketDraft
)
from .prompt_loader import PromptLoader
from .vision_analyzer import VisionAnalyzer
from .evidence_checker import EvidenceChecker
from .generator import MaintenanceGenerator

__all__ = [
    "Citation",
    "MaintenanceAnswer",
    "VisualIndicator",
    "GaugeReading",
    "VisualAnalysisResult",
    "TicketDraft",
    "PromptLoader",
    "VisionAnalyzer",
    "EvidenceChecker",
    "MaintenanceGenerator"
]
