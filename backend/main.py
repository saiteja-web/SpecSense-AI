"""
FastAPI Main Application - SpecSense AI Recommendation API.

Main entry point for the product recommendation system.
Integrates all services: Parser, Matcher, Explainer, Gap Detector.
"""

import logging
from contextlib import asynccontextmanager
from typing import List, Optional

import uvicorn
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from core.config import settings
from core.models import Product, ExtractedConstraints, RecommendationResponse
from data.products import ProductCatalog
from data.reviews import ReviewEnricher
from services.parser import ParserService
from services.matcher import MatcherService
from services.explainer import ExplainerService
from services.gap_detector import GapDetectorService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Global service instances
product_catalog: Optional[ProductCatalog] = None
parser_service: Optional[ParserService] = None
matcher_service: Optional[MatcherService] = None
explainer_service: Optional[ExplainerService] = None
gap_detector_service: Optional[GapDetectorService] = None
review_enricher: Optional[ReviewEnricher] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize services on startup, cleanup on shutdown."""
    global product_catalog, parser_service, matcher_service
    global explainer_service, gap_detector_service, review_enricher

    logger.info("Starting SpecSense AI API...")

    # Initialize services
    try:
        logger.info("Initializing ProductCatalog...")
        product_catalog = ProductCatalog()

        logger.info("Initializing ParserService...")
        parser_service = ParserService()

        logger.info("Initializing MatcherService...")
        matcher_service = MatcherService()

        logger.info("Initializing ExplainerService...")
        explainer_service = ExplainerService()

        logger.info("Initializing GapDetectorService...")
        gap_detector_service = GapDetectorService()

        logger.info("Initializing ReviewEnricher...")
        review_enricher = ReviewEnricher()

        logger.info("All services initialized successfully")

    except Exception as e:
        logger.error(f"Failed to initialize services: {e}")
        raise

    yield

    # Cleanup
    logger.info("Shutting down SpecSense AI API...")


# Create FastAPI app
app = FastAPI(
    title="SpecSense AI",
    description="AI-powered product recommendations with explainable matching",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response Models
class RecommendRequest(BaseModel):
    """Request model for recommendation endpoint."""
    query: str = Field(..., description="Natural language product preference query")
    category: Optional[str] = Field(None, description="Optional category filter (Smartphone, Laptop)")
    max_results: int = Field(5, ge=1, le=20, description="Maximum number of recommendations")


class ParseDebugRequest(BaseModel):
    """Request model for parse-debug endpoint."""
    query: str = Field(..., description="Query to parse for constraints")


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    catalog_loaded: bool
    services_ready: bool


# Endpoints
@app.get("/api/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="ok",
        catalog_loaded=product_catalog is not None and product_catalog.loaded,
        services_ready=all([
            parser_service is not None,
            matcher_service is not None,
            explainer_service is not None,
            gap_detector_service is not None,
            review_enricher is not None
        ])
    )


@app.post(
    "/api/parse-debug",
    response_model=ExtractedConstraints,
    tags=["Debug"]
)
async def parse_debug(request: ParseDebugRequest):
    """
    Debug endpoint to see parsed constraints from a query.

    Useful for testing and understanding how queries are interpreted.
    """
    if not parser_service:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Parser service not initialized"
        )

    try:
        constraints = await parser_service.parse_query(request.query, None)
        return constraints
    except Exception as e:
        logger.error(f"Parse error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to parse query: {str(e)}"
        )


@app.post(
    "/api/recommend",
    response_model=RecommendationResponse,
    tags=["Recommendations"]
)
async def recommend(request: RecommendRequest):
    """
    Main recommendation endpoint.

    Process:
    1. Parse natural language query to extract constraints
    2. Match products against constraints
    3. Generate explanations
    4. Detect gaps if no perfect matches
    5. Return ranked recommendations

    Example query:
    "I want a smartphone under ₹50k with good camera for photography"
    """
    if not all([parser_service, matcher_service, explainer_service,
                gap_detector_service, product_catalog, review_enricher]):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Services not fully initialized"
        )

    try:
        # Step 1: Parse query
        logger.info(f"Parsing query: {request.query}")
        constraints = await parser_service.parse_query(
            request.query,
            request.category
        )

        # Override category if explicitly provided
        if request.category:
            constraints.inferred_category = request.category

        # Step 2: Get products
        products = product_catalog.get_products()
        logger.info(f"Loaded {len(products)} products from catalog")

        # Filter by category if specified
        if constraints.inferred_category:
            products = [
                p for p in products
                if p.category.lower() == constraints.inferred_category.lower()
            ]
            logger.info(f"Filtered to {len(products)} {constraints.inferred_category} products")

        if not products:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No products found for category: {constraints.inferred_category}"
            )

        # Step 3: Match products
        logger.info("Matching products against constraints...")
        recommendations, total_candidates = matcher_service.match_products(
            products,
            constraints,
            max_results=request.max_results
        )

        # Step 4: Handle gaps
        has_gaps = False
        gap_explanation = None

        if not recommendations:
            logger.info("No matches found, using gap detector...")
            recommendations, gap_explanation, _ = gap_detector_service.find_closest_alternatives(
                products,
                constraints,
                max_results=request.max_results
            )
            has_gaps = True
        elif settings.enable_gap_detection:
            # Check if we should suggest more options
            # (Simple heuristic: if match scores are low, use gap detector)
            avg_score = sum(r.match_score for r in recommendations) / len(recommendations)
            if avg_score < 0.6:
                logger.info(f"Low match scores (avg: {avg_score:.2f}), enriching with gap detection...")
                gap_explanation = (
                    "Perfect matches weren't found. "
                    "These are the closest alternatives available."
                )
                has_gaps = True

        # Step 5: Enrich with explanations
        if settings.enable_review_enrichment and recommendations:
            logger.info("Enriching recommendations with explanations...")
            products_dict = {p.product_id: p for p in product_catalog.get_products()}

            recommendations = explainer_service.enrich_recommendations(
                recommendations,
                products_dict,
                constraints
            )

        # Step 6: Add review snippets
        if settings.enable_review_enrichment and recommendations:
            for rec in recommendations:
                product = product_catalog.get_by_id(rec.product_id)
                if product:
                    rec.review_snippet = review_enricher.get_review_snippet(product)

        # Build response
        response = RecommendationResponse(
            query=request.query,
            recommendations=recommendations,
            has_gaps=has_gaps,
            gap_explanation=gap_explanation,
            extracted_constraints=constraints,
            total_candidates=total_candidates
        )

        logger.info(f"Returning {len(recommendations)} recommendations")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Recommendation error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate recommendations: {str(e)}"
        )


@app.get("/api/products/{product_id}", response_model=Product, tags=["Products"])
async def get_product(product_id: int):
    """Get product details by ID."""
    if not product_catalog:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Product catalog not initialized"
        )

    product = product_catalog.get_by_id(product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product not found: {product_id}"
        )

    return product


@app.get("/api/products", response_model=List[Product], tags=["Products"])
async def list_products(category: Optional[str] = None, limit: int = 100):
    """
    List all products with optional category filter.

    Useful for browsing the catalog and understanding available products.
    """
    if not product_catalog:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Product catalog not initialized"
        )

    products = product_catalog.get_products()

    if category:
        products = [p for p in products if p.category.lower() == category.lower()]

    return products[:limit]


# Run server
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True,
        log_level="info"
    )
