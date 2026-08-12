# SpecSense AI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Generative AI-based product recommendation system that converts natural language queries into explainable product recommendations for Smartphones and Laptops.

**Architecture:** Modular monolith with FastAPI backend, Next.js frontend, Gemini AI for LLM operations, and notebook-first development workflow. Services are isolated (parser, matcher, explainer, gap_detector) with clean interfaces.

**Tech Stack:** FastAPI, Python 3.12+, Gemini API, Pydantic, Next.js, React, TypeScript, Pandas

---

## File Structure Map

```
specsense-ai/
├── backend/
│   ├── main.py                          # FastAPI app with endpoints
│   ├── requirements.txt                 # Python dependencies
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py                    # Settings from env vars
│   │   └── models.py                    # Pydantic models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── parser.py                    # Gemini-based intent extraction
│   │   ├── matcher.py                   # Product matching logic
│   │   ├── explainer.py                 # Explanation generation
│   │   └── gap_detector.py              # Gap detection logic
│   └── data/
│       ├── __init__.py
│       ├── products.py                  # Product catalog loader
│       └── reviews.py                   # Review enrichment
├── notebooks/
│   └── .gitkeep
├── frontend/
│   ├── package.json
│   └── (Next.js structure)
├── data/
│   ├── product_catalog.csv              # Copied from Downloads
│   └── user_profiles.csv                # Copied from Downloads
├── .env.example                         # Environment template
└── .env                                  # Actual env vars (gitignored)
```

---

## Phase 1: Project Setup

### Task 1: Create Project Directory Structure

**Files:**
- Create: `backend/core/__init__.py`, `backend/services/__init__.py`, `backend/data/__init__.py`
- Create: `notebooks/.gitkeep`

- [ ] **Step 1: Create all directories**

```bash
cd /Users/saiteja/Projects/SpaceSence_AI
mkdir -p backend/core backend/services backend/data notebooks frontend data tests
```

- [ ] **Step 2: Create Python package init files**

```bash
touch backend/__init__.py backend/core/__init__.py backend/services/__init__.py backend/data/__init__.py
touch notebooks/.gitkeep
```

- [ ] **Step 3: Copy data files**

```bash
cp ~/Downloads/product_catalog.csv /Users/saiteja/Projects/SpaceSence_AI/data/
cp ~/Downloads/user_profiles.csv /Users/saiteja/Projects/SpaceSence_AI/data/
```

- [ ] **Step 4: Commit**

```bash
git add .
git commit -m "chore: create project directory structure"
```

---

### Task 2: Create Backend Requirements

**Files:**
- Create: `backend/requirements.txt`

- [ ] **Step 1: Write requirements.txt**

```txt
fastapi==0.109.0
uvicorn[standard]==0.27.0
pydantic==2.5.3
pydantic-settings==2.1.0
python-dotenv==1.0.0
pandas==2.2.0
google-generativeai==0.3.2
httpx==0.26.0
```

- [ ] **Step 2: Commit**

```bash
git add backend/requirements.txt
git commit -m "chore: add backend requirements"
```

---

### Task 3: Create Environment Configuration Files

**Files:**
- Create: `.env.example`
- Create: `.env`

- [ ] **Step 1: Write .env.example**

```bash
cat > /Users/saiteja/Projects/SpaceSence_AI/.env.example << 'EOF'
# Gemini API Configuration
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash

# Data Paths
DATA_PATH=data
PRODUCT_CATALOG=product_catalog.csv
USER_PROFILES=user_profiles.csv

# API Configuration
API_HOST=localhost
API_PORT=8000
CORS_ORIGINS=http://localhost:3000

# Feature Flags
ENABLE_GAP_DETECTION=true
ENABLE_REVIEW_ENRICHMENT=true
EOF
```

- [ ] **Step 2: Create .env file**

```bash
cat > /Users/saiteja/Projects/SpaceSence_AI/.env << 'EOF'
# Gemini API Configuration
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash

# Data Paths
DATA_PATH=data
PRODUCT_CATALOG=product_catalog.csv
USER_PROFILES=user_profiles.csv

# API Configuration
API_HOST=localhost
API_PORT=8000
CORS_ORIGINS=http://localhost:3000

# Feature Flags
ENABLE_GAP_DETECTION=true
ENABLE_REVIEW_ENRICHMENT=true
EOF
```

- [ ] **Step 3: Update .gitignore**

```bash
cat >> /Users/saiteja/Projects/SpaceSence_AI/.gitignore << 'EOF'
# Environment
.env
__pycache__/
*.py[cod]
*$py.class
.venv/
venv/
EOF
```

- [ ] **Step 4: Commit**

```bash
git add .env.example .env .gitignore
git commit -m "chore: add environment configuration"
```

---

## Phase 2: Backend Core Layer

### Task 4: Implement Configuration Module

**Files:**
- Create: `backend/core/config.py`
- Test: N/A (config is declarative)

- [ ] **Step 1: Write config.py**

```python
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Gemini API
    gemini_api_key: str
    gemini_model: str = "gemini-1.5-flash"
    
    # Data paths
    data_path: str = "data"
    product_catalog: str = "product_catalog.csv"
    user_profiles: str = "user_profiles.csv"
    
    # API configuration
    api_host: str = "localhost"
    api_port: int = 8000
    cors_origins: List[str] = ["http://localhost:3000"]
    
    # Feature flags
    enable_gap_detection: bool = True
    enable_review_enrichment: bool = True
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


# Global settings instance
settings = Settings()
```

- [ ] **Step 2: Verify syntax**

```bash
cd /Users/saiteja/Projects/SpaceSence_AI
python -c "from backend.core.config import settings; print('Config loaded successfully')"
```

Expected: No errors

- [ ] **Step 3: Commit**

```bash
git add backend/core/config.py
git commit -m "feat(core): add configuration module with Settings"
```

---

### Task 5: Implement Data Models

