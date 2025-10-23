/**
 * React Example Component
 * 
 * This file demonstrates how to integrate the Stock Keyword Analysis API
 * into a React application.
 * 
 * Copy this code into your React project and customize as needed.
 */

import React, { useState } from 'react';

// ============================================================================
// API Service Layer
// ============================================================================

const API_BASE_URL = 'http://localhost:5000';

const keywordAPI = {
  async getCompetition(keyword) {
    try {
      const response = await fetch(`${API_BASE_URL}/api/competition`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ keyword })
      });
      return await response.json();
    } catch (error) {
      return { error: 'Network error', details: error.message };
    }
  },

  async getDemand(keyword) {
    try {
      const response = await fetch(`${API_BASE_URL}/api/demand`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ keyword })
      });
      return await response.json();
    } catch (error) {
      return { error: 'Network error', details: error.message };
    }
  },

  async getSuggestions(keyword) {
    try {
      const response = await fetch(`${API_BASE_URL}/api/suggestions`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ keyword })
      });
      return await response.json();
    } catch (error) {
      return { error: 'Network error', details: error.message };
    }
  },

  async analyzeAll(keyword) {
    const [competition, demand, suggestions] = await Promise.all([
      this.getCompetition(keyword),
      this.getDemand(keyword),
      this.getSuggestions(keyword)
    ]);
    return { competition, demand, suggestions };
  }
};

// ============================================================================
// Example Component 1: Simple Keyword Analyzer
// ============================================================================

function SimpleKeywordAnalyzer() {
  const [keyword, setKeyword] = useState('');
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  const handleAnalyze = async () => {
    if (!keyword.trim()) {
      setError('Please enter a keyword');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const data = await keywordAPI.analyzeAll(keyword);
      setResults(data);
    } catch (err) {
      setError('Failed to analyze keyword');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="keyword-analyzer">
      <h1>Stock Keyword Analyzer</h1>
      
      <div className="input-group">
        <input
          type="text"
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleAnalyze()}
          placeholder="Enter a keyword (e.g., sunset beach)"
          disabled={loading}
        />
        <button onClick={handleAnalyze} disabled={loading}>
          {loading ? 'Analyzing...' : 'Analyze'}
        </button>
      </div>

      {error && <div className="error">{error}</div>}

      {results && (
        <div className="results">
          <ResultCard title="Competition Score" data={results.competition} />
          <ResultCard title="Demand Score" data={results.demand} />
          <SuggestionsCard data={results.suggestions} />
        </div>
      )}
    </div>
  );
}

// ============================================================================
// Example Component 2: Advanced Analyzer with Real-time Updates
// ============================================================================

