from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db, ExtractionEvaluation
from models import EvaluationScore
from extraction import extract_text_pymupdf, extract_text_pdfplumber

router = APIRouter()

@router.post("/test")
async def evaluate_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Uploads a PDF and returns text extracted by PyMuPDF and pdfplumber, and saves initial evaluation records."""
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
        
    contents = await file.read()
    
    pymupdf_text = extract_text_pymupdf(contents)
    pdfplumber_text = extract_text_pdfplumber(contents)
    
    # Save empty evaluations to get IDs for the UI to score
    eval_pymupdf = ExtractionEvaluation(filename=file.filename, extractor_name="pymupdf", extracted_text=pymupdf_text)
    eval_pdfplumber = ExtractionEvaluation(filename=file.filename, extractor_name="pdfplumber", extracted_text=pdfplumber_text)
    
    db.add(eval_pymupdf)
    db.add(eval_pdfplumber)
    db.commit()
    db.refresh(eval_pymupdf)
    db.refresh(eval_pdfplumber)
    
    return {
        "filename": file.filename,
        "results": [
            {
                "id": eval_pymupdf.id,
                "extractor": "PyMuPDF",
                "text": pymupdf_text
            },
            {
                "id": eval_pdfplumber.id,
                "extractor": "pdfplumber",
                "text": pdfplumber_text
            }
        ]
    }

@router.post("/score")
def submit_score(score_data: EvaluationScore, db: Session = Depends(get_db)):
    """Saves the HITL evaluation score."""
    evaluation = db.query(ExtractionEvaluation).filter(ExtractionEvaluation.id == score_data.evaluation_id).first()
    if not evaluation:
        raise HTTPException(status_code=404, detail="Evaluation not found")
        
    evaluation.score = score_data.score
    db.commit()
    
    return {"message": "Score saved successfully"}
