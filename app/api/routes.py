from fastapi import APIRouter, UploadFile, File
from fastapi.responses import JSONResponse
from app.Summarization.bart import summarize_long_text
from app.OCR.ocr_reader import extract_text_from_bytes
from app.OCR.ocr_cleaner import clean_ocr_text

router = APIRouter()
# Endpoint to upload PDF and get summarized text
@router.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    # Read uploaded file
    contents = await file.read()
    pdf_path = f"data/uploads/{file.filename}"
    # Save uploaded file
    with open(pdf_path, "wb") as f:
        f.write(contents)
# Extract, clean, and summarize text
    extracted_text = extract_text_from_bytes(pdf_path)
    cleaned_text = clean_ocr_text(extracted_text)
    summary = summarize_long_text(cleaned_text)
    # Return summary as JSON response
    return JSONResponse(content={"summary": summary})