function AdvancedKeywordAnalyzer() {
  const [keyword, setKeyword] = useState('');
  const [competition, setCompetition] = useState(null);
  const [demand, setDemand] = useState(null);
  const [suggestions, setSuggestions] = useState(null);
  const [loading, setLoading] = useState({
    competition: false,
    demand: false,
    suggestions: false
  });

  const fetchCompetition = async (kw) => {
    setLoading(prev => ({ ...prev, competition: true }));
    const data = await keywordAPI.getCompetition(kw);
    setCompetition(data);
    setLoading(prev => ({ ...prev, competition: false }));
  };

  const fetchDemand = async (kw) => {
    setLoading(prev => ({ ...prev, demand: true }));
    const data = await keywordAPI.getDemand(kw);
    setDemand(data);
    setLoading(prev => ({ ...prev, demand: false }));
  };

  const fetchSuggestions = async (kw) => {
    setLoading(prev => ({ ...prev, suggestions: true }));
    const data = await keywordAPI.getSuggestions(kw);
    setSuggestions(data);
    setLoading(prev => ({ ...prev, suggestions: false }));
  };

  const handleAnalyze = () => {
    if (!keyword.trim()) return;
    
    // Fetch all in parallel for fastest results
    fetchCompetition(keyword);
    fetchDemand(keyword);
    fetchSuggestions(keyword);
  };

  // Calculate opportunity score (lower competition + higher demand = better)
  const calculateOpportunity = () => {
    if (!competition?.competition_score || !demand?.demand_score) return null;
    
    const competitionScore = competition.competition_score;
    const demandScore = demand.demand_score;
    
    // Simple formula: demand / (competition / 1000000)
    // Higher is better
    const ratio = demandScore / (competitionScore / 1000000);
    
    return {
      score: Math.round(ratio * 10) / 10,
      rating: ratio > 50 ? 'Excellent' : ratio > 20 ? 'Good' : ratio > 10 ? 'Fair' : 'Poor'
    };
  };

  const opportunity = calculateOpportunity();

  return (
    <div className="advanced-analyzer">
      <h1>Advanced Stock Keyword Analyzer</h1>
      
      <div className="search-bar">
        <input
          type="text"
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleAnalyze()}
          placeholder="Enter keyword..."
        />
        <button onClick={handleAnalyze}>Analyze</button>
      </div>

      {opportunity && (
        <div className={`opportunity-score ${opportunity.rating.toLowerCase()}`}>
          <h2>Opportunity Score: {opportunity.score}</h2>
          <p>Rating: {opportunity.rating}</p>
        </div>
      )}

      <div className="metrics-grid">
        <MetricCard
          title="Competition"
          loading={loading.competition}
          data={competition}
          renderValue={(data) => data.competition_score?.toLocaleString()}
          error={competition?.error}
        />

        <MetricCard
          title="Demand"
          loading={loading.demand}
          data={demand}
          renderValue={(data) => `${data.demand_score}/100`}
          error={demand?.error}
        />

        <MetricCard
          title="Suggestions"
          loading={loading.suggestions}
          data={suggestions}
          renderValue={(data) => `${data.count} related keywords`}
          error={suggestions?.error}
        />
      </div>

      {suggestions?.suggestions && suggestions.suggestions.length > 0 && (
        <div className="suggestions-list">
          <h3>Related Keywords</h3>
          <ul>
            {suggestions.suggestions.map((suggestion, index) => (
              <li key={index}>
                <button onClick={() => setKeyword(suggestion)}>
                  {suggestion}
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

// ============================================================================
// Helper Components
// ============================================================================

function ResultCard({ title, data }) {
  if (data?.error) {
    return (
      <div className="result-card error">
        <h3>{title}</h3>
        <p className="error-message">{data.error}</p>
        <p className="error-details">{data.details}</p>
      </div>
    );
  }

  return (
    <div className="result-card">
      <h3>{title}</h3>
      <div className="result-content">
        {JSON.stringify(data, null, 2)}
      </div>
    </div>
  );
}

function SuggestionsCard({ data }) {
  if (data?.error) {
    return (
      <div className="suggestions-card error">
        <h3>Keyword Suggestions</h3>
        <p className="error-message">{data.error}</p>
      </div>
    );
  }

  if (!data?.suggestions || data.suggestions.length === 0) {
    return (
      <div className="suggestions-card">
        <h3>Keyword Suggestions</h3>
        <p>No suggestions found</p>
      </div>
    );
  }

  return (
    <div className="suggestions-card">
      <h3>Keyword Suggestions ({data.count})</h3>
      <ul>
        {data.suggestions.map((suggestion, index) => (
          <li key={index}>{suggestion}</li>
        ))}
      </ul>
    </div>
  );
}

function MetricCard({ title, loading, data, renderValue, error }) {
  return (
    <div className="metric-card">
      <h3>{title}</h3>
      {loading ? (
        <div className="loading">Loading...</div>
      ) : error ? (
        <div className="error">{error}</div>
      ) : data ? (
        <div className="value">{renderValue(data)}</div>
      ) : (
        <div className="placeholder">-</div>
      )}
    </div>
  );
}

// ============================================================================
// Example with Debouncing (for real-time search)
// ============================================================================

function useDebounce(value, delay) {
  const [debouncedValue, setDebouncedValue] = useState(value);

  React.useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedValue(value);
    }, delay);

    return () => {
      clearTimeout(handler);
    };
  }, [value, delay]);

  return debouncedValue;
}

function RealTimeKeywordAnalyzer() {
  const [keyword, setKeyword] = useState('');
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  
  const debouncedKeyword = useDebounce(keyword, 500); // Wait 500ms after typing stops

  React.useEffect(() => {
    if (debouncedKeyword.trim().length > 2) {
      analyzeKeyword(debouncedKeyword);
    }
  }, [debouncedKeyword]);

  const analyzeKeyword = async (kw) => {
    setLoading(true);
    const data = await keywordAPI.analyzeAll(kw);
    setResults(data);
    setLoading(false);
  };

  return (
    <div className="realtime-analyzer">
      <h1>Real-time Keyword Analyzer</h1>
      <input
        type="text"
        value={keyword}
        onChange={(e) => setKeyword(e.target.value)}
        placeholder="Start typing a keyword..."
      />
      {loading && <div className="loading">Analyzing...</div>}
      {results && <div className="results">{JSON.stringify(results)}</div>}
    </div>
  );
}

// ============================================================================
// CSS Styles (copy to your CSS file)
// ============================================================================

const styles = `
.keyword-analyzer {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
}

.input-group {
  display: flex;
  gap: 1rem;
  margin-bottom: 2rem;
}

.input-group input {
  flex: 1;
  padding: 0.75rem;
  font-size: 1rem;
  border: 2px solid #ddd;
  border-radius: 8px;
}

.input-group button {
  padding: 0.75rem 2rem;
  font-size: 1rem;
  background: #007bff;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
}

.input-group button:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.results {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 1rem;
}

.result-card {
  padding: 1.5rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  background: white;
}

.result-card.error {
  border-color: #dc3545;
  background: #fff5f5;
}

.error {
  color: #dc3545;
  padding: 1rem;
  background: #fff5f5;
  border-radius: 8px;
  margin: 1rem 0;
}

.opportunity-score {
  padding: 2rem;
  text-align: center;
  border-radius: 12px;
  margin: 2rem 0;
}

.opportunity-score.excellent { background: #d4edda; color: #155724; }
.opportunity-score.good { background: #d1ecf1; color: #0c5460; }
.opportunity-score.fair { background: #fff3cd; color: #856404; }
.opportunity-score.poor { background: #f8d7da; color: #721c24; }

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin: 2rem 0;
}

.metric-card {
  padding: 1.5rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  text-align: center;
}

.metric-card .value {
  font-size: 2rem;
  font-weight: bold;
  color: #007bff;
}

.suggestions-list {
  margin: 2rem 0;
  padding: 1.5rem;
  border: 1px solid #ddd;
  border-radius: 8px;
}

.suggestions-list ul {
  list-style: none;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 0.5rem;
}

.suggestions-list button {
  width: 100%;
  padding: 0.5rem;
  background: #f8f9fa;
  border: 1px solid #ddd;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s;
}

.suggestions-list button:hover {
  background: #007bff;
  color: white;
  border-color: #007bff;
}

.loading {
  text-align: center;
  padding: 2rem;
  color: #6c757d;
}
`;

// ============================================================================
// Export Components
// ============================================================================

export default SimpleKeywordAnalyzer;
export { 
  AdvancedKeywordAnalyzer, 
  RealTimeKeywordAnalyzer,
  keywordAPI 
};

