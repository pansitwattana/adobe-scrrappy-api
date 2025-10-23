# 📊 Stock Keyword Analysis API - Project Overview

## 🎯 Project Purpose

This backend API helps stock photographers and content creators analyze keyword opportunities by providing:

1. **Competition Analysis**: How many existing images on Adobe Stock use this keyword?
2. **Demand Analysis**: How popular is this keyword in Google searches?
3. **Keyword Discovery**: What related keywords should I consider?

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      React Client                           │
│                   (localhost:3000)                          │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/JSON
                         │ (CORS Enabled)
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                   Flask API Server                          │
│                   (localhost:5000)                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  app.py - Main API Routes                           │  │
│  │  ├─ GET  /                  (Health Check)          │  │
│  │  ├─ POST /api/competition   (Adobe Stock)           │  │
│  │  ├─ POST /api/demand        (Google Trends)         │  │
│  │  └─ POST /api/suggestions   (Google Trends)         │  │
│  └──────────────────────────────────────────────────────┘  │
│                         │                                   │
│  ┌──────────────────────┼────────────────────────────────┐ │
│  │     Service Layer    │                                │ │
│  │  ┌───────────────────▼──────────┐                    │ │
│  │  │  services/scraper.py         │                    │ │
│  │  │  - requests + BeautifulSoup  │                    │ │
│  │  │  - Adobe Stock scraping      │                    │ │
│  │  │  - Selenium fallback         │                    │ │
│  │  └──────────────────────────────┘                    │ │
│  │  ┌──────────────────────────────┐                    │ │
│  │  │  services/trends.py          │                    │ │
│  │  │  - pytrends library          │                    │ │
│  │  │  - Google Trends API         │                    │ │
│  │  │  - Demand & suggestions      │                    │ │
│  │  └──────────────────────────────┘                    │ │
│  └───────────────────────────────────────────────────────┘ │
└────────────────────────┬────────────────────────────────────┘
                         │
           ┌─────────────┴──────────────┐
           │                            │
           ▼                            ▼
    ┌──────────────┐          ┌──────────────────┐
    │ Adobe Stock  │          │ Google Trends    │
    │ (Web Scrape) │          │ (pytrends API)   │
    └──────────────┘          └──────────────────┘
```

---

## 📦 Project Structure

```
adobe-scrappy-api/
├── 📄 app.py                    # Main Flask application
├── 📄 requirements.txt          # Python dependencies
├── 📄 .env                      # Environment configuration (create manually)
├── 📄 .gitignore               # Git ignore rules
│
├── 📁 services/                # Business logic layer
│   ├── __init__.py             # Package initializer
│   ├── scraper.py              # Adobe Stock scraping service
│   └── trends.py               # Google Trends service
│
├── 📚 README.md                # Full documentation
├── 📚 QUICKSTART.md            # Quick setup guide
├── 📚 PROJECT_OVERVIEW.md      # This file
│
├── 🧪 test_api.py              # Automated testing script
├── 🚀 start.sh                 # One-command startup script
└── 📋 api-collection.json      # Postman/Insomnia collection
```

---

## 🔌 API Endpoints

### 1. Health Check
```
GET /
```
Returns API status and available endpoints.

### 2. Competition Score
```
POST /api/competition
Body: {"keyword": "sunset beach"}
```
Scrapes Adobe Stock for result count.

**Method**: `requests` + `BeautifulSoup` (primary), `Selenium` (fallback)

### 3. Demand Score
```
POST /api/demand
Body: {"keyword": "sunset beach"}
```
Fetches Google Trends data and calculates 12-month average.

**Method**: `pytrends` library

### 4. Keyword Suggestions
```
POST /api/suggestions
Body: {"keyword": "sunset"}
```
Returns related keywords from Google Trends.

**Method**: `pytrends` library

---

## 🔧 Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Framework** | Flask 3.0 | Lightweight web framework |
| **CORS** | flask-cors 4.0 | Enable React client communication |
| **HTTP Client** | requests 2.31 | HTTP requests for scraping |
| **HTML Parser** | BeautifulSoup4 4.12 | Parse Adobe Stock HTML |
| **Browser Automation** | Selenium 4.15 | Fallback for JS-rendered content |
| **Trends API** | pytrends 4.9 | Google Trends data access |
| **Config** | python-dotenv 1.0 | Environment variable management |

---

## 🎨 Design Principles

### 1. **Modularity**
- Clean separation: API routes ↔ Business logic ↔ External services
- Services are independent and reusable
- Easy to test and maintain

### 2. **Robustness**
- Comprehensive error handling (try-except blocks)
- Graceful degradation (Selenium fallback)
- Consistent JSON error responses

### 3. **Developer Experience**
- Clear endpoint naming (`/api/resource`)
- Detailed error messages
- Extensive documentation
- Multiple testing methods

### 4. **React Integration**
- CORS properly configured
- JSON-only responses
- RESTful design
- Simple request/response format

---

## 🚨 Known Limitations & Warnings

### 1. **Brittle Scraper** 🔴 CRITICAL
The Adobe Stock scraper uses CSS selectors that **WILL BREAK** when Adobe updates their website.

**Impact**: `/api/competition` endpoint will fail  
**Solution**: Manual selector updates in `services/scraper.py`  
**Mitigation**: Use Selenium fallback (slow!)

### 2. **Rate Limiting**
- **Google Trends**: Excessive requests → temporary IP block
- **Adobe Stock**: Aggressive scraping → anti-bot measures

**Mitigation**: Implement request throttling in React client

### 3. **Performance**
- **Primary Method**: ~200-500ms per request
- **Selenium Fallback**: ~3-5 seconds per request
- **Google Trends**: ~1-3 seconds per request

### 4. **Legal Considerations**
- Web scraping may violate Terms of Service
- Google Trends data is for personal use
- Always check and respect `robots.txt`

---

## 🧪 Testing Strategy

### Method 1: Automated Test Suite
```bash
python test_api.py
```
Runs comprehensive tests of all endpoints with sample data.

### Method 2: Manual Testing (cURL)
```bash
curl -X POST http://localhost:5000/api/competition \
  -H "Content-Type: application/json" \
  -d '{"keyword": "test"}'
