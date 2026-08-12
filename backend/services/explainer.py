"""
Explainer Service - Generate human-readable explanations for product recommendations.

Uses Gemini AI to create context-aware, personalized explanations for why
specific products match user preferences.
"""

import json
import logging
import google.generativeai as genai
from typing import List, Dict, Optional

from core.models import Product, ExtractedConstraints, Recommendation
from core.config import settings

# Configure Gemini at module level
genai.configure(api_key=settings.gemini_api_key)

logger = logging.getLogger(__name__)


class ExplainerService:
    """
    Generate explanations for product matches using Gemini.

    Creates context-aware explanations that:
    - Highlight relevant features
    - Address user's stated preferences
    - Explain trade-offs when gaps exist
    - Reference use case when available
    """

    def __init__(self):
        """Initialize the explainer service with Gemini client."""
        self.model = genai.GenerativeModel(settings.gemini_model)
        self.logger = logger

    def explain_match(
        self,
        product: Product,
        constraints: ExtractedConstraints,
        hard_matches: List[str],
        soft_matches: Dict[str, str],
        gaps: List[str]
    ) -> str:
        """
        Generate explanation for why this product matches the constraints.

        Args:
            product: The product being explained
            constraints: User's extracted constraints
            hard_matches: List of satisfied hard constraints
            soft_matches: Dict of matched soft preferences
            gaps: List of unmet needs

        Returns:
            Human-readable explanation (2-3 sentences)
        """
        try:
            prompt = self._build_explanation_prompt(
                product, constraints, hard_matches, soft_matches, gaps
            )

            response = self.model.generate_content(
                prompt,
                generation_config={"temperature": 0.7, "max_output_tokens": 200}
            )

            explanation = response.text.strip()

            self.logger.info(
                f"Generated explanation for {product.name}: "
                f"{len(explanation)} chars"
            )
            return explanation

        except Exception as e:
            self.logger.error(
                f"Failed to generate explanation for {product.name}: {e}"
            )
            # Return fallback explanation
            return self._generate_fallback_explanation(
                product, constraints, hard_matches, gaps
            )

    def _build_explanation_prompt(
        self,
        product: Product,
        constraints: ExtractedConstraints,
        hard_matches: List[str],
        soft_matches: Dict[str, str],
        gaps: List[str]
    ) -> str:
        """Build the prompt for explanation generation."""
        prompt = """You are a product recommendation assistant. Generate a concise, friendly explanation (2-3 sentences, max 150 words) for why this product matches the user's needs.

Product:
"""
        # Add product details
        prompt += f"- Name: {product.name}\n"
        prompt += f"- Brand: {product.brand}\n"
        prompt += f"- Price: ₹{product.price:,}\n"
        prompt += f"- Category: {product.category}\n"
        prompt += f"- Key Features: {', '.join(product.features[:5])}\n"
        prompt += f"- Description: {product.description}\n\n"

        # Add user preferences
        prompt += "User Preferences:\n"
        if constraints.budget_max:
            prompt += f"- Budget: Up to ₹{constraints.budget_max:,}\n"
        if constraints.use_case:
            prompt += f"- Use Case: {constraints.use_case}\n"
        if constraints.required_features:
            prompt += f"- Required Features: {', '.join(constraints.required_features)}\n"
        if constraints.preferred_features:
            preferred = ', '.join(constraints.preferred_features.keys())
            prompt += f"- Preferred Features: {preferred}\n"

        # Add match context
        prompt += "\nMatch Context:\n"
        if hard_matches:
            prompt += f"Satisfied Constraints:\n"
            for match in hard_matches[:3]:
                prompt += f"  - {match}\n"
        if soft_matches:
            prompt += f"Matched Preferences:\n"
            for feature, detail in list(soft_matches.items())[:3]:
                prompt += f"  - {feature}: {detail}\n"
        if gaps:
            prompt += f"Trade-offs (what's not perfect):\n"
            for gap in gaps[:2]:
                prompt += f"  - {gap}\n"

        prompt += """
Task: Write a natural, conversational explanation that:
1. Starts with why this product is a good match
2. Highlights 2-3 most relevant features/attributes
3. Acknowledges any trade-offs if gaps exist
4. Ends with a positive, helpful tone

Keep it concise (2-3 sentences). Be specific, not generic."""

        return prompt

    def _generate_fallback_explanation(
        self,
        product: Product,
        constraints: ExtractedConstraints,
        hard_matches: List[str],
        gaps: List[str]
    ) -> str:
        """
        Generate a simple fallback explanation without LLM.

        Used when Gemini API fails or is unavailable.
        """
        parts = []

        # Start with product and price
        parts.append(
            f"{product.name} (₹{product.price:,}) is a solid choice for {constraints.use_case or 'your needs'}."
        )

        # Add key features
        if product.features:
            top_features = product.features[:2]
            if len(top_features) == 1:
                parts.append(f"It offers {top_features[0]}.")
            else:
                parts.append(f"It features {top_features[0]} and {top_features[1]}.")

        # Acknowledge trade-offs
        if gaps:
            if len(gaps) == 1:
                parts.append(f"Note that it {gaps[0].lower()}.")
            else:
                parts.append(
                    f"Keep in mind: {', '.join(gaps[:2])}."
                )

        # Positive close
        parts.append(f"Overall, it's a {product.category.lower()} worth considering.")

        return " ".join(parts)

    def enrich_recommendations(
        self,
        recommendations: List[Recommendation],
        products: Dict[int, Product],
        constraints: ExtractedConstraints
    ) -> List[Recommendation]:
        """
        Enrich recommendations with AI-generated explanations.

        Args:
            recommendations: List of recommendations with basic rationales
            products: Product lookup by product_id
            constraints: User's extracted constraints

        Returns:
            Recommendations with enhanced rationales
        """
        enriched = []

        for rec in recommendations:
            product = products.get(rec.product_id)
            if not product:
                self.logger.warning(
                    f"Product {rec.product_id} not found for enrichment"
                )
                enriched.append(rec)
                continue

            # Generate new explanation
            explanation = self.explain_match(
                product,
                constraints,
                rec.hard_matches,
                rec.soft_matches,
                rec.gaps
            )

            # Create enriched recommendation
            enriched_rec = Recommendation(
                product_id=rec.product_id,
                name=rec.name,
                category=rec.category,
                price=rec.price,
                match_score=rec.match_score,
                hard_matches=rec.hard_matches,
                soft_matches=rec.soft_matches,
                gaps=rec.gaps,
                rationale=explanation,  # Replace with AI-generated
                review_snippet=rec.review_snippet
            )
            enriched.append(enriched_rec)

        self.logger.info(f"Enriched {len(enriched)} recommendations")
        return enriched

    def explain_gaps(
        self,
        constraints: ExtractedConstraints,
        missing_features: List[str],
        budget_gap: Optional[Dict[str, int]] = None
    ) -> str:
        """
        Generate explanation when no perfect match exists.

        Args:
            constraints: User's constraints
            missing_features: Features that couldn't be satisfied
            budget_gap: Optional dict with {'min': int, 'max': int} for budget mismatch

        Returns:
            Explanation of why perfect matches weren't found
        """
        try:
            prompt = self._build_gap_prompt(constraints, missing_features, budget_gap)

            response = self.model.generate_content(
                prompt,
                generation_config={"temperature": 0.7, "max_output_tokens": 150}
            )

            return response.text.strip()

        except Exception as e:
            self.logger.error(f"Failed to generate gap explanation: {e}")
            return self._generate_fallback_gap_explanation(
                constraints, missing_features, budget_gap
            )

    def _build_gap_prompt(
        self,
        constraints: ExtractedConstraints,
        missing_features: List[str],
        budget_gap: Optional[Dict[str, int]]
    ) -> str:
        """Build prompt for gap explanation."""
        prompt = "We couldn't find a perfect match. Explain why in a helpful way.\n\n"

        prompt += f"User was looking for:\n"
        prompt += f"- Category: {constraints.inferred_category or 'Not specified'}\n"
        if constraints.budget_min or constraints.budget_max:
            prompt += f"- Budget: "
            if constraints.budget_min and constraints.budget_max:
                prompt += f"₹{constraints.budget_min:,} - ₹{constraints.budget_max:,}\n"
            elif constraints.budget_min:
                prompt += f"At least ₹{constraints.budget_min:,}\n"
            else:
                prompt += f"Up to ₹{constraints.budget_max:,}\n"
        if constraints.required_features:
            prompt += f"- Required Features: {', '.join(constraints.required_features)}\n"
        if constraints.use_case:
            prompt += f"- Use Case: {constraints.use_case}\n"

        prompt += f"\nWhat we couldn't satisfy:\n"
        if missing_features:
            prompt += f"- Missing features: {', '.join(missing_features)}\n"
        if budget_gap:
            if 'min' in budget_gap:
                prompt += f"- Budget too low (minimum in catalog: ₹{budget_gap['min']:,})\n"
            if 'max' in budget_gap:
                prompt += f"- Budget too high (maximum in catalog: ₹{budget_gap['max']:,})\n"

        prompt += """
Task: Write a helpful, encouraging 1-2 sentence explanation that:
1. Acknowledges what couldn't be matched
2. Suggests adjusting expectations slightly
3. Maintains positive tone
"""

        return prompt

    def _generate_fallback_gap_explanation(
        self,
        constraints: ExtractedConstraints,
        missing_features: List[str],
        budget_gap: Optional[Dict[str, int]]
    ) -> str:
        """Generate simple gap explanation without LLM."""
        parts = []

        if budget_gap and 'min' in budget_gap:
            parts.append(
                f"The minimum price for {constraints.inferred_category or 'products'} "
                f"in this category is ₹{budget_gap['min']:,}, which is above your budget."
            )
        elif budget_gap and 'max' in budget_gap:
            parts.append(
                f"Your budget is higher than the maximum price "
                f"(₹{budget_gap['max']:,}) for available {constraints.inferred_category or 'products'}."
            )

        if missing_features:
            if parts:
                parts.append("Also,")
            parts.append(
                f"we couldn't find products with all these features: "
                f"{', '.join(missing_features)}."
            )

        if not parts:
            parts.append("We couldn't find a product matching all your criteria.")

        parts.append("Consider relaxing some requirements to see more options.")

        return " ".join(parts)
