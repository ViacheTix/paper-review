import fitz  # PyMuPDF
import pdfplumber
import io

def extract_text_pymupdf(file_bytes: bytes) -> str:
    """Extracts text using PyMuPDF (rule-based baseline)."""
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text() + "\n"
    return text

def extract_text_pdfplumber(file_bytes: bytes) -> str:
    """Extracts text using pdfplumber."""
    text = ""
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    return text
