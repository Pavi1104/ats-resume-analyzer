import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from analyzer import calculate_ats_score, extract_text_from_pdf
from database import get_analytics, get_history, init_db, save_scan

# Structured logging (required for Module 06)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Resume & JD ATS Analyzer API", lifespan=lifespan)


@app.get("/")
def serve_ui():
    """Serves the clean single-page web interface."""
    return FileResponse("index.html")


@app.post("/analyze")
async def analyze_resume(
    role: str = Form(...),
    job_description: str = Form(...),
    resume: UploadFile = File(...),
):
    """Accepts a PDF resume + Job Description, computes ATS score, and stores results."""
    if not resume.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    if len(job_description.strip()) < 20:
        raise HTTPException(status_code=400, detail="Please paste a complete job description.")

    try:
        file_bytes = await resume.read()
        resume_text = extract_text_from_pdf(file_bytes)
        if not resume_text:
            raise HTTPException(status_code=400, detail="Could not extract text from this PDF.")

        result = calculate_ats_score(resume_text, job_description, role)
        scan_id = save_scan(
            role=role.strip(),
            ats_score=result["ats_score"],
            matched=result["matched_skills"],
            missing=result["missing_skills"],
        )
        logger.info("Analyzed scan #%s for role '%s' -> Score: %s%%", scan_id, role, result["ats_score"])
        return {"scan_id": scan_id, "role": role.strip(), **result}

    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Unexpected error during resume analysis: %s", exc)
        raise HTTPException(status_code=500, detail="Internal error while analyzing resume.")


@app.get("/history")
def scan_history():
    """Returns the 10 most recent ATS scans."""
    return {"scans": get_history()}


@app.get("/analytics")
def skill_gap_analytics():
    """Returns overall scan stats and top missing skills."""
    return get_analytics()