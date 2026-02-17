# Troubleshooting Guide

## Issue: Chat not working after submitting query

### Common Causes and Solutions:

1. **Opening HTML file directly (file://)**
   - ❌ DON'T: Double-click `index.html` to open it
   - ✅ DO: Access through `http://localhost:8000` in your browser
   - The server must be running and you must access the page through the server

2. **Server not running**
   - Check if server is running: Look for "Uvicorn running on http://127.0.0.1:8000" in terminal
   - Start server: `uvicorn main:app --reload --port 8000`
   - Verify: Open `http://localhost:8000/health` in browser - should show `{"status":"healthy"}`

3. **OpenAI API Quota Exceeded**
   - Check your OpenAI account billing: https://platform.openai.com/account/billing
   - Add credits or upgrade plan
   - The app will show a helpful error message if this is the issue

4. **Browser Console Errors**
   - Open browser Developer Tools (F12)
   - Check Console tab for JavaScript errors
   - Check Network tab to see if API requests are being made

5. **CORS Issues**
   - Make sure you're accessing via `http://localhost:8000`, not `file://`
   - The server has CORS enabled for all origins

### Quick Test:

1. Open browser console (F12)
2. Go to `http://localhost:8000`
3. Type a message and click Send
4. Check console for any errors
5. Check Network tab to see the API request/response

### Expected Behavior:

- When you type a message and click Send:
  - Loading spinner should appear
  - User message should appear in chat
  - After a few seconds, bot response should appear
  - If products found, they should display below chat

### If Still Not Working:

1. Check server logs in terminal for errors
2. Test API directly: `python -c "import requests; r = requests.post('http://localhost:8000/api/chat', json={'message': 'test', 'conversation_history': []}); print(r.json())"`
3. Verify `.env` file exists and has valid `OPENAI_API_KEY`

