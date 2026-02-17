# AI-Powered Product Discovery for Edible Arrangements

## Quick Start

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set up environment variables:**
   - Copy `.env.example` to `.env`
   - Add your OpenAI API key:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```

3. **Test the Edible Arrangements API (optional):**
```bash
python test_api.py "chocolate"
```

4. **Start the server:**
```bash
uvicorn main:app --reload --port 8000
```

5. **Open your browser:**
   - ⚠️ **IMPORTANT**: Navigate to `http://localhost:8000` (NOT by opening the HTML file directly)
   - The frontend is automatically served by the FastAPI server
   - If you see connection errors, make sure the server is running

## Project Structure

```
.
├── main.py                 # FastAPI backend server (serves API + static files)
├── services/               # Business logic modules
│   ├── __init__.py
│   ├── edible_api.py      # Edible Arrangements API integration
│   └── ai_service.py      # LLM-powered product discovery
├── static/                # Frontend files
│   ├── index.html         # Main UI
│   ├── style.css          # Styling
│   └── app.js             # Frontend JavaScript
├── test_api.py            # Test script for API integration
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variable template
├── TECHNICAL_WRITEUP.md   # Technical documentation (2 pages)
└── README.md              # This file
```

## Features

- 🤖 **AI-Powered Chat Interface**: Natural language product discovery
- 🔍 **Smart Product Search**: Intelligent keyword extraction and search
- 💬 **Conversational Recommendations**: Context-aware product suggestions
- 🛡️ **Hallucination Prevention**: Strict guardrails to ensure accuracy
- 📱 **Responsive Design**: Works on desktop and mobile
- 🎯 **User-Centric**: Helps without being pushy

## How It Works

1. User types a natural language query (e.g., "I need a birthday gift under $50")
2. System extracts keywords and searches Edible Arrangements catalog
3. AI analyzes products in context of user's needs
4. Personalized recommendations are displayed with explanations
5. User can ask follow-up questions or request comparisons

## API Endpoints

- `GET /` - Serves the main HTML page
- `GET /health` - Health check endpoint
- `POST /api/chat` - Main chat endpoint for product discovery
- `POST /api/search` - Direct product search
- `POST /api/compare` - Compare multiple products

## Technology Stack

- **Backend**: FastAPI (Python)
- **AI**: OpenAI GPT-4 (main conversation), GPT-3.5-turbo (keyword extraction)
- **Frontend**: Vanilla JavaScript, HTML5, CSS3
- **API Integration**: Edible Arrangements Search API

