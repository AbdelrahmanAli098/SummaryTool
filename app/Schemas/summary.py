from pydantic import BaseModel, Field, model_validator
from typing import Optional, List
# Schema for summarize request and response
class SummarizeRequest(BaseModel):
    text: Optional[str] = Field(None, description="Raw text to summarize. Use this or upload files.")
    min_length: int = Field(50, ge=10, description="Minimum summary length")
    max_length: int = Field(350, ge=20, description="Maximum summary length")
    num_beams: int = Field(4, ge=1, description="Beam search size")
    # If you want post-processing toggles
    clean_ocr: bool = Field(True, description="Run OCR cleaner on extracted OCR text")

# Custom validation to ensure text is provided for JSON requests
    @model_validator
    def require_text_or_file(cls, values):
        # For JSON-only request validation: ensure text exists
        text = values.get("text")
        if not text or not text.strip():
            raise ValueError("`text` is required for JSON summarize requests. Use file upload endpoint for files.")
        return values
    
# Schema for summarize response
class SummarizeChunk(BaseModel):
    original: str
    summary: str

# Schema for summarize response
class SummarizeResponse(BaseModel):
    original_text: str
    cleaned_text: str
    summaries: List[SummarizeChunk]
    combined_summary: str