,# SpecSense AI - System Design

**Date:** 2026-08-13
**Status:** Approved
**Version:** 1.0

---

## Overview

SpecSense AI is a Generative AI-based product recommendation system that converts natural language preference queries into explainable, context-aware product recommendations. The system focuses on Smartphones and Laptops categories, using structured catalog data and Gemini AI for intelligent matching.

**Key Capabilities:**
- Natural language query understanding (intent & constraint extraction)
- Hybrid product matching (hard filters + semantic soft matching)
- Explainable recommendations with match breakdown
- Gap detection when no perfect match exists
- Review enrichment for real-world context

---

## Architecture

### System Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           Frontend (Next.js)                                 │
│  ┌─────────────────┐         ┌─────────────────┐         ┌───────────────┐ │
│  │  Query Input    │────────▶│  Rec API Call   │────────▶│  Results UI   │ │
│  │  (Chat/Forms)   │         │  POST /recommend      │  Display       │ │
│  └─────────────────┘         └─────────────────┘         └───────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         Backend API (FastAPI)                                 │
│  POST /api/recommend                                                         │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │ Services Layer: Parser → Matcher → Explainer → Gap Detector          │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Project Structure

```
specsense-ai/
├── backend/
│   ├── main.py                  # FastAPI entry point
│   ├── core/
│   │   ├── config.py            # Settings, Gemini API setup
│   │   └── models.py            # Pydantic models
│   ├── services/
│   │   ├── parser.py            # Intent extraction from Gemini
│   │   ├── matcher.py           # Product matching engine
│   │   ├── explainer.py         # Generate explanations
│   │   └── gap_detector.py      # Find closest alternatives
│   └── data/
│       ├── products.py          # Product catalog loader
│       └── reviews.py           # Review enrichment
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_prompt_design.ipynb
│   └── 03_test_matching.ipynb
├── frontend/
│   └── (Next.js app)
├── data/
│   ├── product_catalog.csv
│   └── user_profiles.csv
└── docs/
    └── superpowers/specs/2026-08-13-specsense-ai-design.md
```

---

## Data Models

### Core Pydantic Models

```python
class UserQuery(BaseModel):
    query: str                        # Natural language input
    user_id: str | None = None       # Optional user for personalization
    category: str | None = None      # Optional category filter
    max_results: int = 5              # Number of recommendations

class ExtractedConstraints(BaseModel):
    # Hard constraints (must match)
    budget_min: int | None = None
    budget_max: int | None = None
    required_features: list[str] = []
    excluded_brands: list[str] = []
    
    # Soft preferences (scored)
    preferred_features: dict[str, float] = {}  # feature -> importance score
    
    # Context
    inferred_category: str | None = None
    use_case: str | None = None

class Recommendation(BaseModel):
    product_id: int
    name: str
    category: str
    price: int
    match_score: float                 # 0-1 overall match
    hard_matches: list[str]           # Constraints satisfied
    soft_matches: dict[str, str]      # preference -> how it was met
    gaps: list[str]                    # What wasn't met
    rationale: str                     # Why this product
    review_snippet: str | None = None

class RecommendationResponse(BaseModel):
    query: str
    recommendations: list[Recommendation]
    has_gaps: bool                     # True if no perfect match found
    gap_explanation: str | None
    extracted_constraints: ExtractedConstraints
    total_candidates: int
```

### Product Model

```python
class Product(BaseModel):
    product_id: int
    name: str
    category: str
    brand: str
    price: int
    description: str
    specifications: dict[str, str]    # Parsed from CSV string
    features: list[str]
    rating: float
    stock_count: int
```

---

## API Contract

### Endpoints

**POST /api/recommend**
- Input: `UserQuery`
- Output: `RecommendationResponse`
- Description: Main recommendation endpoint

**GET /api/products/{product_id}**
- Output: `Product`
- Description: Get product details

**GET /api/health**
- Output: `{ status: "ok" }`
- Description: Health check

**POST /api/parse-debug**
- Input: `{ query: str }`
- Output: `ExtractedConstraints`
- Description: Debug endpoint to see extracted constraints

---

## Service Layer

### Parser Service (`services/parser.py`)

Uses Gemini to extract structured constraints from natural language.

