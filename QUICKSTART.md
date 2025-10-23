# 🚀 Quick Start Guide

Get your Stock Keyword Analysis API running in 5 minutes!

---

## ⚡ Quick Access Links

Once your server is running, you can access:
- **📚 Interactive Swagger UI**: http://localhost:5000/docs (Test APIs in browser!)
- **🏠 API Home**: http://localhost:5000
- **📄 OpenAPI Spec**: http://localhost:5000/apispec.json

---

## Option 1: Automated Setup (Recommended)

### Step 1: Run the startup script

```bash
./start.sh
```

This script will:
- Create `.env` file if it doesn't exist
- Check and activate virtual environment
- Install dependencies if needed
- Start the Flask server

---

## Option 2: Manual Setup

### Step 1: Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Create `.env` File

Create a file named `.env` in the project root:

```env
FLASK_ENV=development
PORT=5000
ADOBE_STOCK_SEARCH_URL=https://stock.adobe.com/search
REACT_CLIENT_ORIGIN=http://localhost:3000
```

### Step 4: Start the Server

```bash
python app.py
```

---

## ✅ Verify It's Working

### Method 1: Browser
Open your browser and go to:
```
http://localhost:5000
```

You should see a JSON response with API information.

### Method 2: cURL
```bash
curl http://localhost:5000
```

### Method 3: Test Script
```bash
python test_api.py
```

This will run a comprehensive test of all endpoints.

---

## 🎯 Test the Endpoints

### Test Competition Score

```bash
curl -X POST http://localhost:5000/api/competition \
  -H "Content-Type: application/json" \
  -d '{"keyword": "sunset beach"}'
```

**Expected Response:**
```json
{
  "keyword": "sunset beach",
  "competition_score": 1234567
}
```

---

### Test Demand Score

```bash
curl -X POST http://localhost:5000/api/demand \
  -H "Content-Type: application/json" \
  -d '{"keyword": "photography"}'
```

**Expected Response:**
```json
{
  "keyword": "photography",
  "demand_score": 82,
  "timeframe": "12 months",
  "details": {
    "max": 100,
    "min": 65,
    "current": 78
  }
}
```

---

### Test Keyword Suggestions

```bash
curl -X POST http://localhost:5000/api/suggestions \
  -H "Content-Type: application/json" \
  -d '{"keyword": "sunset"}'
```

**Expected Response:**
```json
{
  "keyword": "sunset",
  "suggestions": [
    "sunset beach",
    "sunset photography",
    "sunset colors"
  ],
  "count": 3
}
```

---

## 🔌 Connect Your React Client

In your React app, create an API service file:

```javascript
// src/services/api.js

const API_URL = 'http://localhost:5000';

export const keywordAPI = {
  async getCompetition(keyword) {
    const response = await fetch(`${API_URL}/api/competition`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ keyword })
    });
    return response.json();
  },

  async getDemand(keyword) {
    const response = await fetch(`${API_URL}/api/demand`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ keyword })
    });
    return response.json();
  },

  async getSuggestions(keyword) {
    const response = await fetch(`${API_URL}/api/suggestions`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ keyword })
    });
    return response.json();
  }
};
```

Then use it in your components:

```javascript
import { keywordAPI } from './services/api';

function App() {
  const [keyword, setKeyword] = useState('');
  const [results, setResults] = useState(null);

  const analyzeKeyword = async () => {
    const competition = await keywordAPI.getCompetition(keyword);
    const demand = await keywordAPI.getDemand(keyword);
    const suggestions = await keywordAPI.getSuggestions(keyword);
    
    setResults({ competition, demand, suggestions });
  };

  return (
    <div>
      <input 
        value={keyword} 
        onChange={(e) => setKeyword(e.target.value)} 
      />
      <button onClick={analyzeKeyword}>Analyze</button>
      {results && <div>{JSON.stringify(results)}</div>}
    </div>
  );
}
```

---

## 🐛 Troubleshooting

### "Address already in use"
Another process is using port 5000. Either:
- Kill the process: `lsof -ti:5000 | xargs kill`
- Change the port in `.env`: `PORT=5001`

### "Module not found"
Ensure virtual environment is activated and dependencies installed:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### "CORS error in React"
1. Check `.env` has `REACT_CLIENT_ORIGIN=http://localhost:3000`
2. Restart Flask server
3. Clear browser cache

### "Could not extract result count"
Adobe Stock changed their HTML structure. See `README.md` section on updating selectors.

---

## 📚 Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Run `python test_api.py` for comprehensive testing
- Integrate with your React application
- Deploy to production (update CORS settings!)

---

**You're all set! Happy coding! 🎉**

