import re
# This module provides functions to clean OCR extracted text.
def clean_ocr_text(cleaned_text):
    cleaned_text = re.sub(r'^\s*\d+\s*$', '', cleaned_text, flags=re.MULTILINE)
    cleaned_text = re.sub(r'page\s*\d+', '', cleaned_text, flags=re.IGNORECASE)
    cleaned_text = re.sub(r'\n+', '\n', cleaned_text)
    return cleaned_text.strip()
