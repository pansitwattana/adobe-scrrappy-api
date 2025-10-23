# 🎨 Stock Keyword Analysis API

A Flask-based backend API that analyzes stock photography keywords by providing:
- **Competition Score**: Number of search results on Adobe Stock
- **Demand Score**: Google Trends search interest (12-month average)
- **Keyword Suggestions**: Related keywords from Google Trends

This API is designed to serve a React frontend client (e.g., running on `localhost:3000`).

---

## 📋 Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Endpoints](#api-endpoints)
- [Testing with cURL](#testing-with-curl)
- [Important Warnings](#important-warnings)
- [Troubleshooting](#troubleshooting)

---

## ✨ Features

- **Competition Analysis**: Scrapes Adobe Stock to count search results for a keyword
- **Demand Analysis**: Uses Google Trends to calculate search interest over 12 months
- **Keyword Suggestions**: Fetches related keywords and rising queries
- **CORS Enabled**: Fully configured to work with React clients
- **Robust Error Handling**: Returns consistent JSON error responses
- **Modular Design**: Clean separation of concerns with service modules

---

## 🛠 Tech Stack

- **Framework**: Flask 3.0
- **CORS**: flask-cors 4.0
- **API Documentation**: Flasgger 0.9.7 (Swagger/OpenAPI)
- **Scraping**: requests + BeautifulSoup4 (with Selenium fallback)
- **Trends API**: pytrends 4.9
- **Environment**: python-dotenv

---

## 📁 Project Structure

```
adobe-scrappy-api/
├── app.py                  # Main Flask application with API routes
├── requirements.txt        # Python dependencies
├── .env                    # Environment configuration (create this)
├── .gitignore             # Git ignore rules
├── README.md              # This file
└── services/
    ├── __init__.py        # Services package
    ├── scraper.py         # Adobe Stock scraper (requests + BeautifulSoup)
    └── trends.py          # Google Trends service (pytrends)
```

---

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Clone the Repository

```bash
cd /Users/geneusdna/JjsHobby/gemini-script/adobe-scrappy-api
```

### Step 2: Create a Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Create Environment File

Create a `.env` file in the project root:

```bash
# API Configuration
FLASK_ENV=development
PORT=5000

# Adobe Stock Configuration
ADOBE_STOCK_SEARCH_URL=https://stock.adobe.com/search

# React Client Origin (for CORS)
REACT_CLIENT_ORIGIN=http://localhost:3000
```

---

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_ENV` | Environment mode (`development` or `production`) | `production` |
| `PORT` | Server port | `5000` |
| `ADOBE_STOCK_SEARCH_URL` | Adobe Stock search base URL | `https://stock.adobe.com/search` |
| `REACT_CLIENT_ORIGIN` | React client URL for CORS | `http://localhost:3000` |

### CORS Configuration

The API is configured to accept requests from your React client. By default, it allows:
- Origin: `http://localhost:3000`
- Methods: `GET`, `POST`, `OPTIONS`
- Headers: `Content-Type`

To allow additional origins, modify the CORS configuration in `app.py`.

---

## 🎯 Usage

### Start the Server

```bash
python app.py
```

You should see:

```
============================================================
🚀 Stock Keyword Analysis API
============================================================
Server running on: http://localhost:5000
React client origin: http://localhost:3000
Debug mode: True
============================================================

📋 Available endpoints:
  GET  http://localhost:5000/
  POST http://localhost:5000/api/competition
  POST http://localhost:5000/api/demand
  POST http://localhost:5000/api/suggestions

⚠️  WARNING: The Adobe Stock scraper uses brittle CSS selectors
    that WILL BREAK when Adobe updates their website!
============================================================
```

### Access the API

- **Health Check**: Open `http://localhost:5000` in your browser
- **From React**: Your React app can now make requests to the API endpoints

---

## 📚 Interactive API Documentation

This API includes **Swagger/OpenAPI documentation** powered by Flasgger!

### Access the Swagger UI

Once the server is running, open your browser and go to:

```
http://localhost:5000/docs
```

The Swagger UI provides:
- **Interactive testing** - Test all endpoints directly from your browser
- **Request examples** - Pre-filled example requests for each endpoint
- **Response schemas** - See exactly what to expect in responses
- **Parameter documentation** - Detailed info about required/optional fields
- **No code required** - Test your API without writing any code!

### OpenAPI Specification

You can also access the raw OpenAPI spec at:

```
http://localhost:5000/apispec.json
```

This JSON file can be imported into tools like Postman, Insomnia, or used to generate client SDKs.

---

## 📡 API Endpoints

### 1. Health Check

**Endpoint**: `GET /`

**Response**:
```json
{
  "message": "Stock Keyword Analysis API",
  "version": "1.0.0",
  "status": "running",
  "endpoints": {
    "competition": "POST /api/competition",
    "demand": "POST /api/demand",
    "suggestions": "POST /api/suggestions"
  },
  "documentation": "/docs (Swagger UI)"
}
```

---

### 2. Get Competition Score

**Endpoint**: `POST /api/competition`

**Description**: Scrapes Adobe Stock to count search results for a keyword.

**Request Body**:
```json
{
  "keyword": "sunset beach"
}
```

**Success Response** (200):
```json
{
  "keyword": "sunset beach",
  "competition_score": 1234567
}
```

**Error Response** (500):
```json
{
  "error": "Could not extract result count",
  "details": "The result count element was not found. Adobe Stock may have changed their HTML structure...",
  "suggestion": "You may need to use Selenium as a fallback (WARNING: very slow)"
}
```

**Method**: 
- Primary: `requests` + `BeautifulSoup` (fast, ~200ms)
- Fallback: `Selenium` (slow, ~3-5 seconds) - only if needed

---

### 3. Get Demand Score

**Endpoint**: `POST /api/demand`

**Description**: Fetches Google Trends data and calculates a 12-month average demand score.

**Request Body**:
```json
{
  "keyword": "sunset beach"
}
```

**Success Response** (200):
```json
{
  "keyword": "sunset beach",
  "demand_score": 82,
  "timeframe": "12 months",
  "details": {
    "max": 100,
    "min": 65,
    "current": 78
  }
}
```

**Error Response** (500):
```json
{
  "error": "No data available",
  "details": "Google Trends returned no data for this keyword..."
}
```

**Method**: Uses `pytrends` library to fetch Google Trends data

---

### 4. Get Keyword Suggestions

**Endpoint**: `POST /api/suggestions`

**Description**: Fetches related keywords and rising queries from Google Trends.

**Request Body**:
```json
{
  "keyword": "sunset"
}
```

**Success Response** (200):
```json
{
  "keyword": "sunset",
  "suggestions": [
    "sunset beach",
    "sunset photography",
    "sunset colors",
    "golden hour sunset",
    "sunset landscape"
  ],
  "count": 5
}
```

**Empty Results Response** (200):
```json
{
  "keyword": "veryobscurekeyword123",
  "suggestions": [],
  "count": 0,
  "message": "No related keywords found. The keyword may be too niche or have very low search volume."
}
```

**Method**: Uses `pytrends` library to fetch related queries

---

## 🧪 Testing the API

### Method 1: Swagger UI (Recommended)

The easiest way to test your API is through the **interactive Swagger UI**:

1. Start the server: `python app.py`
2. Open your browser: `http://localhost:5000/docs`
3. Click on any endpoint (e.g., `POST /api/competition`)
4. Click "Try it out"
5. Enter your test data (e.g., `{"keyword": "sunset beach"}`)
6. Click "Execute"
7. See the response instantly!

**No cURL commands needed!** The Swagger UI handles everything for you.

---

### Method 2: cURL Commands

If you prefer command-line testing:

#### Test Competition Endpoint

```bash
curl -X POST http://localhost:5000/api/competition \
  -H "Content-Type: application/json" \
  -d '{"keyword": "sunset beach"}'
```

### Test Demand Endpoint

```bash
curl -X POST http://localhost:5000/api/demand \
  -H "Content-Type: application/json" \
  -d '{"keyword": "sunset beach"}'
```

### Test Suggestions Endpoint

```bash
curl -X POST http://localhost:5000/api/suggestions \
  -H "Content-Type: application/json" \
  -d '{"keyword": "sunset"}'
```

---

## ⚠️ Important Warnings

### 1. Brittle CSS Selectors

The Adobe Stock scraper uses CSS selectors to extract data from HTML. **These selectors WILL BREAK** when Adobe redesigns their website. When this happens:

1. Open `services/scraper.py`
2. Inspect Adobe Stock's HTML structure manually
3. Update the selectors in `_extract_result_count()` method

### 2. Rate Limiting

- **Google Trends**: pytrends has built-in rate limiting, but excessive requests may result in temporary blocks
- **Adobe Stock**: Too many rapid requests may trigger anti-bot measures

**Recommendation**: Implement request throttling in your React client (e.g., debounce search inputs).

### 3. Selenium Fallback

If the `requests` + `BeautifulSoup` method fails (because Adobe loads content via JavaScript), you can use the Selenium fallback in `services/scraper.py`:

```python
from services.scraper import get_competition_score_selenium
result = get_competition_score_selenium(keyword)
```

**WARNING**: This method is **EXTREMELY SLOW** (3-5 seconds vs. 200ms) and will significantly degrade your React app's UX.

### 4. CORS Configuration

Ensure the `REACT_CLIENT_ORIGIN` in `.env` matches your React app's URL. If deploying to production, update this value accordingly.

---

## 🐛 Troubleshooting

### Issue: "CORS Error" in React App

**Solution**: 
1. Verify `.env` has `REACT_CLIENT_ORIGIN=http://localhost:3000`
2. Restart the Flask server
3. Clear browser cache

### Issue: "Could not extract result count"

**Solution**: 
1. Adobe Stock likely changed their HTML structure
2. Open `services/scraper.py` and update the CSS selectors
3. Alternatively, switch to the Selenium fallback (slow!)

### Issue: "Failed to fetch Google Trends data"

**Solution**: 
1. Check your internet connection
2. The keyword may be too obscure (try a more common keyword)
3. You may have been rate-limited (wait 5-10 minutes)

### Issue: Import errors

**Solution**:
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

---

## 📚 React Client Integration Example

Here's a sample React function to call the API:

```javascript
// api.js
const API_BASE_URL = 'http://localhost:5000';

export const getCompetitionScore = async (keyword) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/competition`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ keyword }),
    });
    return await response.json();
  } catch (error) {
    console.error('Competition API error:', error);
    throw error;
  }
};

export const getDemandScore = async (keyword) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/demand`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ keyword }),
    });
    return await response.json();
  } catch (error) {
    console.error('Demand API error:', error);
    throw error;
  }
};

export const getSuggestions = async (keyword) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/suggestions`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ keyword }),
    });
    return await response.json();
  } catch (error) {
    console.error('Suggestions API error:', error);
    throw error;
  }
};
```

---

## 🚧 Future Enhancements

- [ ] Add request caching to reduce API calls
- [ ] Implement rate limiting middleware
- [ ] Add database for storing historical data
- [ ] Create comprehensive test suite
- [ ] Add authentication for production use
- [ ] Support for multiple stock photo platforms

---

## 📝 License

This project is for educational purposes. Be mindful of:
- Adobe Stock's Terms of Service regarding scraping
- Google Trends API fair use policies

---

## 🤝 Contributing

This is a DIY scraping project. Contributions welcome, but remember:
- Web scraping is inherently brittle
- Selectors will break when websites update
- Always respect robots.txt and Terms of Service

---

**Happy Scraping! 🚀**

