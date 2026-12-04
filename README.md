# Resume & Job Description ATS Analyzer

A full-stack Python web application that parses PDF resumes, compares them against target job descriptions using NLP (**TF-IDF + Cosine Similarity**) and regex skill extraction, and generates explainable match scores, skill-gap diagnostics, and actionable resume recommendations.
Try here: https://ats-resume-analyzer-ow8g.onrender.com/

## System Architecture
- **Backend (`main.py`):** FastAPI REST API with structured logging, file validation, exception handling, and automatic SQLite lifecycle initialization.
- **NLP & Scoring Engine (`analyzer.py`):** Extracts text via `pypdf`, normalizes skill synonyms via word-boundary regex, and calculates a weighted **70% Skill Match + 30% TF-IDF Context Similarity** score using `scikit-learn`.
- **Database Layer (`database.py`):** SQLite persistence (`ats_scans.db`) storing scan history, best-fit role rankings, and missing skill logs.
- **Frontend (`index.html`):** Responsive single-page dashboard for uploading resumes, inspecting skill badges, and comparing target roles.

## Database Schema (`scans` Table)
| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | `INTEGER PRIMARY KEY` | Auto-incrementing scan ID |
| `role` | `TEXT NOT NULL` | Target job title |
| `ats_score` | `REAL NOT NULL` | Weighted ATS match percentage |
| `matched_skills` | `TEXT` | Comma-separated matched skills |
| `missing_skills` | `TEXT` | Comma-separated missing skills |
| `created_at` | `TEXT NOT NULL` | Scan timestamp (`YYYY-MM-DD HH:MM`) |

## API Endpoints
- `GET /` — Serves the interactive web interface
- `POST /analyze` — Accepts `role`, `job_description`, and `resume` (`.pdf`), returns ATS score, skill breakdown, and recommendations
- `GET /history` — Returns the 10 most recent scans
- `GET /analytics` — Returns total roles tested, best-fit role, and recent scan summary

## Local Setup Instructions
1. Clone the repository: `git clone <your-github-repo-url>`
2. Create and activate a virtual environment: `python -m venv venv`
3. Install dependencies: `pip install -r requirements.txt`
4. Run the server: `uvicorn main:app --reload`
5. Open `[http://127.0.0.1:8000](http://127.0.0.1:8000)` in your browser.
