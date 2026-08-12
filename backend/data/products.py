import pandas as pd
from pathlib import Path
from typing import List, Optional, Dict
from backend.core.models import Product
from backend.core.config import settings


class ProductCatalog:
    """Loads and provides access to the product catalog."""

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
        df = pd.read_csv(self._catalog_path)

        for _, row in df.iterrows():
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

    def _parse_specifications(self, spec_str: str) -> Dict[str, str]:
        """Parse specifications string into dictionary."""
        specs = {}
        if pd.isna(spec_str) or not spec_str:
            return specs

        # Format: "Display: 11.6-inch, Storage: 64GB, RAM: 12GB"
        parts = spec_str.split(', ')
        for part in parts:
            if ': ' in part:
                key, value = part.split(': ', 1)
                specs[key.strip()] = value.strip()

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
