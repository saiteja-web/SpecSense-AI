"""
Data module - Product catalog and review enrichment.

Exports:
- ProductCatalog: Load and manage product catalog from CSV
- ReviewEnricher: Generate review snippets for products
"""

from .products import ProductCatalog
from .reviews import ReviewEnricher

__all__ = [
    "ProductCatalog",
    "ReviewEnricher",
]
