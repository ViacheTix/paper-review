from fastapi import APIRouter, UploadFile, File, HTTPException
from extraction import extract_text_pymupdf
from rag import add_document

router = APIRouter()

@router.post("/")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
        
    contents = await file.read()
    
    # Extract text using PyMuPDF baseline
    text = extract_text_pymupdf(contents)
    
    # Add to RAG system (ChromaDB + BM25)
    # This might block the event loop if text is huge, in production use background tasks
    add_document(file.filename, text)
    
    return {"filename": file.filename, "message": "Successfully uploaded and processed"}