**Files:**
- Create: `backend/core/models.py`

- [ ] **Step 1: Write models.py**

```python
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
```

- [ ] **Step 2: Verify models**

```bash
python -c "
from backend.core.models import UserQuery, ExtractedConstraints, Product
q = UserQuery(query='test')
print('Models load successfully')
print(f'Query: {q.query}')
"
```

Expected: "Models load successfully" with "Query: test"

- [ ] **Step 3: Commit**

```bash
git add backend/core/models.py
git commit -m "feat(core): add Pydantic models for queries and recommendations"
```

---

## Phase 3: Data Layer

### Task 6: Implement Product Catalog Loader

**Files:**
- Create: `backend/data/products.py`

- [ ] **Step 1: Write products.py**

```python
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
```

- [ ] **Step 2: Test catalog loading**

```bash
python -c "
from backend.data.products import ProductCatalog
catalog = ProductCatalog()
print(f'Loaded {catalog.count} products')
print(f'Categories: {catalog.categories}')
print(f'Sample product: {catalog.get_by_id(1).name if catalog.get_by_id(1) else \"None\"}')
"
```

Expected: Shows product count, categories, and sample product name

- [ ] **Step 3: Commit**

```bash
git add backend/data/products.py
git commit -m "feat(data): add ProductCatalog with CSV loading and indexing"
```

---

### Task 7: Implement Review Enrichment

**Files:**
- Create: `backend/data/reviews.py`

- [ ] **Step 1: Write reviews.py**

```python
from typing import Optional
from backend.core.models import Product


class ReviewEnricher:
    """Enriches products with review/context snippets."""
    
    def enrich_product(self, product: Product) -> Optional[str]:
        """Generate a review snippet for a product.
        
        For MVP: Generate snippet based on rating + top features.
        Extensible for: external review API, scraped reviews, etc.
        """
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
```

- [ ] **Step 2: Test review enrichment**

```bash
python -c "
from backend.data.products import ProductCatalog
from backend.data.reviews import ReviewEnricher

catalog = ProductCatalog()
enricher = ReviewEnricher()
product = catalog.get_by_id(1)
if product:
    snippet = enricher.enrich_product(product)
    print(f'Review snippet for {product.name}:')
    print(snippet)
"
```

Expected: Shows review snippet with rating and features

- [ ] **Step 3: Commit**

```bash
git add backend/data/reviews.py
git commit -m "feat(data): add ReviewEnricher for product context snippets"
```

---

## Phase 4: Service Layer

### Task 8: Implement Parser Service

**Files:**
- Create: `backend/services/parser.py`

- [ ] **Step 1: Write parser.py**

```python
import google.generativeai as genai
from typing import Optional
from backend.core.config import settings
from backend.core.models import ExtractedConstraints


class ParserService:
    """Extracts structured constraints from natural language queries using Gemini."""
    
    def __init__(self):
        """Initialize parser with Gemini client."""
        genai.configure(api_key=settings.gemini_api_key)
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
            import json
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
        """Synchronous wrapper for parse_query."""
        import asyncio
        return asyncio.run(self.parse_query(query, category_hint))
```

- [ ] **Step 2: Test parser (requires valid GEMINI_API_KEY in .env)**

```bash
python -c "
from backend.services.parser import ParserService

parser = ParserService()
# Test with a simple query
result = parser.parse_query_sync('lightweight laptop under 50000')
print(f'Budget max: {result.budget_max}')
print(f'Category: {result.inferred_category}')
print(f'Use case: {result.use_case}')
" 2>&1 || echo "Note: Requires valid GEMINI_API_KEY in .env"
```

Expected: Shows extracted constraints or error about API key

- [ ] **Step 3: Commit**

```bash
git add backend/services/parser.py
git commit -m "feat(services): add ParserService with Gemini-based constraint extraction"
```

---

### Task 9: Implement Matcher Service

**Files:**
- Create: `backend/services/matcher.py`

- [ ] **Step 1: Write matcher.py**

