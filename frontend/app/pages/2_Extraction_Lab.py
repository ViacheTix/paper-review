import streamlit as st
import httpx
import os

st.set_page_config(page_title="Extraction Lab", page_icon="🔬", layout="wide")

BACKEND_URL = os.environ.get("BACKEND_URL", "http://backend:8000")

st.title("Extraction Lab 🔬")
st.markdown("Upload a test PDF to evaluate different extraction libraries. You can review the extracted text side-by-side and provide feedback scores to log which tool performed better.")

uploaded_file = st.file_uploader("Upload a PDF for extraction testing", type="pdf")

if "eval_results" not in st.session_state:
    st.session_state.eval_results = None
    
if "eval_filename" not in st.session_state:
    st.session_state.eval_filename = None

if st.button("Run Extraction Test") and uploaded_file is not None:
    with st.spinner("Running extractors..."):
        try:
            with httpx.Client(base_url=BACKEND_URL, timeout=60.0) as client:
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                res = client.post("/evaluation/test", files=files)
                res.raise_for_status()
                data = res.json()
                
                st.session_state.eval_results = data["results"]
                st.session_state.eval_filename = data["filename"]
                st.success(f"Successfully processed {uploaded_file.name}")
        except Exception as e:
            st.error(f"Error evaluating PDF: {e}")

if st.session_state.eval_results:
    st.subheader(f"Results for: {st.session_state.eval_filename}")
    
    results = st.session_state.eval_results
    
    # Create side-by-side columns based on the number of extractors
    cols = st.columns(len(results))
    
    for i, result in enumerate(results):
        with cols[i]:
            st.markdown(f"### {result['extractor']}")
            
            # Use text area to show the raw layout text easily
            st.text_area(
                "Extracted Output", 
                value=result['text'], 
                height=400, 
                key=f"text_{result['id']}"
            )
            
            st.markdown("#### Grade Output")
            # Human-In-The-Loop feedback widget (stars)
            feedback = st.feedback("stars", key=f"feedback_{result['id']}")
            
            if feedback is not None:
                # In Streamlit, feedback returns 0-4 for stars. Let's make it 1-5
                score = feedback + 1
                
                # Send score to backend
                try:
                    with httpx.Client(base_url=BACKEND_URL) as client:
                        res = client.post(
                            "/evaluation/score", 
                            json={"evaluation_id": result['id'], "score": score}
                        )
                        if res.status_code == 200:
                            st.success(f"Recorded score {score}/5 for {result['extractor']}")
                        else:
                            st.error(f"Failed to record score: {res.text}")
                except Exception as e:
                    st.error(f"Error submitting score: {e}")
