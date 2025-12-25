import easyocr
import numpy as np
from pdf2image import convert_from_bytes

READER = easyocr.Reader(['en'], gpu=True)
# function to extract text from PDF bytes using EasyOCR
def extract_text_from_bytes(pdf_bytes: bytes):
    try:
        pages = convert_from_bytes(pdf_bytes, dpi=150)
        
        all_text = ""
        for page in pages:
            # Convert image to numpy array for EasyOCR
            img = np.array(page)
            result = READER.readtext(img, detail=0)
            all_text += " ".join(result) + "\n\n"
            
        return all_text.strip()

    except Exception as e:
        print(f"Error during OCR: {e}")
        raise