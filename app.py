"""
Stock Keyword Analysis API
A Flask backend API for analyzing stock photography keywords through competition
and demand metrics, plus keyword suggestions.

This API serves a React client and provides three main endpoints:
1. POST /api/competition - Get Adobe Stock competition score
2. POST /api/demand - Get Google Trends demand score
3. POST /api/suggestions - Get keyword suggestions from Google Trends
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from flasgger import Swagger
from dotenv import load_dotenv
import os

from services.scraper import AdobeStockScraper
from services.trends import GoogleTrendsService

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Swagger configuration
swagger_config = {
    "headers": [],
    "specs": [
        {
            "endpoint": "apispec",
            "route": "/apispec.json",
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/docs"
}

swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "Stock Keyword Analysis API",
        "description": "A comprehensive API for analyzing stock photography keywords through competition metrics, demand analysis, and keyword suggestions. Built with Flask and designed to serve React clients.",
        "contact": {
            "name": "API Support",
            "url": "https://github.com/yourusername/adobe-scrappy-api"
        },
        "version": "1.0.0"
    },
    "host": f"localhost:{os.getenv('PORT', 5000)}",
    "basePath": "/",
    "schemes": ["http"],
    "tags": [
        {
            "name": "Health",
            "description": "API health check endpoints"
        },
        {
            "name": "Analysis",
            "description": "Keyword analysis endpoints"
        }
    ]
}

# Initialize Swagger
swagger = Swagger(app, config=swagger_config, template=swagger_template)

# CRITICAL: Enable CORS for React client
# This allows your React app (localhost:3000) to communicate with this backend
react_origin = os.getenv('REACT_CLIENT_ORIGIN', 'http://localhost:3000')
CORS(app, resources={
    r"/api/*": {
        "origins": [react_origin, "http://localhost:3000"],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type"]
    }
})

# Initialize services
scraper = AdobeStockScraper()
trends_service = GoogleTrendsService()


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/', methods=['GET'])
def home():
    """
    Health check endpoint
    ---
    tags:
      - Health
    responses:
      200:
        description: API status and available endpoints
        schema:
          type: object
          properties:
            message:
              type: string
              example: Stock Keyword Analysis API
            version:
              type: string
              example: 1.0.0
            status:
              type: string
              example: running
            endpoints:
              type: object
              properties:
                competition:
                  type: string
                  example: POST /api/competition
                demand:
                  type: string
                  example: POST /api/demand
                suggestions:
                  type: string
                  example: POST /api/suggestions
            documentation:
              type: string
              example: /docs (Swagger UI)
    """
    return jsonify({
        "message": "Stock Keyword Analysis API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "competition": "POST /api/competition",
            "demand": "POST /api/demand",
            "suggestions": "POST /api/suggestions"
        },
        "documentation": "/docs (Swagger UI)"
    })


@app.route('/api/competition', methods=['POST'])
def get_competition():
    """
    Get competition score from Adobe Stock
    ---
    tags:
      - Analysis
    parameters:
      - in: body
        name: body
        required: true
        description: Keyword to analyze
        schema:
          type: object
          required:
            - keyword
          properties:
            keyword:
              type: string
              example: sunset beach
              description: The keyword to search on Adobe Stock
    responses:
      200:
        description: Successfully retrieved competition score
        schema:
          type: object
          properties:
            keyword:
              type: string
              example: sunset beach
            competition_score:
              type: integer
              example: 1234567
              description: Number of search results on Adobe Stock
      400:
        description: Invalid request (missing keyword)
        schema:
          type: object
          properties:
            error:
              type: string
              example: Missing keyword
            details:
              type: string
              example: Request must include a 'keyword' field
      500:
        description: Server error (scraping failed)
        schema:
          type: object
          properties:
            error:
              type: string
              example: Scraping failed
            details:
              type: string
              example: Could not extract result count
            suggestion:
              type: string
              example: You may need to use Selenium as a fallback
    """
    try:
        # Validate request
        data = request.get_json()
        
        if not data:
            return jsonify({
                "error": "Invalid request",
                "details": "Request body must be JSON"
            }), 400
        
        keyword = data.get('keyword', '').strip()
        
        if not keyword:
            return jsonify({
                "error": "Missing keyword",
                "details": "Request must include a 'keyword' field"
            }), 400
        
        # Get competition score
        result = scraper.get_competition_score(keyword)
        
        # Check if there was an error
        if 'error' in result:
            return jsonify(result), 500
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            "error": "Server error",
            "details": str(e)
        }), 500


@app.route('/api/demand', methods=['POST'])
def get_demand():
    """
    Get demand score from Google Trends
    ---
    tags:
      - Analysis
    parameters:
      - in: body
        name: body
        required: true
        description: Keyword to analyze
        schema:
          type: object
          required:
            - keyword
          properties:
            keyword:
              type: string
              example: photography
              description: The keyword to analyze on Google Trends
    responses:
      200:
        description: Successfully retrieved demand score
        schema:
          type: object
          properties:
            keyword:
              type: string
              example: photography
            demand_score:
              type: integer
              example: 82
              description: Average search interest over 12 months (0-100)
            timeframe:
              type: string
              example: 12 months
            details:
              type: object
              properties:
                max:
                  type: integer
                  example: 100
                  description: Maximum interest in the period
                min:
                  type: integer
                  example: 65
                  description: Minimum interest in the period
                current:
                  type: integer
                  example: 78
                  description: Most recent interest value
      400:
        description: Invalid request (missing keyword)
        schema:
          type: object
          properties:
            error:
              type: string
            details:
              type: string
      500:
        description: Server error (Google Trends failed)
        schema:
          type: object
          properties:
            error:
              type: string
              example: Failed to fetch Google Trends data
            details:
              type: string
    """
    try:
        # Validate request
        data = request.get_json()
        
        if not data:
            return jsonify({
                "error": "Invalid request",
                "details": "Request body must be JSON"
            }), 400
        
        keyword = data.get('keyword', '').strip()
        
        if not keyword:
            return jsonify({
                "error": "Missing keyword",
                "details": "Request must include a 'keyword' field"
            }), 400
        
        # Get demand score
        result = trends_service.get_demand_score(keyword)
        
        # Check if there was an error
        if 'error' in result:
            return jsonify(result), 500
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            "error": "Server error",
            "details": str(e)
        }), 500


@app.route('/api/suggestions', methods=['POST'])
def get_suggestions():
    """
    Get keyword suggestions from Google Trends
    ---
    tags:
      - Analysis
    parameters:
      - in: body
        name: body
        required: true
        description: Seed keyword for suggestions
        schema:
          type: object
          required:
            - keyword
          properties:
            keyword:
              type: string
              example: sunset
              description: The seed keyword to get related suggestions for
    responses:
      200:
        description: Successfully retrieved keyword suggestions
        schema:
          type: object
          properties:
            keyword:
              type: string
              example: sunset
            suggestions:
              type: array
              items:
                type: string
              example: ["sunset beach", "sunset photography", "sunset colors"]
              description: List of related keywords
            count:
              type: integer
              example: 3
              description: Number of suggestions returned
            message:
              type: string
              example: No related keywords found
              description: Optional message when no suggestions available
      400:
        description: Invalid request (missing keyword)
        schema:
          type: object
          properties:
            error:
              type: string
            details:
              type: string
      500:
        description: Server error (failed to fetch suggestions)
        schema:
          type: object
          properties:
            error:
              type: string
              example: Failed to fetch suggestions
            details:
              type: string
    """
    try:
        # Validate request
        data = request.get_json()
        
        if not data:
            return jsonify({
                "error": "Invalid request",
                "details": "Request body must be JSON"
            }), 400
        
        keyword = data.get('keyword', '').strip()
        
        if not keyword:
            return jsonify({
                "error": "Missing keyword",
                "details": "Request must include a 'keyword' field"
            }), 400
        
        # Get suggestions
        result = trends_service.get_keyword_suggestions(keyword)
        
        # Check if there was an error
        if 'error' in result:
            # Note: Empty suggestions is not an error, just return the result
            if result.get('suggestions') == []:
                return jsonify(result), 200
            return jsonify(result), 500
        
        return jsonify(result), 200
        
    except Exception as e:
        return jsonify({
            "error": "Server error",
            "details": str(e)
        }), 500


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        "error": "Not found",
        "details": "The requested endpoint does not exist"
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):
    """Handle 405 errors."""
    return jsonify({
        "error": "Method not allowed",
        "details": "The HTTP method is not allowed for this endpoint"
    }), 405


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({
        "error": "Internal server error",
        "details": str(error)
    }), 500


# ============================================================================
# RUN SERVER
# ============================================================================

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV', 'production') == 'development'
    
    print("=" * 60)
    print("🚀 Stock Keyword Analysis API")
    print("=" * 60)
    print(f"Server running on: http://localhost:{port}")
    print(f"React client origin: {react_origin}")
    print(f"Debug mode: {debug}")
    print("=" * 60)
    print("\n📋 Available endpoints:")
    print(f"  GET  http://localhost:{port}/")
    print(f"  POST http://localhost:{port}/api/competition")
    print(f"  POST http://localhost:{port}/api/demand")
    print(f"  POST http://localhost:{port}/api/suggestions")
    print("\n📚 Documentation:")
    print(f"  🎨 Swagger UI: http://localhost:{port}/docs")
    print(f"  📄 OpenAPI Spec: http://localhost:{port}/apispec.json")
    print("\n⚠️  WARNING: The Adobe Stock scraper uses brittle CSS selectors")
    print("    that WILL BREAK when Adobe updates their website!")
    print("=" * 60)
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug
    )

