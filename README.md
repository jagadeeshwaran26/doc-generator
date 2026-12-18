# AI Documentation Generator

Upload Python files (or a .zip) and get docstrings, a README, API docs and an architecture diagram.

## Run it
1. Install Python 3.11+
2. In this folder:
   ```
   python -m venv venv
   venv\Scripts\activate          (Windows)   |   source venv/bin/activate   (Mac/Linux)
   pip install -r requirements.txt
   ```
3. Get a free key at https://aistudio.google.com and set it:
   ```
   set GEMINI_API_KEY=your_key        (Windows)   |   export GEMINI_API_KEY=your_key   (Mac/Linux)
   ```
   Without a key the app still runs in demo mode.
4. Start the server:
   ```
   cd backend
   uvicorn main:app --reload
   ```
5. Open http://127.0.0.1:8000 and upload the files inside `samples/`.

## Files
- `backend/parser.py`  reads code with Python's `ast` module
- `backend/ai.py`      the one function that talks to Gemini
- `backend/main.py`    FastAPI server and the /api/generate endpoint
- `frontend/index.html` the web page