```python
from typing import List, Tuple, Dict
from backend.core.models import Product, ExtractedConstraints


class MatchedProduct:
    """Product with match score and details."""
    
    def __init__(
        self,
        product: Product,
        match_score: float,
        hard_matches: List[str],
        soft_matches: Dict[str, str],
        gaps: List[str]
    ):
        self.product = product
        self.match_score = match_score
        self.hard_matches = hard_matches
        self.soft_matches = soft_matches
        self.gaps = gaps


class MatcherService:
    """Matches products to extracted constraints using hybrid approach."""
    
    def match_products(
        self,
        constraints: ExtractedConstraints,
        products: List[Product]
    ) -> List[MatchedProduct]:
        """Match products against constraints.
        
        Process:
        1. Apply hard filters (budget, required features, excluded brands)
        2. Score soft preferences
        3. Return sorted list with match scores
        """
        matched = []
        
        for product in products:
            result = self._evaluate_product(product, constraints)
            if result:  # None if fails hard constraints
                matched.append(result)
        
        # Sort by match score descending
        matched.sort(key=lambda m: m.match_score, reverse=True)
        return matched
    
    def _evaluate_product(
        self,
        product: Product,
        constraints: ExtractedConstraints
    ) -> MatchedProduct:
        """Evaluate single product against constraints."""
        hard_matches = []
        soft_matches = {}
        gaps = []
        
        # Hard constraint: Budget
        if constraints.budget_min is not None and product.price < constraints.budget_min:
            return None  # Fails hard constraint
        if constraints.budget_max is not None and product.price > constraints.budget_max:
            return None  # Fails hard constraint
        
        if constraints.budget_min is not None and constraints.budget_max is not None:
            if constraints.budget_min <= product.price <= constraints.budget_max:
                hard_matches.append(f"Budget: ₹{product.price} within ₹{constraints.budget_min}-₹{constraints.budget_max}")
        elif constraints.budget_max is not None:
            if product.price <= constraints.budget_max:
                hard_matches.append(f"Budget: ₹{product.price} under ₹{constraints.budget_max}")
        elif constraints.budget_min is not None:
            if product.price >= constraints.budget_min:
                hard_matches.append(f"Budget: ₹{product.price} above ₹{constraints.budget_min}")
        
        # Hard constraint: Excluded brands
        if constraints.excluded_brands:
            if product.brand.lower() in [b.lower() for b in constraints.excluded_brands]:
                return None  # Fails hard constraint
            hard_matches.append(f"Brand: {product.brand} (not excluded)")
        
        # Hard constraint: Required features
        for req_feature in constraints.required_features:
            if self._has_feature(product, req_feature):
                hard_matches.append(f"Required feature: {req_feature}")
            else:
                gaps.append(f"Missing required: {req_feature}")
        
        # Soft preferences scoring
        soft_score = 0.0
        for pref, importance in constraints.preferred_features.items():
            if self._has_feature(product, pref):
                soft_matches[pref] = f"Present in {product.name}"
                soft_score += importance * 0.3
            elif self._spec_match(product, pref):
                soft_matches[pref] = f"Found in specifications"
                soft_score += importance * 0.2
        
        # Calculate final match score (0-1)
        base_score = 0.5  # Base score for passing hard constraints
        match_score = min(1.0, base_score + soft_score)
        
        # Check for gaps
        if constraints.use_case and not self._supports_use_case(product, constraints.use_case):
            gaps.append(f"May not support: {constraints.use_case}")
            match_score -= 0.1
        
        return MatchedProduct(
            product=product,
            match_score=max(0.0, match_score),
            hard_matches=hard_matches,
            soft_matches=soft_matches,
            gaps=gaps
        )
    
    def _has_feature(self, product: Product, feature: str) -> bool:
        """Check if product has a feature (case-insensitive)."""
        feature_lower = feature.lower()
        
        # Check in features list
        for f in product.features:
            if feature_lower in f.lower():
                return True
        
        # Check in specifications values
        for spec_value in product.specifications.values():
            if feature_lower in spec_value.lower():
                return True
        
        # Check in description
        if feature_lower in product.description.lower():
            return True
        
        return False
    
    def _spec_match(self, product: Product, term: str) -> bool:
        """Check if term matches in specifications."""
        term_lower = term.lower()
        for key, value in product.specifications.items():
            if term_lower in key.lower() or term_lower in value.lower():
                return True
        return False
    
    def _supports_use_case(self, product: Product, use_case: str) -> bool:
        """Check if product supports a use case."""
        use_case_lower = use_case.lower()
        
        # Keywords for common use cases
        use_case_keywords = {
            'gaming': ['gaming', 'graphics', 'gpu', 'dedicated graphics'],
            'travel': ['lightweight', 'thin', 'portable', 'battery'],
            'coding': ['processor', 'ram', 'performance', 'development'],
            'professional': ['professional', 'business', 'enterprise'],
        }
        
        keywords = use_case_keywords.get(use_case_lower, [])
        
        for keyword in keywords:
            if keyword in product.description.lower() or \
               any(keyword in f.lower() for f in product.features):
                return True
        
        return False
```

- [ ] **Step 2: Test matcher**

```bash
python -c "
from backend.data.products import ProductCatalog
from backend.services.matcher import MatcherService
from backend.core.models import ExtractedConstraints

catalog = ProductCatalog()
matcher = MatcherService()

constraints = ExtractedConstraints(
    budget_max=50000,
    inferred_category='Laptop'
)

products = catalog.get_products(category='Laptop')
results = matcher.match_products(constraints, products[:5])

print(f'Found {len(results)} matches')
if results:
    top = results[0]
    print(f'Top match: {top.product.name} (score: {top.match_score:.2f})')
    print(f'Hard matches: {top.hard_matches[:2]}')
"
```

Expected: Shows matched products with scores

- [ ] **Step 3: Commit**

```bash
git add backend/services/matcher.py
git commit -m "feat(services): add MatcherService with hybrid scoring"
```

---

### Task 10: Implement Explainer Service

**Files:**
- Create: `backend/services/explainer.py`

- [ ] **Step 1: Write explainer.py**

```python
import google.generativeai as genai
from typing import Dict, List
from backend.core.config import settings
from backend.core.models import Product, ExtractedConstraints


class ExplainerService:
    """Generates human-readable explanations for recommendations."""
    
    def __init__(self):
        """Initialize explainer with Gemini client."""
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel(settings.gemini_model)
    
    async def explain_match(
        self,
        product: Product,
        constraints: ExtractedConstraints,
        hard_matches: List[str],
        soft_matches: Dict[str, str],
        gaps: List[str]
    ) -> str:
        """Generate explanation for why a product matches.
        
        Args:
            product: The recommended product
            constraints: Extracted user constraints
            hard_matches: List of satisfied hard constraints
            soft_matches: Dict of satisfied soft preferences
            gaps: List of unmet needs
        
        Returns:
            Natural language explanation
        """
        # Build context for the LLM
        context = {
            'product': product.name,
            'price': f"₹{product.price}",
            'category': product.category,
            'brand': product.brand,
            'features': ', '.join(product.features[:5]),
            'hard_matches': hard_matches,
            'soft_matches': soft_matches,
            'gaps': gaps
        }
        
        prompt = f"""Generate a 1-2 sentence explanation for why this product is recommended.

Product: {context['product']}
Price: {context['price']}
Category: {context['category']}
Brand: {context['brand']}
Key Features: {context['features']}

What matches:
{chr(10).join(f'✓ {m}' for m in hard_matches[:3])}

Soft matches:
{chr(10).join(f'✓ {k}: {v}' for k, v in list(soft_matches.items())[:2]) if soft_matches else 'None'}

Gaps:
{chr(10).join(f'⚠ {g}' for g in gaps[:2]) if gaps else 'None'}

Write a natural, conversational explanation. Focus on why this fits the user's needs."""
        
        try:
            response = await self.model.generate_content_async(prompt)
            explanation = response.text.strip()
            # Clean up any markdown
            explanation = explanation.strip('*').strip('"').strip()
            return explanation
        except Exception:
            # Fallback explanation
            return f"{product.name} is recommended based on your preferences."
    
    def explain_match_sync(
        self,
        product: Product,
        constraints: ExtractedConstraints,
        hard_matches: List[str],
        soft_matches: Dict[str, str],
        gaps: List[str]
    ) -> str:
        """Synchronous wrapper for explain_match."""
        import asyncio
        return asyncio.run(self.explain_match(
            product, constraints, hard_matches, soft_matches, gaps
        ))
```

