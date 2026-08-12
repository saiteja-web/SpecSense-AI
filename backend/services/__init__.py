"""
Services module - Core business logic for recommendations.

Exports:
- ParserService: Extract constraints from natural language queries
- MatcherService: Match products against constraints
- ExplainerService: Generate explanations for recommendations
- GapDetectorService: Find alternatives when no perfect match exists
"""

from .parser import ParserService
from .matcher import MatcherService
from .explainer import ExplainerService
from .gap_detector import GapDetectorService

__all__ = [
    "ParserService",
    "MatcherService",
    "ExplainerService",
    "GapDetectorService",
]
