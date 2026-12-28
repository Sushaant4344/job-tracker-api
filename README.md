# Internify — Job & Internship Tracker API

A lightweight RESTful backend API (with a built-in demo dashboard) for tracking internship and job applications, auto-populating entries from application emails, and analyzing response metrics with SQL.

- **Live Demo:** `https://internify-csjf.onrender.com'

- **Interactive API Docs (Swagger UI):** `https://YOUR-APP.onrender.com/docs`

> *Note: On Render's free tier, the SQLite database resets when the server restarts. Persistent PostgreSQL storage is planned under Future Improvements.*

## Features

- **Full CRUD Application Tracking:** Create, read, update (`PATCH`), and delete internship applications across 6 stages: `applied`, `oa`, `interview`, `offer`, `rejected`, and `ghosted`.
- **Email-to-Tracker Ingestion (`POST /jobs/ingest-email`): Parses unstructured email subjects, senders, and bodies using Python regex and keyword rules to extract company, role, and stage updates—automatically updating existing rows instead of creating duplicates.
- **SQL Analytics (`GET /analytics/summary`): Computes total applications, response rate %, average days to hear back, status breakdown, and source breakdown directly in SQLite using `GROUP BY`, `COUNT`, and `julianday`.
- **Input Validation:** Uses Pydantic schemas (`JobCreate`, `JobUpdate`, `EmailIngest`) with proper HTTP status codes (`201`, `204`, `400`, `404`, `422`).
- **Lightweight Web UI:** Served directly by FastAPI with search/status filtering, inline stage updates, a Parse Email modal, and company logo fallbacks.

## Tech Stack

- **Backend:** Python, FastAPI, Pydantic, Uvicorn
- **Database:** SQLite
- **Deployment & Tooling:** Git, GitHub, Render

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Serves the Internify web dashboard |
| `GET` | `/app` | Serves the Internify web dashboard |
| `GET` | `/health` | Health check returning status and API version |
| `GET` | `/jobs` | List all tracked applications (`date_applied DESC`) |
| `GET` | `/jobs/{job_id}` | Retrieve a single application by ID |
| `POST` | `/jobs` | Create a new application (`201 Created`) |
| `PATCH` | `/jobs/{job_id}` | Partially update an application's fields |
| `DELETE` | `/jobs/{job_id}` | Delete an application (`204 No Content`) |
| `POST` | `/jobs/ingest-email` | Parse email text to create or update an application |
| `GET` | `/analytics/summary` | Return funnel, response rate, avg response time, and source stats |

## Project Structure

```text
internify/
├── main.py              # FastAPI app and route definitions
├── job_database.py      # SQLite connection and table initialization
├── schemas.py           # Pydantic request/update models
├── email_parser.py      # Regex/keyword email parsing and status classification
├── static/
│   └── index.html       # Lightweight demo UI
├── requirements.txt     # Python dependencies
└── .gitignore
```

## Run Locally

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/YOUR-USERNAME/internify.git](https://github.com/YOUR-USERNAME/internify.git)
   cd internify
   ```

2. **Create a virtual environment and install dependencies:**
   ```bash
   python -m venv venv
   source venv/bin/activate   # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Start the server:**
   ```bash
   uvicorn main:app --reload
   ```

4. **Open in your browser:**
   - **App:** `http://127.0.0.1:8000/app`
   - **Swagger Docs:** `http://127.0.0.1:8000/docs`

## Example: `POST /jobs/ingest-email`

```json
{
  "subject": "Thank you for applying to Shopify",
  "sender": "careers@shopify.com",
  "body": "We received your application for the Backend Developer Intern position.",
  "received_date": "2026-12-20"
}
```

## Future Improvements

- Automated Gmail API sync (`gmail.readonly` OAuth) to ingest new emails directly
- Migrate from SQLite to PostgreSQL for persistent cloud storage
- Automated `pytest` unit test suite covering CRUD, deduplication, and analytics edge cases
- Follow-up reminder endpoint for applications with no response after 14+ days
