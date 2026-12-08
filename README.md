# Job Feed Search API

A small Python job feed and fresher-focused search API built for the Beep engineering task.

## Setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

## Run the API

```bash
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000/docs` for interactive API documentation.

Example: `GET http://127.0.0.1:8000/jobs?city=Pune&q=analyst`

The endpoint defaults to fresher jobs only. Pass `fresher_only=false` to include all experience levels.
