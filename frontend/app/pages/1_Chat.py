import streamlit as st
import httpx
import os
import asyncio

st.set_page_config(page_title="Chat with your PDFs", page_icon="💬", layout="wide")

BACKEND_URL = os.environ.get("BACKEND_URL", "http://backend:8000")

st.title("Chat with your PDFs 💬")

# Initialize session state for HTTP Client
if "http_client" not in st.session_state:
    st.session_state.http_client = httpx.AsyncClient(base_url=BACKEND_URL, timeout=60.0)

# Initialize Session ID
if "session_id" not in st.session_state:
    try:
        # We need a sync call to initialize session since Streamlit script is synchronous at top level
        # Streamlit doesn't support async setup at the top well, so we use a sync client just for this
        with httpx.Client(base_url=BACKEND_URL) as client:
            res = client.post("/chat/session")
            res.raise_for_status()
            st.session_state.session_id = res.json()["session_id"]
    except Exception as e:
        st.error(f"Error connecting to backend: {e}")
        st.stop()

# Sidebar for PDF Upload
with st.sidebar:
    st.header("Upload Papers")
    uploaded_files = st.file_uploader("Upload scientific PDFs", type="pdf", accept_multiple_files=True)
    
    if st.button("Process PDFs"):
        if uploaded_files:
            with st.spinner("Processing documents..."):
                try:
                    for file in uploaded_files:
                        with httpx.Client(base_url=BACKEND_URL) as client:
                            files = {"file": (file.name, file.getvalue(), "application/pdf")}
                            res = client.post("/upload/", files=files, timeout=120.0)
                            if res.status_code == 200:
                                st.success(f"Processed {file.name}")
                            else:
                                st.error(f"Error processing {file.name}: {res.text}")
                except Exception as e:
                    st.error(f"Failed to process files: {e}")
        else:
            st.warning("Please upload a file first.")

# Chat Interface
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

async def send_message(session_id, content):
    client = st.session_state.http_client
    response = await client.post("/chat/", json={"session_id": session_id, "content": content})
    return response

# React to user input
if prompt := st.chat_input("Ask a question about your papers..."):
    # Display user message in chat message container
    st.chat_message("user").markdown(prompt)
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Fetch response asynchronously
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                # Run the async function using asyncio
                res = asyncio.run(send_message(st.session_state.session_id, prompt))
                
                if res.status_code == 200:
                    data = res.json()
                    reply = data["reply"]
                    citations = data.get("citations", [])
                    
                    full_reply = reply
                    if citations:
                        full_reply += "\n\n**Sources:**\n" + "\n".join([f"- {c}" for c in citations])
                        
                    st.markdown(full_reply)
                    st.session_state.messages.append({"role": "assistant", "content": full_reply})
                else:
                    st.error(f"Error from backend: {res.text}")
            except Exception as e:
                st.error(f"Failed to communicate with backend: {e}")