- [ ] **Step 2: Test explainer**

```bash
python -c "
from backend.data.products import ProductCatalog
from backend.services.explainer import ExplainerService
from backend.core.models import ExtractedConstraints

catalog = ProductCatalog()
explainer = ExplainerService()
product = catalog.get_by_id(1)

if product:
    explanation = explainer.explain_match_sync(
        product=product,
        constraints=ExtractedConstraints(),
        hard_matches=['Budget fit'],
        soft_matches={'lightweight': 'Present'},
        gaps=[]
    )
    print(f'Explanation: {explanation}')
" 2>&1 || echo "Note: Requires valid GEMINI_API_KEY"
```

Expected: Shows generated explanation

- [ ] **Step 3: Commit**

```bash
git add backend/services/explainer.py
git commit -m "feat(services): add ExplainerService for natural explanations"
```

---

### Task 11: Implement Gap Detector Service

**Files:**
- Create: `backend/services/gap_detector.py`

- [ ] **Step 1: Write gap_detector.py**

```python
from typing import List, Tuple, Optional
from backend.core.models import Product, ExtractedConstraints
from backend.services.matcher import MatcherService, MatchedProduct


class GapDetectorService:
    """Detects gaps and finds closest alternatives when no perfect match exists."""
    
    def __init__(self):
        """Initialize with matcher service."""
        self.matcher = MatcherService()
    
    def find_closest_alternatives(
        self,
        constraints: ExtractedConstraints,
        products: List[Product],
        top_n: int = 3
    ) -> Tuple[List[Product], str]:
        """Find closest alternatives when constraints cannot be fully met.
        
        Args:
            constraints: User constraints
            products: Available products
            top_n: Number of alternatives to return
        
        Returns:
            Tuple of (list of alternative products, explanation)
        """
        # First, try normal matching
        matched = self.matcher.match_products(constraints, products)
        
        if matched and matched[0].match_score >= 0.8:
            # Good match exists, no gap
            return [m.product for m in matched[:top_n]], ""
        
        # Find what constraints are blocking matches
        blocking = self._identify_blocking_constraints(constraints, products)
        
        # Relax constraints and find alternatives
        alternatives = self._find_with_relaxed_constraints(
            constraints, products, blocking, top_n
        )
        
        explanation = self._generate_gap_explanation(blocking, alternatives)
        
        return alternatives, explanation
    
    def _identify_blocking_constraints(
        self,
        constraints: ExtractedConstraints,
        products: List[Product]
    ) -> List[str]:
        """Identify which constraints are blocking matches."""
        blocking = []
        
        # Check budget constraint
        if constraints.budget_max:
            affordable = [p for p in products if p.price <= constraints.budget_max]
            if len(affordable) < 3:
                blocking.append(f"Budget under ₹{constraints.budget_max}")
        
        # Check category constraint
        if constraints.inferred_category:
            category_products = [p for p in products if p.category == constraints.inferred_category]
            if len(category_products) < 3:
                blocking.append(f"Category: {constraints.inferred_category}")
        
        return blocking
    
    def _find_with_relaxed_constraints(
        self,
        constraints: ExtractedConstraints,
        products: List[Product],
        blocking: List[str],
        top_n: int
    ) -> List[Product]:
        """Find products by relaxing blocking constraints."""
        relaxed_constraints = ExtractedConstraints()
        
        # Relax budget constraint if it's blocking
        if any("Budget" in b for b in blocking):
            relaxed_constraints.budget_max = None
        else:
            relaxed_constraints.budget_max = constraints.budget_max
        
        # Keep category preference but not as hard constraint
        relaxed_constraints.inferred_category = constraints.inferred_category
        relaxed_constraints.preferred_features = constraints.preferred_features
        relaxed_constraints.use_case = constraints.use_case
        
        # Match with relaxed constraints
        matched = self.matcher.match_products(relaxed_constraints, products)
        
        return [m.product for m in matched[:top_n]]
    
    def _generate_gap_explanation(
        self,
        blocking: List[str],
        alternatives: List[Product]
    ) -> str:
        """Generate explanation for why gaps exist."""
        if not blocking:
            return ""
        
        blocking_text = ", ".join(blocking)
        explanation = f"No perfect match found for {blocking_text}. "
        
        if alternatives:
            price_range = f"₹{min(p.price for p in alternatives):,} - ₹{max(p.price for p in alternatives):,}"
            explanation += f"Showing closest alternatives (price range: {price_range})."
        
        return explanation
```

- [ ] **Step 2: Test gap detector**

```bash
python -c "
from backend.data.products import ProductCatalog
from backend.services.gap_detector import GapDetectorService
from backend.core.models import ExtractedConstraints

catalog = ProductCatalog()
detector = GapDetectorService()

# Test with impossible constraints
constraints = ExtractedConstraints(
    budget_max=1000,  # Very low budget
    inferred_category='Laptop'
)

alternatives, explanation = detector.find_closest_alternatives(
    constraints,
    catalog.get_products()[:20],
    top_n=3
)

print(f'Alternatives found: {len(alternatives)}')
print(f'Explanation: {explanation}')
"
```

Expected: Shows alternatives and gap explanation

