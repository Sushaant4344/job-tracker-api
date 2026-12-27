from fastapi import FastAPI, status,HTTPException  # type: ignore[import-not-found]
from job_database import get_db_connection, initialize_database
from schemas import JobCreate, JobUpdate
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from datetime import date
from email_parser import parse_job_email
from schemas import JobCreate, JobUpdate, EmailIngest

app = FastAPI(title="Internify API")
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def serve_frontend():
    return FileResponse("static/index.html")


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

@app.get("/jobs/{job_id}")
def get_job(job_id: int):
    conn = get_db_connection()
    row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return dict(row)

@app.patch("/jobs/{job_id}")
def update_job(job_id: int, job_update: JobUpdate):
    # Only include fields the user actually sent in the request
    updates = job_update.model_dump(mode="json", exclude_unset=True)

    if not updates:
        raise HTTPException(status_code=400, detail="No fields provided to update")

    set_clause = ", ".join(f"{column} = ?" for column in updates.keys())
    values = list(updates.values()) + [job_id]

    conn = get_db_connection()
    cursor = conn.execute(f"UPDATE jobs SET {set_clause} WHERE id = ?", values)
    conn.commit()
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Job not found")

    updated_row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    conn.close()
    return dict(updated_row)

@app.delete("/jobs/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(job_id: int):
    conn = get_db_connection()
    cursor = conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
    conn.commit()
    conn.close()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Job not found")
    return None


@app.get("/analytics/summary")
def get_analytics_summary():
    conn = get_db_connection()

    # 1. Total applications
    total = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]

    # 2. Funnel breakdown by status
    status_rows = conn.execute(
        "SELECT status, COUNT(*) AS count FROM jobs GROUP BY status"
    ).fetchall()
    by_status = {row["status"]: row["count"] for row in status_rows}

    # 3. Response rate (anything that isn't still 'applied' or 'ghosted')
    responded = conn.execute(
        """
        SELECT COUNT(*) FROM jobs
        WHERE status IN ('oa', 'interview', 'offer', 'rejected')
        """
    ).fetchone()[0]
    response_rate = round((responded / total) * 100, 1) if total > 0 else 0.0

    # 4. Average days to hear back (only rows with a response_date)
    avg_days_row = conn.execute(
        """
        SELECT ROUND(AVG(julianday(response_date) - julianday(date_applied)), 1)
        FROM jobs
        WHERE response_date IS NOT NULL
        """
    ).fetchone()
    avg_days_to_response = avg_days_row[0]  # None if no responses yet

    # 5. Breakdown by source (e.g., LinkedIn, Referral, Company Site)
    source_rows = conn.execute(
        """
        SELECT COALESCE(source, 'unknown') AS source, COUNT(*) AS count
        FROM jobs
        GROUP BY COALESCE(source, 'unknown')
        ORDER BY count DESC
        """
    ).fetchall()
    by_source = {row["source"]: row["count"] for row in source_rows}

    conn.close()

    return {
        "total_applications": total,
        "response_rate_percent": response_rate,
        "avg_days_to_response": avg_days_to_response,
        "by_status": by_status,
        "by_source": by_source,
    }



@app.post("/jobs/ingest-email")
def ingest_email(email: EmailIngest):
    parsed = parse_job_email(email.subject, email.sender, email.body)
    event_date = (email.received_date or date.today()).isoformat()

    conn = get_db_connection()
    existing = conn.execute(
        """
        SELECT * FROM jobs
        WHERE LOWER(company) = LOWER(?) AND LOWER(title) = LOWER(?)
        """,
        (parsed["company"], parsed["title"]),
    ).fetchone()

    if existing:
        # Update existing application instead of creating a duplicate
        response_date = event_date if parsed["status"] in ("oa", "interview", "offer", "rejected") else existing["response_date"]
        conn.execute(
            "UPDATE jobs SET status = ?, response_date = ? WHERE id = ?",
            (parsed["status"], response_date, existing["id"]),
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM jobs WHERE id = ?", (existing["id"],)).fetchone()
        conn.close()
        return {"action": "updated", "parsed": parsed, "job": dict(updated)}

    # Otherwise create a new job record
    response_date = event_date if parsed["status"] in ("oa", "interview", "offer", "rejected") else None
    cursor = conn.execute(
        """
        INSERT INTO jobs (title, description, company, location, source,
                          date_posted, date_applied, response_date, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            parsed["title"],
            f"Auto-imported from email: {email.subject}",
            parsed["company"],
            None,
            "Email",
            None,
            event_date,
            response_date,
            parsed["status"],
        ),
    )
    conn.commit()
    new_job = conn.execute("SELECT * FROM jobs WHERE id = ?", (cursor.lastrowid,)).fetchone()
    conn.close()
    return {"action": "created", "parsed": parsed, "job": dict(new_job)}
