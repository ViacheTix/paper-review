from fastapi import FastAPI
from routers import chat, upload, evaluation
from database import engine, Base

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Paper Review Backend")

app.include_router(chat.router, prefix="/chat", tags=["chat"])
app.include_router(upload.router, prefix="/upload", tags=["upload"])
app.include_router(evaluation.router, prefix="/evaluation", tags=["evaluation"])

@app.get("/")
def read_root():
    return {"message": "Paper Review Backend API is running"}
