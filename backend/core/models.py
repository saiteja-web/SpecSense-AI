from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Tuple


class UserQuery(BaseModel):
    """Input model for recommendation requests."""

    query: str = Field(..., description="Natural language product preference query")
    user_id: Optional[str] = Field(None, description="Optional user ID for personalization")
    category: Optional[str] = Field(None, description="Optional category filter (Smartphone, Laptop)")
    max_results: int = Field(5, ge=1, le=20, description="Maximum number of recommendations")


class ExtractedConstraints(BaseModel):
    """Structured constraints extracted from natural language query."""

    # Hard constraints (must match)
    budget_min: Optional[int] = Field(None, description="Minimum budget in rupees")
    budget_max: Optional[int] = Field(None, description="Maximum budget in rupees")
    required_features: List[str] = Field(default_factory=list, description="Required features")
    excluded_brands: List[str] = Field(default_factory=list, description="Brands to exclude")

    # Soft preferences (scored)
    preferred_features: Dict[str, float] = Field(
        default_factory=dict,
        description="Feature importance scores (0-1)"
    )

    # Context
    inferred_category: Optional[str] = Field(None, description="Category inferred from query")
    use_case: Optional[str] = Field(None, description="Inferred use case")


class Product(BaseModel):
    """Product model from catalog."""

    product_id: int
    name: str
    category: str
    brand: str
    price: int
    description: str
    specifications: Dict[str, str] = Field(default_factory=dict)
    features: List[str] = Field(default_factory=list)
    rating: float = 0.0
    stock_count: int = 0


class Recommendation(BaseModel):
    """Single product recommendation with explanation."""

    product_id: int
    name: str
    category: str
    price: int
    match_score: float = Field(..., ge=0, le=1, description="Overall match score (0-1)")
    hard_matches: List[str] = Field(default_factory=list, description="Constraints satisfied")
    soft_matches: Dict[str, str] = Field(default_factory=dict, description="Preference -> how met")
    gaps: List[str] = Field(default_factory=list, description="Unmet needs")
    rationale: str = Field(..., description="Why this product was recommended")
    review_snippet: Optional[str] = Field(None, description="Customer review snippet")


class RecommendationResponse(BaseModel):
    """Complete recommendation response."""

    query: str
    recommendations: List[Recommendation]
    has_gaps: bool = Field(
        default=False,
        description="True if no perfect match found, alternatives shown"
    )
    gap_explanation: Optional[str] = Field(None, description="Explanation of gaps")
    extracted_constraints: ExtractedConstraints
    total_candidates: int = Field(..., description="Total products considered")