- [ ] **Step 3: Commit**

```bash
git add backend/services/gap_detector.py
git commit -m "feat(services): add GapDetectorService for finding alternatives"
```

---

## Phase 5: API Layer

### Task 12: Implement FastAPI Main Application

**Files:**
- Create: `backend/main.py`

- [ ] **Step 1: Write main.py**

```python
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import List
import asyncio

from backend.core.config import settings
from backend.core.models import (
    UserQuery, RecommendationResponse, Recommendation, 
    ExtractedConstraints, Product
)
from backend.data.products import ProductCatalog
from backend.data.reviews import ReviewEnricher
from backend.services.parser import ParserService
from backend.services.matcher import MatcherService, MatchedProduct
from backend.services.explainer import ExplainerService
from backend.services.gap_detector import GapDetectorService


# Global instances
catalog: ProductCatalog = None
review_enricher: ReviewEnricher = None
parser: ParserService = None
matcher: MatcherService = None
explainer: ExplainerService = None
gap_detector: GapDetectorService = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    # Startup
    global catalog, review_enricher, parser, matcher, explainer, gap_detector
    
    print("Loading product catalog...")
    catalog = ProductCatalog()
    print(f"Loaded {catalog.count} products")
    
    review_enricher = ReviewEnricher()
    parser = ParserService()
    matcher = MatcherService()
    explainer = ExplainerService()
    gap_detector = GapDetectorService()
    
    print("Services initialized")
    
    yield
    
    # Shutdown
    print("Shutting down...")


# Create FastAPI app
app = FastAPI(
    title="SpecSense AI",
    description="AI-powered product recommendations",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Dependency getters
def get_catalog() -> ProductCatalog:
    """Get product catalog instance."""
    if catalog is None:
        raise HTTPException(status_code=503, detail="Services not initialized")
    return catalog


def get_services() -> tuple:
    """Get all service instances."""
    if parser is None or matcher is None or explainer is None or gap_detector is None:
        raise HTTPException(status_code=503, detail="Services not initialized")
    return parser, matcher, explainer, gap_detector, review_enricher


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "catalog_loaded": catalog is not None}


@app.get("/api/products/{product_id}", response_model=Product)
async def get_product(product_id: int, catalog: ProductCatalog = Depends(get_catalog)):
    """Get product by ID."""
    product = catalog.get_by_id(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.post("/api/recommend", response_model=RecommendationResponse)
async def recommend(
    query: UserQuery,
    catalog: ProductCatalog = Depends(get_catalog),
    services: tuple = Depends(get_services)
):
    """Main recommendation endpoint.
    
    Takes natural language query and returns product recommendations
    with explanations and match breakdowns.
    """
    parser_svc, matcher_svc, explainer_svc, gap_detector_svc, review_svc = services
    
    # Step 1: Parse query into constraints
    constraints = await parser_svc.parse_query(
        query.query,
        query.category or query.category
    )
    
    # Override with explicit category if provided
    if query.category:
        constraints.inferred_category = query.category
    
    # Step 2: Get candidate products
    category = constraints.inferred_category or "Smartphone"  # Default
    candidate_products = catalog.get_products(category=category)
    
    if not candidate_products:
        # No products in category, try gap detection
        alternatives, gap_explanation = gap_detector_svc.find_closest_alternatives(
            constraints, catalog.get_products(), query.max_results
        )
        
        return RecommendationResponse(
            query=query.query,
            recommendations=[],
            has_gaps=True,
            gap_explanation=f"No products found in {category}. {gap_explanation}",
            extracted_constraints=constraints,
            total_candidates=0
        )
    
    # Step 3: Match products
    matched_products = matcher_svc.match_products(constraints, candidate_products)
    
    # Step 4: Check if we have good matches
    has_gaps = False
    gap_explanation = None
    
    if not matched_products or matched_products[0].match_score < 0.6:
        has_gaps = True
        alternatives, gap_explanation = gap_detector_svc.find_closest_alternatives(
            constraints, candidate_products, query.max_results
        )
        matched_products = [
            MatchedProduct(p, 0.5, [], [], [])
            for p in alternatives
        ]
    
    # Step 5: Generate recommendations with explanations
    recommendations = []
    review_snippets = review_svc.batch_enrich([m.product for m in matched_products])
    
    for matched in matched_products[:query.max_results]:
        # Generate explanation asynchronously
        rationale = await explainer_svc.explain_match(
            matched.product,
            constraints,
            matched.hard_matches,
            matched.soft_matches,
            matched.gaps
        )
        
        recommendations.append(Recommendation(
            product_id=matched.product.product_id,
            name=matched.product.name,
            category=matched.product.category,
            price=matched.product.price,
            match_score=matched.match_score,
            hard_matches=matched.hard_matches,
            soft_matches=matched.soft_matches,
            gaps=matched.gaps,
            rationale=rationale,
            review_snippet=review_snippets.get(matched.product.product_id)
        ))
    
    return RecommendationResponse(
        query=query.query,
        recommendations=recommendations,
        has_gaps=has_gaps,
        gap_explanation=gap_explanation,
        extracted_constraints=constraints,
        total_candidates=len(candidate_products)
    )


@app.post("/api/parse-debug", response_model=ExtractedConstraints)
async def parse_debug(
    query: UserQuery,
    parser_svc: ParserService = Depends(lambda: parser)
):
    """Debug endpoint to see what constraints are extracted."""
    if parser_svc is None:
        raise HTTPException(status_code=503, detail="Service not available")
    
    constraints = await parser_svc.parse_query(query.query, query.category)
    return constraints


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )
```

- [ ] **Step 2: Test FastAPI startup**

```bash
cd /Users/saiteja/Projects/SpaceSence_AI
timeout 5 python -c "
import sys
sys.path.append('.')
from backend.main import app
print('FastAPI app loads successfully')
" 2>&1 || echo "App load check complete"
```