**Key Functions:**
- `parse_query(query: str, category_hint: str | None) -> ExtractedConstraints`
- Prompt engineering with few-shot examples
- Handles budget ranges, feature requirements, brand preferences

### Matcher Service (`services/matcher.py`)

Hybrid matching: hard filters + soft scoring.

**Process:**
1. Hard filters (budget, required features, brands)
2. Soft scoring (preferred features weighted by importance)
3. LLM semantic matching for fuzzy preferences

### Explainer Service (`services/explainer.py`)

Generates human-readable explanations using Gemini.

**Function:**
- `explain_match(product, constraints, matches) -> str`

### Gap Detector Service (`services/gap_detector.py`)

Finds closest alternatives when no perfect match exists.

**Function:**
- `find_closest_alternatives(constraints, products, top_n) -> tuple[Products, str]`
- Iteratively relaxes constraints
- Generates gap explanation

---

## Data Layer

### Product Catalog (`data/products.py`)

- Loads CSV on startup, caches in memory
- Parses specifications string into dict
- Builds indexes for common queries
- Functions: `get_products()`, `get_by_id()`, `search()`

### Review Enrichment (`data/reviews.py`)

- Enriches products with review snippets
- For MVP: Generate snippet based on rating + features
- Extensible for external API integration

---

## Frontend (Next.js)

### Structure

```
frontend/
├── app/
│   ├── page.tsx              # Home page with query input
│   └── layout.tsx
├── components/
│   ├── QueryInput.tsx
│   ├── RecommendationCard.tsx
│   ├── MatchBreakdown.tsx
│   └── GapExplanation.tsx
├── lib/
│   └── api.ts
└── types/
    └── index.ts
```

### Key Components

**Home Page:**
- Query input (prominent)
- Optional category selector
- Results display

**Recommendation Card:**
- Product name, price, category
- Match score visualization
- Hard/soft match breakdown
- Gaps listed
- Rationale text

**Query Input:**
- Chat-style single input
- Example query chips

---

## Configuration

### Environment Variables

```bash
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash
DATA_PATH=../data
API_HOST=localhost
API_PORT=8000
CORS_ORIGINS=http://localhost:3000
ENABLE_GAP_DETECTION=true
ENABLE_REVIEW_ENRICHMENT=true
```

### Settings Module (`backend/core/config.py`)

Uses `pydantic-settings` for type-safe configuration.

---

## Error Handling

**Custom Exceptions:**
- `QueryParseError` - Could not understand query
- `NoProductsError` - No matching products
- `LLMAPIError` - LLM API failure

**Exception Handlers:**
- Return appropriate HTTP status codes
- User-friendly error messages

---

## Development Workflow

### Notebook Strategy

1. **01_data_exploration.ipynb** - Understand data
2. **02_prompt_design.ipynb** - Design and test parser prompts
3. **03_test_matching.ipynb** - Test matching logic
4. **04_validation.ipynb** - End-to-end validation

**Pattern:**
- Experiment in notebook → get working
- Extract to `.py` module
- Import back to verify
- Repeat

### Module Import (for notebooks)

```python
import sys
sys.path.append('../backend')
from services.parser import ParserService
from core.config import settings
```

---

## Tech Stack

| Component | Technology |
|-----------|------------|
| Backend API | FastAPI, Python 3.12+ |
| LLM | Gemini API (gemini-1.5-flash) |
| Data | Pandas (initial), pure Python (runtime) |
| Validation | Pydantic |
| Config | python-dotenv, pydantic-settings |
| Frontend | Next.js, React, TypeScript |
| Styling | CSS modules or Tailwind CSS |

---

## Testing

### Test Structure

```
tests/
├── test_parser.py          # Constraint extraction
├── test_matcher.py          # Matching logic
├── test_gap_detector.py    # Gap detection
└── test_api.py             # API endpoints
```

### Validation Loop

Test queries validated in notebooks:
- Constraints correctly extracted?
- Recommendations relevant?
- Explanations clear?

---

## Scope & Extensions

### MVP Scope
- Smartphones and Laptops categories
- Core recommendation engine
- Gap detection
- Review enrichment (basic)

### Future Extensions
- Additional categories
- User personalization with profile data
- Real-time review scraping
- Formal evaluation metrics
- Deployment to cloud

---

## Approval

Design approved by user on 2026-08-13.
Ready for implementation planning.
