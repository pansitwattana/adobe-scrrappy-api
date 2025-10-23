# 📚 Swagger/OpenAPI Documentation Guide

## What is Swagger?

Swagger (now OpenAPI) is an industry-standard specification for documenting RESTful APIs. It provides:

1. **Interactive UI** - Test your API directly from a web browser
2. **Automatic Documentation** - Generate docs from code annotations
3. **Client Generation** - Create SDKs in any language
4. **API Contracts** - Clear specification of inputs/outputs

---

## 🎨 Accessing the Swagger UI

### Start the Server

```bash
python app.py
```

### Open Swagger UI in Browser

```
http://localhost:5000/docs
```

You'll see a beautiful, interactive interface with all your API endpoints!

---

## 🚀 How to Use Swagger UI

### Step-by-Step Tutorial

#### 1. **View All Endpoints**

When you open `/docs`, you'll see:
- **Health** section (health check endpoint)
- **Analysis** section (competition, demand, suggestions)

Each section can be expanded by clicking on it.

#### 2. **Test an Endpoint**

Let's test the **Competition Score** endpoint:

1. Click on `POST /api/competition` to expand it
2. You'll see:
   - Endpoint description
   - Required parameters (with examples)
   - Expected responses (200, 400, 500)
3. Click the **"Try it out"** button (top right)
4. The request body becomes editable
5. Modify the example:
   ```json
   {
     "keyword": "sunset beach"
   }
   ```
6. Click **"Execute"**
7. Scroll down to see:
   - **cURL command** (copy-paste ready!)
   - **Request URL**
   - **Response body**
   - **Response headers**
   - **Response status code**

#### 3. **View Response Examples**

For each endpoint, you can see:
- **Success responses** (200) with example data
- **Error responses** (400, 500) with error formats
- **Data types** for each field (string, integer, array, etc.)

---

## 📄 OpenAPI Specification

### Download the Spec

The OpenAPI specification is available at:

```
http://localhost:5000/apispec.json
```

This JSON file contains the complete API specification in OpenAPI 2.0 format.

### What Can You Do With It?

1. **Import into Postman**
   - Postman → Import → Paste URL: `http://localhost:5000/apispec.json`
   - All endpoints automatically imported!

2. **Import into Insomnia**
   - Create → Import From → URL
   - Paste: `http://localhost:5000/apispec.json`

3. **Generate Client SDKs**
   - Use [Swagger Codegen](https://github.com/swagger-api/swagger-codegen)
   - Generate Python, JavaScript, Java, Ruby, etc. clients
   - Example:
     ```bash
     swagger-codegen generate -i http://localhost:5000/apispec.json -l python -o python-client
     ```

4. **API Contract Testing**
   - Use the spec for automated API testing
   - Tools: Dredd, Schemathesis, etc.

---

## 🎯 Swagger UI Features

### 1. **Try It Out**

Test any endpoint without writing code:
- Click "Try it out"
- Modify the request body
- Click "Execute"
- See real results instantly

### 2. **Request Examples**

Every endpoint includes example requests:
```json
{
  "keyword": "sunset beach"
}
```

Just click and modify!

### 3. **Response Schemas**

See exactly what to expect in responses:

**Success Response (200)**:
```json
{
  "keyword": "string",
  "competition_score": 1234567
}
```

**Error Response (500)**:
```json
{
  "error": "string",
  "details": "string",
  "suggestion": "string"
}
```

### 4. **cURL Generation**

After executing a request, Swagger generates the cURL command:

```bash
curl -X POST "http://localhost:5000/api/competition" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{"keyword":"sunset beach"}'
```

Copy and run this in your terminal!

### 5. **Authentication (Future)**

When you add authentication, Swagger UI will provide:
- Authorization buttons
- Token input fields
- Automatic header injection

---

## 🛠️ For Developers: How It Works

### Flasgger Configuration

The Swagger UI is configured in `app.py`:

```python
from flasgger import Swagger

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
    "specs_route": "/docs"  # Swagger UI accessible at /docs
}

swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "Stock Keyword Analysis API",
        "description": "...",
        "version": "1.0.0"
    },
    "host": "localhost:5000",
    "basePath": "/",
    "schemes": ["http"],
    "tags": [...]
}

swagger = Swagger(app, config=swagger_config, template=swagger_template)
```

### Endpoint Documentation

Each endpoint is documented using YAML in the docstring:

```python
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
        schema:
          type: object
          properties:
            keyword:
              type: string
              example: sunset beach
    responses:
      200:
        description: Successfully retrieved competition score
        schema:
          type: object
          properties:
            keyword:
              type: string
            competition_score:
              type: integer
    """
    # ... endpoint code ...
```

The `---` separator divides the regular docstring from the OpenAPI YAML spec.

---

## 📝 OpenAPI 2.0 vs 3.0

This API uses **OpenAPI 2.0** (Swagger 2.0) because Flasgger has better support for it.

### Key Differences:

| Feature | OpenAPI 2.0 | OpenAPI 3.0 |
|---------|-------------|-------------|
| Parameters | Defined per operation | Shared & reusable |
| Response Format | Simple schema | More structured |
| Security | Basic | More options |
| Examples | Limited | Multiple examples |

For most use cases, OpenAPI 2.0 is perfectly sufficient!

---

## 🎨 Customizing Swagger UI

### Change Theme/Colors

Modify `swagger_template` in `app.py`:

```python
swagger_template = {
    "swagger": "2.0",
    "info": {...},
    "uiOptions": {
        "docExpansion": "list",  # or "full", "none"
        "defaultModelsExpandDepth": 3,
        "displayRequestDuration": True
    }
}
```

### Add Security Schemes

For future authentication:

```python
swagger_template = {
    "swagger": "2.0",
    "info": {...},
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "JWT Authorization header using the Bearer scheme"
        }
    },
    "security": [{"Bearer": []}]
}
```

Then in endpoints:

```python
"""
Get competition score
---
security:
  - Bearer: []
"""
```

---

## 🔗 Resources

- **Flasgger Documentation**: https://github.com/flasgger/flasgger
- **OpenAPI 2.0 Spec**: https://swagger.io/specification/v2/
- **Swagger Editor**: https://editor.swagger.io/ (paste your apispec.json)
- **Swagger Codegen**: https://github.com/swagger-api/swagger-codegen

---

## 💡 Pro Tips

1. **Always test in Swagger UI first** before writing client code
2. **Export the OpenAPI spec** and version control it
3. **Share the `/docs` URL** with frontend developers
4. **Use Swagger Editor** to validate your spec
5. **Generate TypeScript types** from the spec for your React app

---

## 🐛 Troubleshooting

### Swagger UI not loading

**Solution**: Clear browser cache or try incognito mode

### "No API definition provided"

**Solution**: Check that Flasgger is properly initialized before routes

### Endpoint not showing in Swagger

**Solution**: Ensure the endpoint docstring has the `---` separator

### CORS errors in Swagger UI

**Solution**: CORS is already configured, but if issues persist:
```python
CORS(app, resources={r"/*": {"origins": "*"}})
```

---

**Happy API Testing! 🎉**

Use Swagger UI to make your development workflow faster and your API more accessible to everyone!