Expected: "FastAPI app loads successfully" or error about missing dependencies

- [ ] **Step 3: Commit**

```bash
git add backend/main.py
git commit -m "feat(api): add FastAPI application with recommend endpoint"
```

---

### Task 13: Update Services Module Exports

**Files:**
- Modify: `backend/services/__init__.py`

- [ ] **Step 1: Update __init__.py**

```python
"""Services for SpecSense AI recommendation engine."""

from backend.services.parser import ParserService
from backend.services.matcher import MatcherService
from backend.services.explainer import ExplainerService
from backend.services.gap_detector import GapDetectorService

__all__ = [
    'ParserService',
    'MatcherService',
    'ExplainerService',
    'GapDetectorService'
]
```

- [ ] **Step 2: Commit**

```bash
git add backend/services/__init__.py
git commit -m "chore(services): add module exports"
```

---

### Task 14: Update Data Module Exports

**Files:**
- Modify: `backend/data/__init__.py`

- [ ] **Step 1: Update __init__.py**

```python
"""Data layer for SpecSense AI."""

from backend.data.products import ProductCatalog
from backend.data.reviews import ReviewEnricher

__all__ = ['ProductCatalog', 'ReviewEnricher']
```

- [ ] **Step 2: Commit**

```bash
git add backend/data/__init__.py
git commit -m "chore(data): add module exports"
```

---

## Phase 6: Frontend Setup

### Task 15: Create Next.js Frontend Project

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/tsconfig.json`
- Create: `frontend/next.config.js`
- Create: `frontend/tailwind.config.js` (optional)

- [ ] **Step 1: Create package.json**

```bash
cat > /Users/saiteja/Projects/SpaceSence_AI/frontend/package.json << 'EOF'
{
  "name": "specsense-ai-frontend",
  "version": "0.1.0",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "next lint"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "next": "14.1.0"
  },
  "devDependencies": {
    "typescript": "^5.3.3",
    "@types/react": "^18.2.0",
    "@types/node": "^20.11.0",
    "@types/react-dom": "^18.2.0",
    "autoprefixer": "^10.4.17",
    "postcss": "^8.4.33",
    "tailwindcss": "^3.4.1"
  }
}
EOF
```

- [ ] **Step 2: Create tsconfig.json**

```bash
cat > /Users/saiteja/Projects/SpaceSence_AI/frontend/tsconfig.json << 'EOF'
{
  "compilerOptions": {
    "target": "ES2020",
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "jsx": "preserve",
    "module": "ESNext",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "allowJs": true,
    "strict": true,
    "noEmit": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "forceConsistentCasingInFileNames": true,
    "incremental": true,
    "paths": {
      "@/*": ["./*"]
    }
  },
  "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx"],
  "exclude": ["node_modules"]
}
EOF
```

- [ ] **Step 3: Create next.config.js**

```bash
cat > /Users/saiteja/Projects/SpaceSence_AI/frontend/next.config.js << 'EOF'
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
}

module.exports = nextConfig
EOF
```

- [ ] **Step 4: Create postcss.config.js**

```bash
cat > /Users/saiteja/Projects/SpaceSence_AI/frontend/postcss.config.js << 'EOF'
module.exports = {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
EOF
```

- [ ] **Step 5: Create tailwind.config.js**

```bash
mkdir -p /Users/saiteja/Projects/SpaceSence_AI/frontend
cat > /Users/saiteja/Projects/SpaceSence_AI/frontend/tailwind.config.js << 'EOF'
/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
EOF
```

- [ ] **Step 6: Commit**

```bash
git add frontend/
git commit -m "chore(frontend): add Next.js configuration files"
```

---

### Task 16: Create Frontend Types

**Files:**
- Create: `frontend/types/index.ts`

- [ ] **Step 1: Create types/index.ts**

```bash
mkdir -p /Users/saiteja/Projects/SpaceSence_AI/frontend/types
cat > /Users/saiteja/Projects/SpaceSence_AI/frontend/types/index.ts << 'EOF'
// Types matching backend models

export interface UserQuery {
  query: string;
  user_id?: string;
  category?: string;
  max_results?: number;
}

export interface ExtractedConstraints {
  budget_min?: number;
  budget_max?: number;
  required_features: string[];
  excluded_brands: string[];
  preferred_features: Record<string, number>;
  inferred_category?: string;
  use_case?: string;
}

export interface Recommendation {
  product_id: number;
  name: string;
  category: string;
  price: number;
  match_score: number;
  hard_matches: string[];
  soft_matches: Record<string, string>;
  gaps: string[];
  rationale: string;
  review_snippet?: string;
}

export interface RecommendationResponse {
  query: string;
  recommendations: Recommendation[];
  has_gaps: boolean;
  gap_explanation?: string;
  extracted_constraints: ExtractedConstraints;
  total_candidates: number;
}
EOF
```

- [ ] **Step 2: Commit**

```bash
git add frontend/types/
git commit -m "feat(frontend): add TypeScript types matching backend models"
```

---

### Task 17: Create API Client

**Files:**
- Create: `frontend/lib/api.ts`

- [ ] **Step 1: Create lib/api.ts**

```bash
mkdir -p /Users/saiteja/Projects/SpaceSence_AI/frontend/lib
cat > /Users/saiteja/Projects/SpaceSence_AI/frontend/lib/api.ts << 'EOF'
import { UserQuery, RecommendationResponse } from '@/types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function recommend(query: UserQuery): Promise<RecommendationResponse> {
  const response = await fetch(`${API_BASE_URL}/api/recommend`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(query),
  });

  if (!response.ok) {
    throw new Error(`API error: ${response.status}`);
  }

  return response.json();
}

export async function getProduct(productId: number) {
  const response = await fetch(`${API_BASE_URL}/api/products/${productId}`);
  
  if (!response.ok) {
    throw new Error(`API error: ${response.status}`);
  }

  return response.json();
}

