import os
import chromadb
from chromadb.config import Settings
import nltk
from rank_bm25 import BM25Okapi
from nltk.tokenize import word_tokenize
from google import genai
from google.genai import types

# Initialize Gemini Client
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY)

# Initialize ChromaDB locally
CHROMA_PATH = "/data/chroma_db"
chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = chroma_client.get_or_create_collection(name="papers")

# BM25 in-memory store for Hybrid Search
# In a true production setting, you'd persist the BM25 index (e.g., using pickle or a dedicated lexical search engine like Elasticsearch)
bm25_corpus = []
bm25_metadata = []
bm25_index = None

def get_embedding(text: str):
    """Get text embeddings using Gemini."""
    response = client.models.embed_content(
        model='text-embedding-004',
        contents=text
    )
    return response.embeddings[0].values

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50):
    """Chunk text to ensure alignment between BM25 and ChromaDB."""
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
    return chunks

def tokenize(text: str):
    """Common tokenization logic for BM25 to ensure alignment."""
    return word_tokenize(text.lower())

def add_document(filename: str, text: str):
    global bm25_index, bm25_corpus, bm25_metadata
    
    chunks = chunk_text(text)
    
    # Generate embeddings and add to ChromaDB
    embeddings = [get_embedding(chunk) for chunk in chunks]
    ids = [f"{filename}_chunk_{i}" for i in range(len(chunks))]
    metadatas = [{"filename": filename, "text": chunk} for chunk in chunks]
    
    collection.add(
        embeddings=embeddings,
        documents=chunks,
        metadatas=metadatas,
        ids=ids
    )
    
    # Add to BM25 index
    tokenized_chunks = [tokenize(chunk) for chunk in chunks]
    bm25_corpus.extend(tokenized_chunks)
    bm25_metadata.extend(metadatas)
    bm25_index = BM25Okapi(bm25_corpus)

def hybrid_search(query: str, top_k: int = 5):
    """Perform hybrid search (ChromaDB + BM25)."""
    # 1. Semantic Search (ChromaDB)
    query_embedding = get_embedding(query)
    semantic_results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )
    
    semantic_docs = semantic_results['metadatas'][0] if semantic_results['metadatas'] else []
    
    # 2. Lexical Search (BM25)
    lexical_docs = []
    if bm25_index:
        tokenized_query = tokenize(query)
        bm25_scores = bm25_index.get_scores(tokenized_query)
        top_n_indices = sorted(range(len(bm25_scores)), key=lambda i: bm25_scores[i], reverse=True)[:top_k]
        lexical_docs = [bm25_metadata[i] for i in top_n_indices if bm25_scores[i] > 0]
    
    # Simple Reciprocal Rank Fusion (RRF) or combining
    # Weight BM25 higher for exact quotes
    combined_results = []
    seen = set()
    
    # Add lexical matches first (prioritize exact keyword matches)
    for doc in lexical_docs:
        if doc['text'] not in seen:
            combined_results.append(doc)
            seen.add(doc['text'])
            
    # Add semantic matches
    for doc in semantic_docs:
        if doc['text'] not in seen:
            combined_results.append(doc)
            seen.add(doc['text'])
            
    return combined_results[:top_k]

def generate_answer(query: str, chat_history: list, context_docs: list):
    """Generates an answer using the gemini-3.1-flash-lite-preview model."""
    context_text = "\n\n".join([f"Source ({doc['filename']}): {doc['text']}" for doc in context_docs])
    
    system_instruction = f"""You are an expert scientific AI assistant. Answer the user's question based on the following context extracted from research papers. 
Always use exact citations from the context where appropriate. If the context does not contain the answer, say so.
Context:
{context_text}
"""
    
    messages = []
    for msg in chat_history:
        messages.append({"role": "model" if msg.role == "model" else "user", "parts": [{"text": msg.content}]})
        
    messages.append({"role": "user", "parts": [{"text": query}]})
    
    response = client.models.generate_content(
        model='gemini-3.1-flash-lite-preview',
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction
        )
    )
    
    return response.text