```

### Method 3: API Client (Postman/Insomnia)
Import `api-collection.json` for pre-configured requests.

### Method 4: React Integration
Direct testing from your React application.

---

## 🚀 Deployment Considerations

When deploying to production:

1. **Update CORS Settings**
   - Change `REACT_CLIENT_ORIGIN` in `.env` to production URL
   - Consider more restrictive CORS policies

2. **Environment Variables**
   - Set `FLASK_ENV=production`
   - Use secure environment variable management

3. **Rate Limiting**
   - Implement rate limiting middleware
   - Add request caching to reduce API calls

4. **Monitoring**
   - Add logging for scraper failures
   - Monitor Google Trends API usage
   - Track response times

5. **Security**
   - Add authentication/API keys
   - Implement request validation
   - Use HTTPS only

6. **Scaling**
   - Consider worker processes (Gunicorn)
   - Add Redis for caching
   - Implement request queuing

---

## 📈 Future Enhancements

### High Priority
- [ ] Request caching (reduce redundant API calls)
- [ ] Rate limiting middleware
- [ ] Database for historical data
- [ ] Automated selector testing

### Medium Priority
- [ ] Support for multiple stock platforms (Shutterstock, Getty)
- [ ] Batch keyword analysis
- [ ] Export results to CSV/JSON
- [ ] Authentication system

### Low Priority
- [ ] WebSocket support for real-time updates
- [ ] Admin dashboard
- [ ] Analytics and reporting
- [ ] Multi-language support

---

## 🤝 Contributing

### How to Update Selectors (Adobe Stock Changes)

1. **Identify the Issue**
   ```bash
   # Test the endpoint
   curl -X POST http://localhost:5000/api/competition \
     -H "Content-Type: application/json" \
     -d '{"keyword": "test"}'
   
   # Look for error: "Could not extract result count"
   ```

2. **Inspect Adobe Stock HTML**
   - Open `https://stock.adobe.com/search?k=test` in browser
   - Open DevTools (F12)
   - Find the element showing result count
   - Note the CSS selector or class name

3. **Update Scraper**
   - Open `services/scraper.py`
   - Go to `_extract_result_count()` method
   - Add new selector to `possible_selectors` list
   - Test again

4. **Document Changes**
   - Add comment with date and what changed
   - Update this document if needed

---

## 📞 Support & Resources

- **Full Documentation**: See `README.md`
- **Quick Setup**: See `QUICKSTART.md`
- **API Testing**: Run `test_api.py`
- **API Collection**: Import `api-collection.json`

---

## 📝 License & Legal

This is an educational project demonstrating web scraping and API design.

**Important Notes**:
- Web scraping may violate Terms of Service
- Google Trends data should be used responsibly
- Always respect `robots.txt`
- Consider legal implications before deploying

**Recommendation**: For production use, consider official APIs or paid services.

---

**Built with ❤️ for stock photographers and content creators**

Last Updated: October 2025
Version: 1.0.0