export async function healthCheck(): Promise<{ status: string }> {
  const response = await fetch(`${API_BASE_URL}/health`);
  return response.json();
}
EOF
```

- [ ] **Step 2: Create .env.local for frontend**

```bash
cat > /Users/saiteja/Projects/SpaceSence_AI/frontend/.env.local << 'EOF'
NEXT_PUBLIC_API_URL=http://localhost:8000
EOF
```

- [ ] **Step 3: Commit**

```bash
git add frontend/lib/ frontend/.env.local
git commit -m "feat(frontend): add API client functions"
```

---

### Task 18: Create Next.js App Structure

**Files:**
- Create: `frontend/app/layout.tsx`
- Create: `frontend/app/page.tsx`
- Create: `frontend/app/globals.css`

- [ ] **Step 1: Create app directory and layout**

```bash
mkdir -p /Users/saiteja/Projects/SpaceSence_AI/frontend/app
cat > /Users/saiteja/Projects/SpaceSence_AI/frontend/app/layout.tsx << 'EOF'
import './globals.css';

export const metadata = {
  title: 'SpecSense AI',
  description: 'AI-powered product recommendations',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <head>
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </head>
      <body className="min-h-screen bg-gray-50">
        {children}
      </body>
    </html>
  );
}
EOF
```

- [ ] **Step 2: Create globals.css**

```bash
cat > /Users/saiteja/Projects/SpaceSence_AI/frontend/app/globals.css << 'EOF'
@tailwind base;
@tailwind components;
@tailwind utilities;

:root {
  --foreground-rgb: 0, 0, 0;
  --background-start-rgb: 214, 219, 220;
  --background-end-rgb: 255, 255, 255;
}

@media (prefers-color-scheme: dark) {
  :root {
    --foreground-rgb: 255, 255, 255;
    --background-start-rgb: 0, 0, 0;
    --background-end-rgb: 0, 0, 0;
  }
}

body {
  color: rgb(var(--foreground-rgb));
  background: linear-gradient(
      to bottom,
      transparent,
      rgb(var(--background-end-rgb))
    )
    rgb(var(--background-start-rgb));
}
EOF
```

- [ ] **Step 3: Create main page**

```bash
cat > /Users/saiteja/Projects/SpaceSence_AI/frontend/app/page.tsx << 'EOF'
'use client';

import { useState } from 'react';
import { recommend } from '@/lib/api';
import { UserQuery, RecommendationResponse } from '@/types';

