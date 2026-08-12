# SpecSense AI

<div align="center">

![SpecSense AI](https://img.shields.io/badge/SpecSense-AI-blue?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-green?style=for-the-badge&logo=fastapi)
![Next.js](https://img.shields.io/badge/Next.js-16.3.0-black?style=for-the-badge&logo=next.js)
![Gemini](https://img.shields.io/badge/Gemini-1.5-flash-orange?style=for-the-badge&logo=google)

**A Generative AI-powered product recommendation system that converts natural language queries into explainable, context-aware recommendations.**

[Features](#key-features) • [Tech Stack](#tech-stack) • [Demo](#demo) • [Setup](#setup-instructions) • [API](#api-endpoints)

</div>

---

## Project Overview

SpecSense AI is an intelligent recommendation system designed to help users find the perfect products through natural language conversations. Unlike traditional filter-based systems, SpecSense uses Google's Gemini AI to understand user intent, extract constraints, and provide explainable recommendations with transparent reasoning.

**Problem Statement:** Traditional e-commerce search relies on rigid filters that don't capture nuanced user preferences. Users often struggle to express their needs in structured forms.

**Our Approach:** SpecSense combines hybrid matching (hard filters + semantic understanding) with AI-generated explanations to deliver personalized, context-aware recommendations for Smartphones and Laptops.

---

## Key Features

### 🎯 Natural Language Query Understanding
- Parse user queries to extract budget constraints, feature requirements, and preferences
- Infer use cases and category from natural language
- Support for both specific and fuzzy preferences

### 🔍 Hybrid Product Matching
- **Hard Filters**: Budget range, required features, brand exclusions
- **Soft Scoring**: Preferred features weighted by importance
- **Semantic Matching**: LLM-powered understanding of abstract preferences

### 💡 Explainable Recommendations
- Match score breakdown showing which constraints were met
- Clear rationale for why each product was recommended
- Identification of gaps where constraints couldn't be satisfied

### 🔄 Gap Detection
- When no perfect match exists, finds the closest alternatives
- Iteratively relaxes constraints to find near-perfect options
- Explains what compromises were made

### 📝 Review Enrichment
- Provides real-world context with review snippets
- Helps users understand actual user experiences

### 🎨 Modern Web Interface
- Clean, responsive UI built with Next.js and Tailwind CSS
- Real-time recommendation display
- Interactive query input with example suggestions

---

## Tech Stack

### Backend
| Component | Technology |
|-----------|------------|
| Web Framework | **FastAPI** 0.115.0 (async REST API) |
| AI Model | **Google Gemini** 1.5 Flash |
| Data Validation | **Pydantic** 2.9.0 |
| Settings | **pydantic-settings** 2.4.0 |
| Data Processing | **Pandas** 2.2.0 |
| HTTP Client | **HTTPX** 0.27.0 |
| ASGI Server | **Uvicorn** 0.30.0 |

### Frontend
| Component | Technology |
|-----------|------------|
| Framework | **Next.js** 16.3.0 (App Router) |
| UI Library | **React** 19.2.8 |
| Styling | **Tailwind CSS** 4 |
| Language | **TypeScript** 5 |

---

## Demo

### Query Examples

| Query | What It Does |
|-------|--------------|
| *"I need a gaming laptop under $800 with good graphics"* | Finds gaming laptops within budget, prioritizing GPU |
| *"Phone with great battery life for travel"* | Recommends phones with high battery capacity, lightweight |
| *"Best smartphone for photography around $500"* | Prioritizes camera quality in mid-range phones |

### Sample Output

```json
{
  "recommendations": [
    {
      "name": "TechPro X1 Gaming Laptop",
      "price": 749,
      "match_score": 0.92,
      "hard_matches": ["Budget: ≤$800", "Category: Gaming"],
      "soft_matches": {
        "graphics": "Dedicated NVIDIA RTX 3050 GPU",
        "performance": "Intel Core i5-11400H processor"
      },
      "gaps": [],
      "rationale": "Excellent gaming performance within your budget with dedicated graphics card."
    }
  ],
  "has_gaps": false
}
```

---

## Setup Instructions

### Prerequisites
- Python 3.12 or higher
- Node.js 18 or higher
- Google Gemini API Key ([Get one here](https://ai.google.dev/))

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/SpecSense-AI.git
cd SpecSense-AI
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your Gemini API key
# GEMINI_API_KEY=your_actual_api_key_here
```

### 4. Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install
```

### 5. Prepare Data

Ensure the `data/` directory contains:
- `product_catalog.csv` - Product inventory with specifications
- `user_profiles.csv` - Optional user profiles for personalization

### 6. Run the Application

**Terminal 1 - Start Backend:**
```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload --port 8000
```

**Terminal 2 - Start Frontend:**
```bash
cd frontend
npm run dev
```

### 7. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

---

## API Endpoints

### POST `/api/recommend`
Get product recommendations based on natural language query.

**Request:**
```json
{
  "query": "Gaming laptop under $800",
  "category": "Laptops",
  "max_results": 5
}
```

**Response:**
```json
{
  "query": "Gaming laptop under $800",
  "recommendations": [...],
  "has_gaps": false,
  "extracted_constraints": {...},
  "total_candidates": 3
}
```

### GET `/api/products/{product_id}`
Get detailed information about a specific product.

### GET `/api/health`
Health check endpoint.

---

## Project Structure

```
SpecSense-AI/
├── backend/                 # FastAPI backend
│   ├── main.py             # Application entry point
│   ├── core/               # Configuration & models
│   ├── services/           # Business logic
│   │   ├── parser.py       # Query parsing with Gemini
│   │   ├── matcher.py      # Product matching engine
│   │   ├── explainer.py    # Explanation generation
│   │   └── gap_detector.py # Gap detection & alternatives
│   └── data/               # Data loading & processing
├── frontend/               # Next.js frontend
│   ├── app/               # App router pages
│   ├── components/        # React components
│   ├── lib/              # API client
│   └── types/            # TypeScript types
├── data/                  # CSV data files
├── notebooks/             # Jupyter notebooks for development
├── tests/                # Test suite
└── docs/                 # Documentation
```

---

## Development

### Running Tests

```bash
# Backend tests
cd backend
pytest tests/

# Frontend linting
cd frontend
npm run lint
```

### Development Workflow

The project uses Jupyter notebooks for experimentation:

1. **01_data_exploration.ipynb** - Explore product data
2. **02_prompt_design.ipynb** - Design and test prompts
3. **03_test_matching.ipynb** - Test matching logic

Experiment in notebooks → Extract to modules → Test in notebooks → Repeat

---

## Security & Configuration

**Important**: Never commit `.env` file to git. The `.gitignore` is configured to exclude:
- Environment files (`.env`, `.env.local`)
- Virtual environments (`venv/`, `node_modules/`)
- Cache files (`__pycache__/`, `.next/`)
- IDE configurations (`.vscode/`, `.idea/`)

Always use environment variables for sensitive configuration.

---

## Future Enhancements

- [ ] Add more product categories
- [ ] Implement user personalization with profiles
- [ ] Real-time review scraping from e-commerce sites
- [ ] Deployment to cloud (Vercel + Railway)
- [ ] Formal evaluation metrics and A/B testing
- [ ] Multi-language support

---

## License

This project is open source and available for educational purposes.

---

## Contact & Support

For questions or feedback, please open an issue on GitHub.

---

**Built with ❤️ for GenAI Practitioners**
