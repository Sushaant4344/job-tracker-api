from fastapi import FastAPI, status  # type: ignore[import-not-found]
from job_database import get_db_connection, initialize_database
from schemas import JobCreate

app = FastAPI(title="Job & Internship Tracker API")

# Make sure the table exists whenever the server starts
initialize_database()

@app.get("/")
def read_root():
    return {"message": "Job Tracker API is running!"}

@app.get("/health")
def health_check():
    return {"status": "ok", "version": 1}

@app.post("/jobs", status_code=status.HTTP_201_CREATED)
def create_job(job: JobCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO jobs (title, description, company, location, source,
                          date_posted, date_applied, response_date, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            job.title,
            job.description,
            job.company,
            job.location,
            job.source,
            job.date_posted.isoformat() if job.date_posted else None,
            job.date_applied.isoformat() if job.date_applied else None,
            job.response_date.isoformat() if job.response_date else None,
            job.status,
        ),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return {"id": new_id, **job.model_dump()}

@app.get("/jobs")
def get_all_jobs():
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM jobs ORDER BY date_applied DESC").fetchall()
    conn.close()
    # Convert sqlite3.Row objects into normal Python dicts for JSON
    return [dict(row) for row in rows]