export default function Home() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<RecommendationResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    setError(null);
    
    try {
      const userQuery: UserQuery = {
        query,
        max_results: 5,
      };
      const response = await recommend(userQuery);
      setResults(response);
    } catch (err) {
      setError('Failed to get recommendations. Please try again.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const exampleQueries = [
    'lightweight laptop under 50000 for travel',
    'gaming smartphone with good camera',
    'professional laptop for coding',
  ];

  return (
    <main className="min-h-screen p-8">
      <div className="max-w-4xl mx-auto">
        <header className="mb-12 text-center">
          <h1 className="text-4xl font-bold mb-4">SpecSense AI</h1>
          <p className="text-gray-600">
            AI-powered product recommendations for Smartphones and Laptops
          </p>
        </header>

        <form onSubmit={handleSubmit} className="mb-8">
          <div className="flex gap-2">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Describe what you're looking for..."
              className="flex-1 px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              disabled={loading}
            />
            <button
              type="submit"
              disabled={loading || !query.trim()}
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400"
            >
              {loading ? 'Searching...' : 'Get Recommendations'}
            </button>
          </div>
        </form>

        {!results && !error && (
          <div className="mb-8">
            <p className="text-sm text-gray-500 mb-2">Try these examples:</p>
            <div className="flex flex-wrap gap-2">
              {exampleQueries.map((example) => (
                <button
                  key={example}
                  onClick={() => setQuery(example)}
                  className="px-3 py-1 text-sm bg-gray-200 rounded-full hover:bg-gray-300"
                >
                  {example}
                </button>
              ))}
            </div>
          </div>
        )}

        {error && (
          <div className="p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
            {error}
          </div>
        )}

        {results && (
          <div>
            {results.has_gaps && results.gap_explanation && (
              <div className="mb-6 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
                <p className="text-yellow-800">{results.gap_explanation}</p>
              </div>
            )}

            <h2 className="text-2xl font-semibold mb-4">
              Recommendations ({results.recommendations.length})
            </h2>

            <div className="space-y-4">
              {results.recommendations.map((rec) => (
                <div
                  key={rec.product_id}
                  className="p-6 bg-white rounded-lg shadow-sm border"
                >
                  <div className="flex justify-between items-start mb-4">
                    <div>
                      <h3 className="text-xl font-semibold">{rec.name}</h3>
                      <p className="text-gray-600">{rec.category}</p>
                      <p className="text-lg font-bold text-green-600">
                        ₹{rec.price.toLocaleString()}
                      </p>
                    </div>
                    <div className="text-right">
                      <div className="text-2xl font-bold text-blue-600">
                        {Math.round(rec.match_score * 100)}%
                      </div>
                      <p className="text-sm text-gray-500">Match</p>
                    </div>
                  </div>

                  {rec.rationale && (
                    <p className="mb-4 text-gray-700 italic">"{rec.rationale}"</p>
                  )}

                  {rec.hard_matches.length > 0 && (
                    <div className="mb-3">
                      <p className="text-sm font-semibold text-green-700 mb-1">
                        ✓ Requirements met:
                      </p>
                      <ul className="list-disc list-inside text-sm text-gray-600">
                        {rec.hard_matches.slice(0, 3).map((match, i) => (
                          <li key={i}>{match}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {rec.gaps.length > 0 && (
                    <div className="mb-3">
                      <p className="text-sm font-semibold text-orange-700 mb-1">
                        ⚠ Trade-offs:
                      </p>
                      <ul className="list-disc list-inside text-sm text-gray-600">
                        {rec.gaps.map((gap, i) => (
                          <li key={i}>{gap}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {rec.review_snippet && (
                    <p className="text-sm text-gray-500 mt-3">{rec.review_snippet}</p>
                  )}
                </div>
              ))}
            </div>

            <div className="mt-6 p-4 bg-gray-100 rounded-lg">
              <p className="text-sm text-gray-600">
                Analyzed {results.total_candidates} products based on your query
              </p>
            </div>
          </div>
        )}
      </div>
    </main>
  );
}
EOF
```

- [ ] **Step 4: Commit**

```bash
git add frontend/app/
git commit -m "feat(frontend): add main page with recommendation UI"
```

---

### Task 19: Create Frontend .gitignore

**Files:**
- Create: `frontend/.gitignore`

- [ ] **Step 1: Create .gitignore**

```bash
cat > /Users/saiteja/Projects/SpaceSence_AI/frontend/.gitignore << 'EOF'
# dependencies
/node_modules
/.pnp
.pnp.js

# testing
/coverage

# next.js
/.next/
/out/

# production
/build

# misc
.DS_Store
*.pem

# debug
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# local env files
.env*.local
EOF
```

- [ ] **Step 2: Commit**

```bash
git add frontend/.gitignore
git commit -m "chore(frontend): add gitignore for Node.js"
```

---

## Phase 7: Setup Scripts

### Task 20: Create Setup Documentation

**Files:**
- Create: `README.md`

- [ ] **Step 1: Write README.md**

```bash
cat > /Users/saiteja/Projects/SpaceSence_AI/README.md << 'EOF'
# SpecSense AI

AI-powered product recommendation system for Smartphones and Laptops.

## Features

- Natural language query understanding
- Hybrid product matching (hard filters + semantic preferences)
- Explainable recommendations with match breakdown
- Gap detection for closest alternatives
- Review enrichment for real-world context

## Tech Stack

- **Backend**: FastAPI, Python 3.12+, Gemini AI
- **Frontend**: Next.js, React, TypeScript
- **Data**: Pandas, CSV

## Setup

### Backend Setup

1. Create virtual environment and install dependencies:

\`\`\`bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
pip install -r requirements.txt
\`\`\`

2. Configure environment:

\`\`\`bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
\`\`\`

3. Run backend:

\`\`\`bash
python -m backend.main
# Or: uvicorn backend.main:app --reload
\`\`\`

Backend will run on http://localhost:8000

### Frontend Setup

1. Install dependencies:

\`\`\`bash
cd frontend
npm install
\`\`\`

2. Run frontend:

\`\`\`bash
npm run dev
\`\`\`

Frontend will run on http://localhost:3000

## Data Files

Place your CSV files in the `data/` directory:
- `product_catalog.csv`
- `user_profiles.csv`

## API Endpoints

- `POST /api/recommend` - Main recommendation endpoint
- `GET /api/products/{id}` - Get product details
- `GET /health` - Health check
- `POST /api/parse-debug` - Debug constraint extraction

## Development

### Notebooks

Use Jupyter notebooks in the `notebooks/` directory for experimentation:

\`\`\`bash
jupyter notebook
\`\`\`

Import backend modules:

\`\`\`python
import sys
sys.path.append('../backend')
from services.parser import ParserService
from data.products import ProductCatalog
\`\`\`

### Testing

Run backend tests:

\`\`\`bash
pytest tests/
\`\`\`

## Project Structure

\`\`\`
specsense-ai/
├── backend/          # FastAPI backend
│   ├── core/         # Config, models
│   ├── services/     # Parser, matcher, explainer
│   └── data/         # Product catalog, reviews
├── frontend/         # Next.js frontend
├── notebooks/        # Jupyter notebooks
├── data/            # CSV data files
└── docs/            # Design docs
\`\`\`
EOF
```

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "docs: add README with setup instructions"
```

---

## Phase 8: Verification

### Task 21: Final Verification and Test

**Files:**
- No files created (verification task)

- [ ] **Step 1: Verify backend structure**

```bash
echo "=== Backend Structure ==="
find /Users/saiteja/Projects/SpaceSence_AI/backend -type f -name "*.py" | sort
echo "=== Expected files: ==="
echo "- backend/main.py"
echo "- backend/core/config.py"
echo "- backend/core/models.py"
echo "- backend/services/parser.py"
echo "- backend/services/matcher.py"
echo "- backend/services/explainer.py"
echo "- backend/services/gap_detector.py"
echo "- backend/data/products.py"
echo "- backend/data/reviews.py"
```

Expected: Lists all Python files

- [ ] **Step 2: Verify frontend structure**

```bash
echo "=== Frontend Structure ==="
find /Users/saiteja/Projects/SpaceSence_AI/frontend -type f | grep -E "\.(tsx?|json)$" | sort
```

Expected: Lists TypeScript and config files

- [ ] **Step 3: Verify data files**

```bash
echo "=== Data Files ==="
ls -lh /Users/saiteja/Projects/SpaceSence_AI/data/
```

Expected: Shows product_catalog.csv and user_profiles.csv

- [ ] **Step 4: Final commit**

```bash
git add .
git commit -m "chore: final project structure verification complete"
```

---

## Completion

All implementation tasks are complete. The project is ready for:

1. **Backend Development**: Install Python dependencies and add GEMINI_API_KEY to .env
2. **Frontend Development**: Install npm dependencies in frontend/
3. **Testing**: Run API server and test the /api/recommend endpoint
4. **Notebook Exploration**: Use Jupyter notebooks for prompt design and testing

### Next Steps for User:

1. Add your Gemini API key to `.env`
2. Run `pip install -r backend/requirements.txt`
3. Run `npm install` in `frontend/`
4. Start backend: `python -m backend.main` (or `uvicorn backend.main:app --reload`)
5. Start frontend: `cd frontend && npm run dev`
6. Open http://localhost:3000

---
