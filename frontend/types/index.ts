/**
 * Frontend TypeScript types matching backend Pydantic models.
 * These types should stay in sync with backend/core/models.py
 */

/**
 * Product model from catalog
 */
export interface Product {
  product_id: number;
  name: string;
  category: string;
  brand: string;
  price: number;
  description: string;
  specifications: Record<string, string>;
  features: string[];
  rating: number;
  stock_count: number;
}

/**
 * Structured constraints extracted from natural language query
 */
export interface ExtractedConstraints {
  // Hard constraints (must match)
  budget_min?: number;
  budget_max?: number;
  required_features: string[];
  excluded_brands: string[];

  // Soft preferences (scored)
  preferred_features: Record<string, number>;

  // Context
  inferred_category?: string;
  use_case?: string;
}

/**
 * Single product recommendation with explanation
 */
export interface Recommendation {
  product_id: number;
  name: string;
  category: string;
  price: number;
  match_score: number; // 0-1
  hard_matches: string[];
  soft_matches: Record<string, string>;
  gaps: string[];
  rationale: string;
  review_snippet?: string;
}

/**
 * Complete recommendation response
 */
export interface RecommendationResponse {
  query: string;
  recommendations: Recommendation[];
  has_gaps: boolean;
  gap_explanation?: string;
  extracted_constraints: ExtractedConstraints;
  total_candidates: number;
}

/**
 * User query for recommendation request
 */
export interface RecommendRequest {
  query: string;
  category?: string;
  max_results?: number;
}

/**
 * Health check response
 */
export interface HealthResponse {
  status: string;
  catalog_loaded: boolean;
  services_ready: boolean;
}

/**
 * Parse debug request
 */
export interface ParseDebugRequest {
  query: string;
}

/**
 * API error response
 */
export interface ApiError {
  detail: string;
}

/**
 * Available product categories
 */
export type Category = 'Smartphone' | 'Laptop';

/**
 * Sort options for recommendations
 */
export type SortOption = 'match_score' | 'price_asc' | 'price_desc' | 'rating';

/**
 * View mode for recommendations
 */
export type ViewMode = 'grid' | 'list';
