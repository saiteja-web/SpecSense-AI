/**
 * API client for SpecSense AI backend.
 * Handles all API calls to the FastAPI backend.
 */

import type {
  RecommendRequest,
  RecommendationResponse,
  ParseDebugRequest,
  ExtractedConstraints,
  Product,
  HealthResponse,
} from '@/types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

/**
 * Generic fetch wrapper with error handling
 */
async function fetchApi<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;

  try {
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(error.detail || `API error: ${response.status}`);
    }

    return response.json();
  } catch (error) {
    if (error instanceof Error) {
      throw error;
    }
    throw new Error('Failed to fetch data');
  }
}

/**
 * API client object with all backend endpoints
 */
export const api = {
  /**
   * Get product recommendations
   */
  async recommend(request: RecommendRequest): Promise<RecommendationResponse> {
    return fetchApi<RecommendationResponse>('/api/recommend', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },

  /**
   * Parse a query for debugging (returns extracted constraints)
   */
  async parseDebug(request: ParseDebugRequest): Promise<ExtractedConstraints> {
    return fetchApi<ExtractedConstraints>('/api/parse-debug', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  },

  /**
   * Get product by ID
   */
  async getProduct(productId: number): Promise<Product> {
    return fetchApi<Product>(`/api/products/${productId}`);
  },

  /**
   * List all products with optional filters
   */
  async listProducts(category?: string, limit = 100): Promise<Product[]> {
    const params = new URLSearchParams();
    if (category) params.append('category', category);
    params.append('limit', limit.toString());

    const endpoint = `/api/products?${params.toString()}`;
    return fetchApi<Product[]>(endpoint);
  },

  /**
   * Health check endpoint
   */
  async health(): Promise<HealthResponse> {
    return fetchApi<HealthResponse>('/api/health');
  },
};

/**
 * React Query hooks for API calls (if using React Query)
 */
export const apiKeys = {
  recommend: (query: string) => ['recommend', query] as const,
  parseDebug: (query: string) => ['parse-debug', query] as const,
  product: (id: number) => ['product', id] as const,
  products: (category?: string) => ['products', category] as const,
  health: () => ['health'] as const,
} as const;
