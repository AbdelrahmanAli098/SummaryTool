import sys
import os
import easyocr

from pathlib import Path
from uuid import uuid4
from typing import Dict

from fastapi import FastAPI, File, UploadFile, BackgroundTasks
from fastapi.responses import JSONResponse

from app.Summarization.bart import summarize_long_text
from app.OCR.ocr_reader import extract_text_from_bytes
from app.OCR.ocr_cleaner import clean_ocr_text
from app.core.config import get_settings

# Global Task Store
tasks_db: Dict[str, dict] = {}

app = FastAPI()

# Setup Paths
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

settings = get_settings()
UPLOAD_DIR: Path = Path(settings.UPLOAD_DIR)
PROCESSED_DIR: Path = Path(settings.PROCESSED_DIR)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def startup_event():

    app.state.ocr_reader = easyocr.Reader(['en'], gpu=True)

# THE WORKER FUNCTION
def process_pdf_background(task_id: str, contents: bytes):
    try:
        tasks_db[task_id]["status"] = "processing"

        # Sequential AI Pipeline
        extracted_text = extract_text_from_bytes(contents)
        cleaned_text = clean_ocr_text(extracted_text)
        summary = summarize_long_text(cleaned_text)

        tasks_db[task_id].update({
            "status": "completed",
            "summary": summary
        })
    except Exception as e:
        tasks_db[task_id].update({
            "status": "failed",
            "error": str(e)
        })

# THE UPLOAD ROUTE
@app.post("/upload-pdf/")
async def upload_pdf(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    try:
        contents = await file.read()

        # Filename Validation
        safe_name = Path(file.filename or "").name
        if not safe_name:
            return JSONResponse(content={"error": "Uploaded file has no filename"}, status_code=400)

        # Extension Check
        suffix = Path(safe_name).suffix.lower()
        if suffix not in settings.ALLOWED_EXTENSIONS:
            return JSONResponse(content={"error": "File type not allowed"}, status_code=400)

        # Unique Filename & Save to Disk
        unique_name = f"{Path(safe_name).stem}_{uuid4().hex}{suffix}"
        pdf_path = UPLOAD_DIR / unique_name

        with open(pdf_path, "wb") as f:
            f.write(contents)
            f.flush()
            os.fsync(f.fileno())

        # Task Management
        task_id = str(uuid4())
        tasks_db[task_id] = {"status": "pending", "filename": file.filename}

        # Trigger Background Work
        background_tasks.add_task(process_pdf_background, task_id, contents)

        return JSONResponse(content={
            "message": "Processing started",
            "task_id": task_id,
            "saved_name": unique_name
        }, status_code=202)

    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)

# THE STATUS ROUTE
@app.get("/status/{task_id}")
async def get_status(task_id: str):
    task = tasks_db.get(task_id)
    if not task:
        return JSONResponse(content={"error": "Task not found"}, status_code=404)
    return JSONResponse(content=task)