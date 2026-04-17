# Gentle Error AI Directory

A Python Streamlit app showcasing an AI tool directory with local recommendations and optional Gemini/Firebase/Mongo integrations.

## What is included

- `app.py` — Streamlit application entrypoint.
- `ai_tools_data.py` — curated AI tool categories, links, and quick-start packs.
- `.streamlit/secrets.toml` — placeholder secrets file.
- `requirements.txt` — Python dependencies.
- `.gitignore` — recommended ignore rules for local environments.

## Setup

1. Create a Python virtual environment:

```bash
python3 -m venv .venv
```

2. Activate the virtual environment:

```bash
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Run the app:

```bash
streamlit run app.py
```

## Streamlit secrets

The app reads API keys from `.streamlit/secrets.toml` or environment variables.

Example keys to add to `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "your_gemini_api_key_here"
GEMINI_MODEL = "gemini-3-flash-preview"

# Optional storage backend
# FIREBASE_DATABASE_URL = "https://..."
# FIREBASE_API_KEY = "..."
# FIREBASE_PROJECT_ID = "..."
# MONGODB_URI = "mongodb+srv://<username>:<password>@cluster.example.com/dbname"
```

## GitHub deployment notes

- This project is not yet initialized as a Git repository. To publish on GitHub:

```bash
git init
git add .
git commit -m "Initial commit"
```

- For hosting the app, use Streamlit Community Cloud, Render, or another Python host. GitHub itself stores the repo but does not host Streamlit apps directly.

## Cleanup suggestions

- Remove `app copy.py` if it is a duplicate and not part of the final application.
- Keep `.streamlit/secrets.toml` local and do not commit API keys.
