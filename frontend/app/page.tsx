/**
 * SpecSense AI - Home Page
 * Main interface for product recommendations
 */

'use client';

import { useState } from 'react';
import { api } from '@/lib/api';
import type { RecommendationResponse, Recommendation } from '@/types';

export default function Home() {
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<RecommendationResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const exampleQueries = [
    "I want a smartphone under ₹50k with good camera for photography",
    "Looking for a laptop for video editing under ₹1 lakh",
    "Need a phone with long battery life for travel",
  ];

  const handleRecommend = async () => {
    if (!query.trim()) return;

    setLoading(true);
    setError(null);
    setResponse(null);

    try {
      const result = await api.recommend({
        query,
        category: category || undefined,
        max_results: 5,
      });
      setResponse(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to get recommendations');
    } finally {
      setLoading(false);
    }
  };

  const handleExampleClick = (exampleQuery: string) => {
    setQuery(exampleQuery);
  };

  const getMatchScoreColor = (score: number) => {
    if (score >= 0.8) return 'bg-green-500';
    if (score >= 0.6) return 'bg-yellow-500';
    return 'bg-orange-500';
  };

  return (
    <div className="min-h-screen bg-linear-to-br from-blue-50 to-indigo-100 dark:from-gray-900 dark:to-gray-800">
      <div className="container mx-auto px-4 py-8 max-w-6xl">
        {/* Header */}
        <header className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-900 dark:text-white mb-4">
            SpecSense AI
          </h1>
          <p className="text-lg text-gray-600 dark:text-gray-300">
            AI-powered product recommendations with explainable matching
          </p>
        </header>

        {/* Query Input Section */}
        <div className="bg-white dark:bg-gray-800 rounded-xl shadow-lg p-6 mb-8">
          <div className="space-y-4">
            <div>
              <label htmlFor="query" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Describe what you're looking for
              </label>
              <textarea
                id="query"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="e.g., I want a smartphone under ₹50k with good camera for photography"
                className="w-full px-4 py-3 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:text-white resize-none"
                rows={3}
              />
            </div>

            <div className="flex flex-col sm:flex-row gap-4">
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:text-white"
              >
                <option value="">All Categories</option>
                <option value="Smartphone">Smartphone</option>
                <option value="Laptop">Laptop</option>
              </select>

              <button
                onClick={handleRecommend}
                disabled={loading || !query.trim()}
                className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
              >
                {loading ? 'Searching...' : 'Get Recommendations'}
              </button>
            </div>

            {/* Example Queries */}
            <div>
              <p className="text-sm text-gray-500 dark:text-gray-400 mb-2">Try examples:</p>
              <div className="flex flex-wrap gap-2">
                {exampleQueries.map((example, index) => (
                  <button
                    key={index}
                    onClick={() => handleExampleClick(example)}
                    className="px-3 py-1 text-sm bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300 rounded-full hover:bg-blue-200 dark:hover:bg-blue-800 transition-colors"
                  >
                    {example}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Error Display */}
        {error && (
          <div className="bg-red-100 dark:bg-red-900 border border-red-400 dark:border-red-700 text-red-700 dark:text-red-200 px-4 py-3 rounded-lg mb-8">
            {error}
          </div>
        )}

        {/* Recommendations Display */}
        {response && (
          <div className="space-y-8">
            {/* Gap Explanation */}
            {response.has_gaps && response.gap_explanation && (
              <div className="bg-yellow-100 dark:bg-yellow-900 border border-yellow-400 dark:border-yellow-700 text-yellow-800 dark:text-yellow-200 px-4 py-3 rounded-lg">
                <p className="font-medium mb-1">Note:</p>
                <p className="whitespace-pre-line">{response.gap_explanation}</p>
              </div>
            )}

            {/* Constraints Summary */}
            {response.extracted_constraints && (
              <div className="bg-blue-50 dark:bg-blue-900/20 rounded-lg p-4">
                <h3 className="font-semibold text-gray-900 dark:text-white mb-2">
                  We understood you're looking for:
                </h3>
                <div className="text-sm text-gray-600 dark:text-gray-300 space-y-1">
                  {response.extracted_constraints.inferred_category && (
                    <div><span className="font-medium">Category:</span> {response.extracted_constraints.inferred_category}</div>
                  )}
                  {(response.extracted_constraints.budget_min || response.extracted_constraints.budget_max) && (
                    <div>
                      <span className="font-medium">Budget:</span> ₹
                      {response.extracted_constraints.budget_min?.toLocaleString() || '0'} - ₹
                      {response.extracted_constraints.budget_max?.toLocaleString() || 'any'}
                    </div>
                  )}
                  {response.extracted_constraints.use_case && (
                    <div><span className="font-medium">Use case:</span> {response.extracted_constraints.use_case}</div>
                  )}
                </div>
              </div>
            )}

            {/* Results */}
            <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
              {response.recommendations.map((rec, index) => (
                <RecommendationCard key={rec.product_id} recommendation={rec} rank={index + 1} />
              ))}
            </div>

            {/* Summary */}
            <div className="text-center text-sm text-gray-600 dark:text-gray-400">
              Found {response.recommendations.length} recommendations from {response.total_candidates} candidates
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

/**
 * Individual Recommendation Card Component
 */
function RecommendationCard({ recommendation, rank }: { recommendation: Recommendation; rank: number }) {
  const getMatchScoreColor = (score: number) => {
    if (score >= 0.8) return 'text-green-600 dark:text-green-400';
    if (score >= 0.6) return 'text-yellow-600 dark:text-yellow-400';
    return 'text-orange-600 dark:text-orange-400';
  };

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md overflow-hidden hover:shadow-lg transition-shadow">
      <div className="p-6">
        {/* Rank Badge */}
        <div className="flex justify-between items-start mb-4">
          <span className="bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200 text-sm font-medium px-2 py-1 rounded">
            #{rank}
          </span>
          <div className={`font-semibold ${getMatchScoreColor(recommendation.match_score)}`}>
            {(recommendation.match_score * 100).toFixed(0)}% match
          </div>
        </div>

        {/* Product Name & Price */}
        <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-1">
          {recommendation.name}
        </h3>
        <p className="text-xl font-bold text-blue-600 dark:text-blue-400 mb-4">
          ₹{recommendation.price.toLocaleString()}
        </p>

        {/* Match Details */}
        <div className="space-y-3 text-sm">
          {/* Hard Matches */}
          {recommendation.hard_matches.length > 0 && (
            <div>
              <p className="font-medium text-gray-700 dark:text-gray-300 mb-1">✓ Matches:</p>
              <ul className="text-gray-600 dark:text-gray-400 space-y-0.5">
                {recommendation.hard_matches.slice(0, 3).map((match, i) => (
                  <li key={i} className="text-xs">{match}</li>
                ))}
                {recommendation.hard_matches.length > 3 && (
                  <li className="text-xs text-gray-500">+{recommendation.hard_matches.length - 3} more</li>
                )}
              </ul>
            </div>
          )}

          {/* Rationale */}
          <div className="bg-gray-50 dark:bg-gray-700 p-3 rounded text-gray-700 dark:text-gray-300">
            {recommendation.rationale}
          </div>

          {/* Review Snippet */}
          {recommendation.review_snippet && (
            <div className="text-xs text-gray-500 dark:text-gray-400 italic">
              "{recommendation.review_snippet}"
            </div>
          )}

          {/* Gaps */}
          {recommendation.gaps.length > 0 && (
            <div className="text-xs text-orange-600 dark:text-orange-400">
              <span className="font-medium">Note:</span> {recommendation.gaps.join(', ')}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
