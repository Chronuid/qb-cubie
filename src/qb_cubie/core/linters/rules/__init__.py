"""Built-in, dependency-free meta-gate SourceRule implementations for third-party projects."""

from .cross_product import NoCrossProductRule
from .lonely_negation import NoLonelyNegationRule
from .suppression import DEFAULT_SUPPRESSION_PATTERNS, NoInlineSuppressionRule
from .tag_contract import TagContractRule

__all__ = [
    "DEFAULT_SUPPRESSION_PATTERNS",
    "NoInlineSuppressionRule",
    "NoCrossProductRule",
    "NoLonelyNegationRule",
    "TagContractRule",
]
