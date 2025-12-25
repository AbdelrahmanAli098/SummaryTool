# Summarization Tool 

A FastAPI-based tool to extract text from uploaded PDFs (via EasyOCR), clean the OCR output, and produce a summarized version using a BART model from Hugging Face Transformers.

---

## Features 
- Upload PDFs (or images) and run OCR to extract text
- Clean OCR noise (page numbers, extra blank lines)
- Summarize long documents by chunking and using `facebook/bart-large-cnn`
- Background processing for uploads (task-based API) and a simple status endpoint
- Dockerized Fully containerized for easy deployment.

---
## Tech Stack
- **Backend:** FastAPI (Python)
- **AI/ML:** EasyOCR, HuggingFace Transformers (BART)
- **DevOps:** Docker
---
## Project layout 

```
app/
	main.py              # FastAPI app, upload & status endpoints
	api/routes.py        # Example router for a simple sync upload endpoint
	OCR/                 # OCR extraction and cleaning utilities
	Summarization/       # BART-based summarization logic
	core/config.py       # App settings (Pydantic/BaseSettings)
data/
	uploads/             # Uploaded files go here
	processed/           # Processed artifacts
requirements.txt      # Project dependencies
README.md
```

---

## API Endpoints 
- `POST /upload-pdf/` — upload file (multipart/form-data `file`), returns `task_id` and saved name (202)
- `GET /status/{task_id}` — get current task status (`pending`, `processing`, `completed`, `failed`)

---

## Configuration 
Settings are handled by `app.core.config`. Key variables include:

- `APP_NAME` — application name
- `UPLOAD_DIR` — where uploads are stored (defaults to `data/uploads`)
- `PROCESSED_DIR` — processed artifacts folder
- `ALLOWED_EXTENSIONS` — allowed file extensions (pdf/png/jpg/jpeg)
- `OCR_DPI` — dpi for `pdf2image` conversion
- `BART_MAX_TOKENS` — chunking limit for summarization
- `DEVICE` — `cpu` or `cuda`
- `MAX_UPLOAD_MB` — max allowed upload size


---

## Notes & Troubleshooting 
- The BART model (`facebook/bart-large-cnn`) and tokenizer are loaded at import time in `app/Summarization/bart.py` — expect a longer cold-start while weights are downloaded.
- `easyocr` + `torch` may require a CUDA-enabled installation to use GPU; the code falls back to CPU automatically.
- If OCR output or summarization seems to miss content, run the pipeline locally in a controlled venv and add missing dependencies if needed.

---

## Generating a tidy `requirements.txt` 🧾
If you developed in a global environment and want a clean `requirements.txt` containing only packages used by this project, use `pipreqs` to detect imports and then pin them from a fresh venv 

---
