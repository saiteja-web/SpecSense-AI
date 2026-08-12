from typing import Optional
from core.models import Product


class ReviewEnricher:
    """Enriches products with review/context snippets."""

    def enrich_product(self, product: Product) -> Optional[str]:
        """Generate a review snippet for a product.

        For MVP: Generate snippet based on rating + top features.
        Extensible for: external review API, scraped reviews, etc.
        """
        # Handle null/zero ratings - no reviews yet
        if product.rating is None or product.rating == 0.0:
            return "No reviews yet"

        if product.rating >= 4.5:
            rating_desc = "Excellent"
        elif product.rating >= 4.0:
            rating_desc = "Very Good"
        elif product.rating >= 3.5:
            rating_desc = "Good"
        elif product.rating >= 3.0:
            rating_desc = "Average"
        else:
            rating_desc = "Below Average"

        # Get top 2 features for context
        top_features = product.features[:2] if len(product.features) >= 2 else product.features
        features_text = ", ".join(top_features) if top_features else "standard features"

        snippet = f"Rated {product.rating}/5 by customers ({rating_desc}). Notable for: {features_text}."
        return snippet

    def batch_enrich(self, products: list) -> dict:
        """Enrich multiple products, return mapping of product_id -> snippet."""
        snippets = {}
        for product in products:
            snippets[product.product_id] = self.enrich_product(product)
        return snippets

    def get_review_snippet(self, product: Product) -> Optional[str]:
        """Get review snippet for a product (alias for enrich_product)."""
        return self.enrich_product(product)
