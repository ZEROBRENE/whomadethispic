# Contributing to WhoMadeThisPic

Thank you for considering contributing to WhoMadeThisPic!

## Development Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/ZEROBRENE/whomadethispic.git
   cd whomadethispic
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate    # Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the backend:
   ```bash
   cd backend
   python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
   ```

5. Open `frontend/index.html` in your browser.

## Testing

Run all backend tests:
```bash
cd backend
python -m pytest tests/ -v
```

## Project Structure

- `backend/` — FastAPI backend with forensic, metadata, C2PA, and ML modules.
- `frontend/` — HTML/CSS/JS frontend.
- `tests/` — Backend test suite.
- `.github/workflows/` — CI configuration.

## Code Style

- Python: PEP 8, type hints where practical.
- JavaScript: Vanilla JS, ES6+, no framework.
- Commit messages: Conventional Commits (e.g., `feat:`, `fix:`, `docs:`).

## Security

Do not commit secrets, API keys, or credentials. See `SECURITY.md`.
