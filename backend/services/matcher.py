"""
Matcher Service - Hybrid product matching engine.

Implements two-stage matching:
1. Hard filters (budget, required features, brands, category)
2. Soft scoring (preferred features weighted by importance)
"""

from typing import List, Dict, Tuple, Set
import logging

from core.models import (
    Product,
    ExtractedConstraints,
    Recommendation
)

logger = logging.getLogger(__name__)


class MatcherService:
    """
    Hybrid product matcher combining hard filters with soft preference scoring.

    Matching Process:
    1. Apply hard filters (budget, required features, excluded brands, category)
    2. Score remaining products on soft preferences (preferred features)
    3. Generate match breakdown (hard_matches, soft_matches, gaps)
    4. Return ranked recommendations
    """

    def __init__(self):
        """Initialize the matcher service."""
        self.logger = logger

    def match_products(
        self,
        products: List[Product],
        constraints: ExtractedConstraints,
        max_results: int = 5
    ) -> Tuple[List[Recommendation], int]:
        """
        Match products against constraints and return ranked recommendations.

        Args:
            products: List of available products from catalog
            constraints: Extracted constraints from parser
            max_results: Maximum number of recommendations to return

        Returns:
            Tuple of (ranked recommendations, total candidates filtered)
        """
        self.logger.info(
            f"Starting matching for {len(products)} products, "
            f"constraints: budget={constraints.budget_min}-{constraints.budget_max}, "
            f"category={constraints.inferred_category}"
        )

        # Step 1: Apply hard filters
        filtered = self._apply_hard_filters(products, constraints)
        self.logger.info(f"Hard filters: {len(products)} -> {len(filtered)} products")

        # Step 2: Score and rank by soft preferences
        scored = self._score_and_rank(filtered, constraints)

        # Step 3: Generate recommendations with breakdown
        recommendations = [
            self._create_recommendation(product, constraints, score)
            for product, score in scored[:max_results]
        ]

        return recommendations, len(filtered)

    def _apply_hard_filters(
        self,
        products: List[Product],
        constraints: ExtractedConstraints
    ) -> List[Product]:
        """
        Apply hard filter constraints.

        Filters on:
        - Budget range (if specified)
        - Required features (must all be present)
        - Excluded brands (brand must not be in list)
        - Category (if specified in constraints)
        """
        filtered = products

        # Budget filter
        if constraints.budget_min is not None:
            filtered = [p for p in filtered if p.price >= constraints.budget_min]
        if constraints.budget_max is not None:
            filtered = [p for p in filtered if p.price <= constraints.budget_max]

        # Required features filter - must have ALL required features
        if constraints.required_features:
            filtered = [
                p for p in filtered
                if self._has_required_features(p, constraints.required_features)
            ]

        # Excluded brands filter
        if constraints.excluded_brands:
            excluded_lower = {b.lower() for b in constraints.excluded_brands}
            filtered = [p for p in filtered if p.brand.lower() not in excluded_lower]

        # Category filter
        if constraints.inferred_category:
            filtered = [
                p for p in filtered
                if p.category.lower() == constraints.inferred_category.lower()
            ]

        return filtered

    def _has_required_features(self, product: Product, required: List[str]) -> bool:
        """
        Check if product has all required features.

        Features are checked against:
        - product.features list
        - product.specifications keys and values
        - product.description text
        """
        product_text = self._get_searchable_text(product)
        required_lower = [r.lower() for r in required]

        return all(
            any(req in item.lower() for item in product_text)
            for req in required_lower
        )

    def _get_searchable_text(self, product: Product) -> Set[str]:
        """Get all searchable text from product (features, specs, description)."""
        text = set()

        # Add features
        text.update(product.features)

        # Add specifications keys and values
        for key, value in product.specifications.items():
            text.add(key)
            text.add(value)

        # Add description words
        text.update(product.description.lower().split())

        return text

    def _score_and_rank(
        self,
        products: List[Product],
        constraints: ExtractedConstraints
    ) -> List[Tuple[Product, float]]:
        """
        Score products based on soft preferences and return ranked list.

        Scoring combines:
        - Preferred feature matches (weighted by importance)
        - Hard constraint satisfaction (already filtered, affects score)
        - Category match bonus
        """
        if not constraints.preferred_features:
            # No preferences - return all with equal score
            return [(p, 0.5) for p in products]

        scored = []
        for product in products:
            score = self._calculate_match_score(product, constraints)
            scored.append((product, score))

        # Sort by score descending
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored

    def _calculate_match_score(
        self,
        product: Product,
        constraints: ExtractedConstraints
    ) -> float:
        """
        Calculate overall match score (0-1) for a product.

        Score components:
        - Hard constraint satisfaction (budget fit, category match)
        - Preferred feature matches (weighted by importance)
        """
        score = 0.0
        weights_sum = 0.0

        # Budget fit score (0.3 weight)
        if constraints.budget_min or constraints.budget_max:
            budget_score = self._calculate_budget_fit(product.price, constraints)
            score += budget_score * 0.3
            weights_sum += 0.3

        # Category match bonus (0.1 weight)
        if constraints.inferred_category:
            category_match = product.category.lower() == constraints.inferred_category.lower()
            score += (1.0 if category_match else 0.0) * 0.1
            weights_sum += 0.1

        # Preferred features (0.6 weight)
        if constraints.preferred_features:
            feature_score = self._calculate_feature_match(
                product, constraints.preferred_features
            )
            score += feature_score * 0.6
            weights_sum += 0.6
        elif weights_sum == 0:
            # No constraints specified - neutral score
            return 0.5

        # Normalize by total weights used
        return score / weights_sum if weights_sum > 0 else 0.5

    def _calculate_budget_fit(
        self,
        price: int,
        constraints: ExtractedConstraints
    ) -> float:
        """
        Calculate how well price fits budget (0-1).

        Returns 1.0 if within budget, decreasing score if outside range.
        """
        if constraints.budget_min and price < constraints.budget_min:
            # Under budget - penalize proportionally
            if constraints.budget_max:
                range_size = constraints.budget_max - constraints.budget_min
                if range_size > 0:
                    return max(0.0, 1.0 - (constraints.budget_min - price) / range_size)
            return 0.5

        if constraints.budget_max and price > constraints.budget_max:
            # Over budget - penalize proportionally
            if constraints.budget_min:
                range_size = constraints.budget_max - constraints.budget_min
                if range_size > 0:
                    return max(0.0, 1.0 - (price - constraints.budget_max) / range_size)
            return 0.3

        return 1.0

    def _calculate_feature_match(
        self,
        product: Product,
        preferred_features: Dict[str, float]
    ) -> float:
        """
        Calculate feature match score based on weighted preferences.

        Args:
            product: Product to score
            preferred_features: Feature -> importance (0-1) mapping

        Returns:
            Match score (0-1)
        """
        product_text = self._get_searchable_text(product)
        total_importance = sum(preferred_features.values())

        if total_importance == 0:
            return 0.5

        matched_importance = 0.0

        for feature, importance in preferred_features.items():
            feature_lower = feature.lower()
            # Check if feature exists in product
            if any(feature_lower in item.lower() for item in product_text):
                matched_importance += importance

        return matched_importance / total_importance

    def _create_recommendation(
        self,
        product: Product,
        constraints: ExtractedConstraints,
        score: float
    ) -> Recommendation:
        """
        Create a Recommendation object with detailed match breakdown.
        """
        # Determine hard matches
        hard_matches = []

        # Budget match
        budget_ok = True
        if constraints.budget_min and product.price >= constraints.budget_min:
            hard_matches.append(f"Within minimum budget (₹{product.price:,} >= ₹{constraints.budget_min:,})")
        elif constraints.budget_min:
            budget_ok = False
            hard_matches.append(f"Below minimum budget (₹{product.price:,} < ₹{constraints.budget_min:,})")

        if constraints.budget_max and product.price <= constraints.budget_max:
            hard_matches.append(f"Within maximum budget (₹{product.price:,} <= ₹{constraints.budget_max:,})")
        elif constraints.budget_max:
            budget_ok = False
            hard_matches.append(f"Exceeds maximum budget (₹{product.price:,} > ₹{constraints.budget_max:,})")

        if budget_ok and (constraints.budget_min or constraints.budget_max):
            hard_matches.append("Fits budget constraints")

        # Required features match
        for feature in constraints.required_features:
            if self._has_required_features(product, [feature]):
                hard_matches.append(f"Has required feature: {feature}")

        # Excluded brands
        if constraints.excluded_brands and product.brand.lower() not in {b.lower() for b in constraints.excluded_brands}:
            hard_matches.append("Not in excluded brands")

        # Category match
        if constraints.inferred_category and product.category.lower() == constraints.inferred_category.lower():
            hard_matches.append(f"Matches category: {constraints.inferred_category}")

        # Determine soft matches
        soft_matches = {}
        product_text = self._get_searchable_text(product)

        for feature, importance in constraints.preferred_features.items():
            feature_lower = feature.lower()
            if any(feature_lower in item.lower() for item in product_text):
                soft_matches[feature] = f"Present (importance: {importance:.2f})"

        # Determine gaps
        gaps = []

        # Missing required features (shouldn't happen due to filtering)
        for feature in constraints.required_features:
            if not self._has_required_features(product, [feature]):
                gaps.append(f"Missing required feature: {feature}")

        # Missing preferred features
        for feature in constraints.preferred_features:
            feature_lower = feature.lower()
            if not any(feature_lower in item.lower() for item in product_text):
                gaps.append(f"Missing preferred feature: {feature}")

        # Generate rationale
        rationale = self._generate_rationale(product, constraints, hard_matches, soft_matches)

        return Recommendation(
            product_id=product.product_id,
            name=product.name,
            category=product.category,
            price=product.price,
            match_score=score,
            hard_matches=hard_matches,
            soft_matches=soft_matches,
            gaps=gaps,
            rationale=rationale,
            review_snippet=None  # Will be populated by review enrichment
        )

    def _generate_rationale(
        self,
        product: Product,
        constraints: ExtractedConstraints,
        hard_matches: List[str],
        soft_matches: Dict[str, str]
    ) -> str:
        """
        Generate human-readable rationale for why this product was recommended.
        """
        parts = []

        # Start with key attributes
        parts.append(f"{product.name} is a {product.category.lower()} by {product.brand}")

        # Add pricing context
        if constraints.budget_max or constraints.budget_min:
            if constraints.budget_max and product.price <= constraints.budget_max:
                parts.append(f"that fits your budget of ₹{constraints.budget_max:,}")
            elif constraints.budget_min and product.price >= constraints.budget_min:
                parts.append(f"priced at ₹{product.price:,}")

        # Add feature highlights
        if soft_matches:
            top_features = list(soft_matches.keys())[:3]
            if len(top_features) == 1:
                parts.append(f"with {top_features[0]}")
            elif len(top_features) == 2:
                parts.append(f"with {top_features[0]} and {top_features[1]}")
            elif len(top_features) >= 3:
                parts.append(f"with {', '.join(top_features[:-1])}, and {top_features[-1]}")

        # Add use case context if available
        if constraints.use_case:
            parts.append(f"suitable for {constraints.use_case}")

        # Combine into coherent sentence
        return ". ".join(p.capitalize() for p in parts) + "."
