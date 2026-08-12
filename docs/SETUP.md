# SpecSense AI - Setup Guide

Complete setup instructions for SpecSense AI - an AI-powered product recommendation system.

## Prerequisites

- **Node.js** >= 18.17.0
- **Python** >= 3.12
- **npm** or **yarn**
- **Gemini API Key** from [Google AI Studio](https://makersuite.google.com/app/apikey)

## Project Structure

```
specsense-ai/
├── backend/          # FastAPI Python backend
│   ├── core/         # Configuration and data models
│   ├── services/     # Business logic (parser, matcher, explainer, gap detector)
│   ├── data/         # Product catalog and review enrichment
│   └── main.py       # FastAPI application entry point
├── frontend/         # Next.js React frontend
│   ├── app/          # Next.js app directory
│   ├── components/   # React components
│   ├── lib/          # API client
│   └── types/        # TypeScript types
├── data/             # Product catalog CSV files
└── docs/             # Documentation
```

## Backend Setup

### 1. Navigate to Backend Directory

```bash
cd backend
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the `backend` directory:

```bash
# Gemini API Configuration
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash

# Data Configuration
DATA_PATH=../data
PRODUCT_CATALOG=product_catalog.csv

# API Configuration
API_HOST=localhost
API_PORT=8000
CORS_ORIGINS=http://localhost:3000

# Feature Flags
ENABLE_GAP_DETECTION=true
ENABLE_REVIEW_ENRICHMENT=true
```

### 5. Prepare Product Catalog

Ensure `data/product_catalog.csv` exists with the following columns:

- `product_id` - Unique integer identifier
- `name` - Product name
- `category` - Smartphone or Laptop
- `brand` - Brand name
- `price` - Price in rupees
- `description` - Product description
- `specifications` - Key-value pairs (format: "Display: 11.6-inch, Storage: 64GB")
- `features` - Comma-separated feature list
- `rating` - Average rating (0-5)
- `stock_count` - Available stock

### 6. Run Backend Server

```bash
# Development mode with auto-reload
uvicorn main:app --reload --host localhost --port 8000

# Or using the run command
python -m uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/api/health

## Frontend Setup

### 1. Navigate to Frontend Directory

```bash
cd frontend
```

### 2. Install Dependencies

```bash
npm install
```

### 3. Configure Environment Variables

Create a `.env.local` file in the `frontend` directory:

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 4. Run Development Server

```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Running Both Services

For development, you'll need both services running:

### Terminal 1 - Backend

```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload --port 8000
```

### Terminal 2 - Frontend

```bash
cd frontend
npm run dev
```

## API Endpoints

### Recommendation

```bash
POST /api/recommend
Content-Type: application/json

{
  "query": "I want a smartphone under ₹50k with good camera",
  "category": "Smartphone",
  "max_results": 5
}
```

### Parse Debug

```bash
POST /api/parse-debug
Content-Type: application/json

{
  "query": "Looking for a laptop for video editing"
}
```

### Product List

```bash
GET /api/products?category=Smartphone&limit=100
```

### Health Check

```bash
GET /api/health
```

## Testing the Integration

1. Start both backend and frontend servers
2. Open `http://localhost:3000`
3. Try an example query:
   - "I want a smartphone under ₹50k with good camera for photography"
   - "Looking for a laptop for video editing under ₹1 lakh"
   - "Need a phone with long battery life for travel"

## Troubleshooting

### Backend Issues

**Gemini API Error**
- Ensure your API key is valid
- Check you're using the correct model name

**Product Catalog Not Found**
- Verify `data/product_catalog.csv` exists
- Check the file path in `.env`

**Import Errors**
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

### Frontend Issues

**CORS Errors**
- Ensure backend CORS_ORIGINS includes `http://localhost:3000`
- Check backend is running on port 8000

**API Connection Refused**
- Verify backend is running
- Check NEXT_PUBLIC_API_URL in frontend .env.local

**Build Errors**
- Clear Next.js cache: `rm -rf .next`
- Reinstall dependencies: `rm -rf node_modules && npm install`

## Development Tips

### Backend Development

- Use the debug endpoint to test query parsing: `/api/parse-debug`
- Check API documentation at `/docs`
- Enable logging by setting `LOG_LEVEL=DEBUG` in `.env`

### Frontend Development

- TypeScript types in `frontend/types/` should match backend models
- API client in `frontend/lib/api.ts` handles all backend calls
- React Query hooks are available for data fetching

## Production Deployment

### Backend

```bash
# Use a production ASGI server
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Frontend

```bash
# Build for production
npm run build

# Start production server
npm start
```

## Getting Help

- **API Documentation**: http://localhost:8000/docs
- **Project Design**: See `docs/superpowers/specs/2026-08-13-specsense-ai-design.md`
- **Backend Logs**: Check terminal output for detailed error messages
- **Frontend Console**: Open browser DevTools for frontend errors

## License

SpecSense AI - Internal Project
