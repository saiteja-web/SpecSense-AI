"""
Gap Detector Service - Find closest alternatives when no perfect match exists.

Identifies when user constraints cannot be fully satisfied and provides
the best available alternatives with explanations of what had to be relaxed.
"""

import logging
from typing import List, Tuple, Dict, Optional

from core.models import Product, ExtractedConstraints, Recommendation
from services.matcher import MatcherService

logger = logging.getLogger(__name__)


class GapDetectorService:
    """
    Find closest alternatives when perfect matches don't exist.

    Strategy:
    1. Try relaxing constraints iteratively
    2. Prioritize relaxing less important constraints first
    3. Return best available alternatives with gap explanation
    """

    # Priority order for relaxing constraints (lower = relaxed first)
    RELAXATION_PRIORITY = {
        "preferred_features": 1,  # Soft preferences - always relax first
        "budget_max": 2,          # Maximum budget
        "required_features": 3,   # Required features
        "excluded_brands": 4,     # Excluded brands
        "budget_min": 5,          # Minimum budget
    }

    def __init__(self):
        """Initialize the gap detector service."""
        self.matcher = MatcherService()
        self.logger = logger

    def find_closest_alternatives(
        self,
        products: List[Product],
        constraints: ExtractedConstraints,
        max_results: int = 5,
        max_iterations: int = 10
    ) -> Tuple[List[Recommendation], str, List[str]]:
        """
        Find closest alternatives when no perfect match exists.

        Args:
            products: All available products
            constraints: User's constraints (may be impossible to satisfy)
            max_results: Maximum recommendations to return
            max_iterations: Maximum constraint relaxation attempts

        Returns:
            Tuple of (recommendations, gap_explanation, relaxed_constraints)
        """
        self.logger.info(
            f"Starting gap detection for {len(products)} products, "
            f"max_iterations={max_iterations}"
        )

        # Try original constraints first
        recommendations, total = self.matcher.match_products(
            products, constraints, max_results
        )

        if recommendations and total > 0:
            # Found matches - no gap
            return (
                recommendations,
                "",
                []
            )

        # No matches found - start relaxation
        self.logger.info("No matches found, starting constraint relaxation")

        for iteration in range(max_iterations):
            relaxed_constraints, relaxed_items = self._relax_constraints(
                constraints, iteration
            )

            self.logger.debug(
                f"Iteration {iteration}: Trying with relaxed constraints: "
                f"{relaxed_items}"
            )

            recommendations, total = self.matcher.match_products(
                products, relaxed_constraints, max_results
            )

            if recommendations and total > 0:
                # Found alternatives with relaxed constraints
                gap_explanation = self._generate_gap_explanation(
                    constraints, relaxed_items
                )

                self.logger.info(
                    f"Found {len(recommendations)} alternatives after "
                    f"relaxing: {relaxed_items}"
                )

                return recommendations, gap_explanation, relaxed_items

        # Last resort: return top products by price/rating
        self.logger.warning(
            "Could not find alternatives through relaxation, "
            "returning fallback recommendations"
        )
        return self._get_fallback_recommendations(
            products, constraints, max_results
        )

    def _relax_constraints(
        self,
        constraints: ExtractedConstraints,
        iteration: int
    ) -> Tuple[ExtractedConstraints, List[str]]:
        """
        Generate relaxed version of constraints based on iteration number.

        Uses a priority-based relaxation strategy:
        - Iteration 0-1: Remove preferred features
        - Iteration 2-3: Increase budget_max by 20%
        - Iteration 4-5: Remove required features one at a time
        - Iteration 6-7: Remove excluded brands
        - Iteration 8+: Remove budget_min
        """
        relaxed_items = []
        relaxed = ExtractedConstraints(**constraints.model_dump())

        # Calculate relaxation phase
        phase = iteration // 2  # Each constraint type gets 2 iterations
        sub_iteration = iteration % 2  # First or second pass in phase

        if phase == 0:
            # Remove preferred features
            if relaxed.preferred_features:
                relaxed.preferred_features = {}
                relaxed_items.append("preferred_features")
            else:
                # Skip this phase if no preferred features
                return self._relax_constraints(constraints, iteration + 1)

        elif phase == 1:
            # Increase budget_max
            if relaxed.budget_max is not None:
                old_budget = relaxed.budget_max
                relaxed.budget_max = int(relaxed.budget_max * 1.2)
                relaxed_items.append(f"budget_max ({old_budget:,} -> {relaxed.budget_max:,})")
            else:
                # No budget_max to relax, skip to next phase
                return self._relax_constraints(constraints, iteration + 2)

        elif phase == 2:
            # Remove required features one at a time
            if relaxed.required_features:
                if sub_iteration < len(relaxed.required_features):
                    removed = relaxed.required_features.pop(sub_iteration)
                    relaxed_items.append(f"required_feature: {removed}")
                else:
                    # All features removed, skip to next phase
                    return self._relax_constraints(constraints, iteration + 2)
            else:
                return self._relax_constraints(constraints, iteration + 2)

        elif phase == 3:
            # Remove excluded brands
            if relaxed.excluded_brands:
                relaxed.excluded_brands = []
                relaxed_items.append("excluded_brands")
            else:
                return self._relax_constraints(constraints, iteration + 2)

        elif phase >= 4:
            # Remove budget_min
            if relaxed.budget_min is not None:
                relaxed.budget_min = None
                relaxed_items.append("budget_min")
            else:
                # Nothing left to relax - return as-is
                pass

        return relaxed, relaxed_items

    def _generate_gap_explanation(
        self,
        original: ExtractedConstraints,
        relaxed_items: List[str]
    ) -> str:
        """
        Generate human-readable explanation of what was relaxed.
        """
        if not relaxed_items:
            return ""

        parts = ["We couldn't find a perfect match, so we relaxed some requirements:"]
        parts.extend(f"- {item}" for item in relaxed_items)
        parts.append("The recommendations above are the best alternatives with these relaxed criteria.")

        return "\n".join(parts)

    def _get_fallback_recommendations(
        self,
        products: List[Product],
        constraints: ExtractedConstraints,
        max_results: int
    ) -> Tuple[List[Recommendation], str, List[str]]:
        """
        Get fallback recommendations when relaxation doesn't yield results.

        Returns top products by rating within category (if specified),
        otherwise by rating across all products.
        """
        # Filter by category if specified
        filtered = products
        if constraints.inferred_category:
            filtered = [
                p for p in products
                if p.category.lower() == constraints.inferred_category.lower()
            ]

        # Sort by rating
        filtered.sort(key=lambda p: p.rating, reverse=True)

        # Create empty constraints for matcher
        empty_constraints = ExtractedConstraints(
            inferred_category=constraints.inferred_category
        )

        recommendations, _ = self.matcher.match_products(
            filtered[:max_results], empty_constraints, max_results
        )

        gap_explanation = (
            "We couldn't find products matching your specific requirements. "
            "Showing the highest-rated alternatives in this category instead."
        )

        relaxed_items = ["all_constraints"]

        return recommendations, gap_explanation, relaxed_items

    def detect_budget_gaps(
        self,
        products: List[Product],
        budget_min: Optional[int],
        budget_max: Optional[int]
    ) -> Dict[str, int]:
        """
        Analyze budget constraints against available products.

        Returns dict with 'min' (lowest price) and/or 'max' (highest price)
        if there's a gap. Empty dict if budget is viable.
        """
        if not products:
            return {}

        prices = [p.price for p in products]
        min_price = min(prices)
        max_price = max(prices)

        gaps = {}

        if budget_max is not None and min_price > budget_max:
            gaps['min'] = min_price

        if budget_min is not None and max_price < budget_min:
            gaps['max'] = max_price

        return gaps

    def detect_feature_gaps(
        self,
        products: List[Product],
        required_features: List[str]
    ) -> List[str]:
        """
        Identify which required features are unavailable in any product.

        Returns list of features that don't exist in the catalog.
        """
        if not required_features:
            return []

        # Build set of all available features
        available_features = set()
        for product in products:
            available_features.update(product.features)
            for spec_key, spec_value in product.specifications.items():
                available_features.add(spec_key)
                available_features.add(spec_value)

        # Find missing features
        missing = [
            feature for feature in required_features
            if feature.lower() not in {f.lower() for f in available_features}
        ]

        return missing

    def suggest_constraint_adjustments(
        self,
        products: List[Product],
        constraints: ExtractedConstraints
    ) -> List[str]:
        """
        Suggest specific adjustments to user constraints.

        Returns list of actionable suggestions.
        """
        suggestions = []

        # Check budget feasibility
        budget_gaps = self.detect_budget_gaps(
            products, constraints.budget_min, constraints.budget_max
        )

        if 'min' in budget_gaps:
            suggestions.append(
                f"Increase your maximum budget to at least ₹{budget_gaps['min']:,}"
            )

        if 'max' in budget_gaps:
            suggestions.append(
                f"Decrease your minimum budget - the highest priced item is ₹{budget_gaps['max']:,}"
            )

        # Check feature availability
        missing_features = self.detect_feature_gaps(
            products, constraints.required_features
        )

        for feature in missing_features:
            suggestions.append(
                f"Remove '{feature}' from required features - not available in catalog"
            )

        # Check category availability
        if constraints.inferred_category:
            category_products = [
                p for p in products
                if p.category.lower() == constraints.inferred_category.lower()
            ]
            if not category_products:
                available_categories = set(p.category for p in products)
                suggestions.append(
                    f"Try a different category - available: {', '.join(available_categories)}"
                )

        # Check excluded brands
        if constraints.excluded_brands:
            non_excluded = [
                p for p in products
                if p.brand.lower() not in {b.lower() for b in constraints.excluded_brands}
            ]
            if not non_excluded:
                suggestions.append(
                    "Consider removing some brands from your excluded list"
                )

        return suggestions
