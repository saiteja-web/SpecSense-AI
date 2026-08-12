import pandas as pd
import logging
from pathlib import Path
from typing import List, Optional, Dict
from core.models import Product
from core.config import settings

logger = logging.getLogger(__name__)


class ProductCatalog:
    """Loads and provides access to the product catalog."""

    REQUIRED_COLUMNS = ['product_id', 'name', 'category', 'brand', 'price', 'description']

    def __init__(self, catalog_path: Optional[str] = None):
        """Initialize catalog with optional custom path."""
        if catalog_path is None:
            catalog_path = str(Path(settings.data_path) / settings.product_catalog)

        self._catalog_path = catalog_path
        self._products: List[Product] = []
        self._products_by_id: Dict[int, Product] = {}
        self._products_by_category: Dict[str, List[Product]] = {}

        self._load_catalog()

    def _load_catalog(self) -> None:
        """Load and parse product catalog from CSV."""
        try:
            df = pd.read_csv(self._catalog_path)
        except FileNotFoundError as e:
            logger.error(f"Product catalog file not found: {self._catalog_path}")
            raise FileNotFoundError(f"Product catalog file not found: {self._catalog_path}") from e

        # Validate required columns
        missing_columns = [col for col in self.REQUIRED_COLUMNS if col not in df.columns]
        if missing_columns:
            logger.error(f"Missing required columns: {missing_columns}")
            raise KeyError(f"Missing required columns in product catalog: {missing_columns}")

        # Use to_dict('records') for better performance than iterrows()
        records = df.to_dict('records')

        for row in records:
            try:
                # Parse specifications string into dict
                specs = self._parse_specifications(row.get('specifications', ''))

                # Parse features from comma-separated string
                features = self._parse_features(row.get('features', ''))

                product = Product(
                    product_id=int(row['product_id']),
                    name=str(row['name']),
                    category=str(row['category']),
                    brand=str(row['brand']),
                    price=int(row['price']),
                    description=str(row['description']),
                    specifications=specs,
                    features=features,
                    rating=float(row.get('rating', 0)),
                    stock_count=int(row.get('stock_count', 0))
                )

                self._products.append(product)
                self._products_by_id[product.product_id] = product

                # Index by category
                if product.category not in self._products_by_category:
                    self._products_by_category[product.category] = []
                self._products_by_category[product.category].append(product)

            except (ValueError, KeyError) as e:
                logger.warning(f"Skipping invalid product row: {e}. Row data: {row}")
                continue

    def _parse_specifications(self, spec_str: str) -> Dict[str, str]:
        """Parse specifications string into dictionary.

        Expected format: "Display: 11.6-inch, Storage: 64GB, RAM: 12GB"

        Handles edge cases:
        - Empty or None strings
        - Missing colons (skips invalid entries)
        - Whitespace trimming
        - Empty keys or values (skips invalid entries)
        """
        specs = {}
        if pd.isna(spec_str) or not spec_str or not isinstance(spec_str, str):
            return specs

        # Format: "Display: 11.6-inch, Storage: 64GB, RAM: 12GB"
        parts = spec_str.split(', ')
        for part in parts:
            if ': ' not in part:
                # Skip malformed entries (no colon separator)
                continue

            key, value = part.split(': ', 1)
            key = key.strip()
            value = value.strip()

            # Skip empty keys or values
            if not key or not value:
                continue

            specs[key] = value

        return specs

    def _parse_features(self, features_str: str) -> List[str]:
        """Parse comma-separated features string."""
        if pd.isna(features_str) or not features_str:
            return []
        return [f.strip() for f in features_str.split(',')]

    def get_products(self, category: Optional[str] = None) -> List[Product]:
        """Get all products, optionally filtered by category."""
        if category is None:
            return self._products.copy()
        return self._products_by_category.get(category, []).copy()

    def get_by_id(self, product_id: int) -> Optional[Product]:
        """Get product by ID."""
        return self._products_by_id.get(product_id)

    def search(self, query: str, limit: int = 20) -> List[Product]:
        """Fuzzy text search on name, description, features."""
        query_lower = query.lower()
        scored = []

        for product in self._products:
            score = 0
            if query_lower in product.name.lower():
                score += 10
            if query_lower in product.description.lower():
                score += 5
            for feature in product.features:
                if query_lower in feature.lower():
                    score += 3
            for spec_value in product.specifications.values():
                if query_lower in spec_value.lower():
                    score += 2

            if score > 0:
                scored.append((product, score))

        # Sort by score and return top N
        scored.sort(key=lambda x: x[1], reverse=True)
        return [p for p, _ in scored[:limit]]

    @property
    def count(self) -> int:
        """Total number of products."""
        return len(self._products)

    @property
    def categories(self) -> List[str]:
        """Available categories."""
        return list(self._products_by_category.keys())

    @property
    def loaded(self) -> bool:
        """Check if catalog is loaded with products."""
        return len(self._products) > 0
