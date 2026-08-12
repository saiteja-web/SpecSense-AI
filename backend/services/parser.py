import json
import logging
import google.generativeai as genai
from typing import Optional
from backend.core.config import settings
from backend.core.models import ExtractedConstraints

# Configure Gemini once at module level
genai.configure(api_key=settings.gemini_api_key)

logger = logging.getLogger(__name__)


class ParserService:
    """Extracts structured constraints from natural language queries using Gemini."""

    def __init__(self):
        """Initialize parser with Gemini client."""
        self.model = genai.GenerativeModel(settings.gemini_model)
        self._system_prompt = self._build_system_prompt()

    def _build_system_prompt(self) -> str:
        """Build system prompt for constraint extraction."""
        return """You are a product intent extractor. Your job is to extract structured constraints from natural language product preference queries.

EXTRACT THE FOLLOWING:
1. Budget constraints (min/max in rupees)
2. Required features (must-have features)
3. Excluded brands (brands to avoid)
4. Preferred features with importance scores (0.0-1.0)
5. Inferred category (Smartphone or Laptop)
6. Use case (gaming, travel, professional, etc.)

EXAMPLES:
Query: "lightweight laptop under 50000 for travel"
{
  "budget_max": 50000,
  "inferred_category": "Laptop",
  "use_case": "travel",
  "preferred_features": {"lightweight": 0.9}
}

Query: "gaming phone under 30000 with good camera"
{
  "budget_max": 30000,
  "inferred_category": "Smartphone",
  "use_case": "gaming",
  "preferred_features": {"good camera": 0.8, "gaming": 0.9}
}

Query: "laptop for coding, not dell, budget 40000 to 60000"
{
  "budget_min": 40000,
  "budget_max": 60000,
  "inferred_category": "Laptop",
  "use_case": "coding",
  "excluded_brands": ["Dell"],
  "preferred_features": {"coding": 0.9}
}

Respond ONLY with valid JSON. No markdown formatting."""

    async def parse_query(
        self,
        query: str,
        category_hint: Optional[str] = None
    ) -> ExtractedConstraints:
        """Parse natural language query into structured constraints.

        Args:
            query: Natural language product preference query
            category_hint: Optional category hint to guide parsing

        Returns:
            ExtractedConstraints with parsed information
        """
        prompt = self._system_prompt + f"\n\nQuery: \"{query}\"\n"

        if category_hint:
            prompt += f"Category Hint: {category_hint}\n"

        prompt += "Respond with JSON only:"

        try:
            response = await self.model.generate_content_async(prompt)
            response_text = response.text.strip()

            # Clean response (remove markdown if present)
            if response_text.startswith('```'):
                response_text = response_text.strip('```json').strip('```').strip()

            # Parse JSON and create ExtractedConstraints
            data = json.loads(response_text)

            return ExtractedConstraints(
                budget_min=data.get('budget_min'),
                budget_max=data.get('budget_max'),
                required_features=data.get('required_features', []),
                excluded_brands=[b.strip() for b in data.get('excluded_brands', [])],
                preferred_features=data.get('preferred_features', {}),
                inferred_category=data.get('inferred_category') or category_hint,
                use_case=data.get('use_case')
            )

        except (json.JSONDecodeError, Exception) as e:
            # Log error for debugging while falling back gracefully
            logger.error(f"Failed to parse query: {query}. Error: {e}")
            # Fallback: return empty constraints
            return ExtractedConstraints(
                inferred_category=category_hint,
                use_case=None
            )

    def parse_query_sync(
        self,
        query: str,
        category_hint: Optional[str] = None
    ) -> ExtractedConstraints:
        """Synchronous wrapper for parse_query.

        WARNING: This method should ONLY be called from synchronous contexts.
        Do not call this method from within an already-running async context
        (e.g., inside an async function or event loop), as asyncio.run() cannot
        be called when an event loop is already running. For async contexts,
        use the async parse_query method directly.

        Args:
            query: Natural language product preference query
            category_hint: Optional category hint to guide parsing

        Returns:
            ExtractedConstraints with parsed information
        """
        import asyncio
        return asyncio.run(self.parse_query(query, category_hint))
