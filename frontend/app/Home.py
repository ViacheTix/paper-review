import streamlit as st

st.set_page_config(
    page_title="Paper Review App",
    page_icon="📚",
    layout="wide"
)

st.title("Welcome to the Paper Review App 📚")

st.markdown("""
### An AI-powered full-stack application for scientific paper analysis.

Use the sidebar to navigate to different sections:

1. **Chat**: Upload your scientific papers (PDFs) and chat with them using a Hybrid Search (BM25 + ChromaDB) RAG pipeline powered by Gemini.
2. **Extraction Lab**: A Human-In-The-Loop (HITL) interface to test and evaluate different PDF extraction strategies (e.g., PyMuPDF vs. pdfplumber) to ensure the highest fidelity for scientific layouts and exact quotes.

**Architecture Overview:**
- **Frontend:** Streamlit
- **Backend:** FastAPI (Async)
- **Database:** SQLite (Session/History tracking)
- **Vector DB:** ChromaDB
- **LLM:** Google Gemini-3.1-Flash-Lite
""")
