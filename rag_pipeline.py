import os
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter
from PyPDF2 import PdfReader

embedder = SentenceTransformer("all-MiniLM-L6-v2")

index = None
chunks_data = []

def load_docs(directory="docs"):
    global chunks_data
    text = ""
    for file in os.listdir(directory):
        if file.endswith(".pdf"):
            pdf = PdfReader(os.path.join(directory, file))
            for page in pdf.pages:
                text += page.extract_text() or ""
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
    chunks_data = splitter.split_text(text)
    return chunks_data

def build_index():
    global index
    vectors = embedder.encode(chunks_data)
    vectors = np.array(vectors).astype("float32")
    index = faiss.IndexFlatL2(vectors.shape[1])
    index.add(vectors)

def retrieve_relevant_chunks(query, top_k=3):
    if not index:
        return []
    query_vec = embedder.encode([query]).astype("float32")
    D, I = index.search(query_vec, top_k)
    return [chunks_data[i] for i in I[0] if i < len(chunks_data)]

def initialize_rag():
    load_docs()
    build_index()
    print("✅ RAG system initialized with", len(chunks_data), "chunks.")
