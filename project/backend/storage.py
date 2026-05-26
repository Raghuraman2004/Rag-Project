import json
import os
from embeddings import get_embeddings_batch

# ---- Use absolute paths so it works from ANY working directory ----
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOCS_PATH = os.path.join(BASE_DIR, "docs.json")
VECTOR_STORE_PATH = os.path.join(BASE_DIR, "vector_store.json")

def load_docs():
    """Load documents from docs.json."""
    with open(DOCS_PATH, "r") as f:
        return json.load(f)

def build_vector_store():
    """Build and save vector store from docs.json."""
    docs = load_docs()

    # Chunk each document content (split into ~300 char chunks)
    chunks = []
    for doc in docs:
        content = doc["content"]
        title = doc["title"]
        sentences = content.split(". ")
        chunk_text = ""
        for sentence in sentences:
            if len(chunk_text) + len(sentence) < 300:
                chunk_text += sentence + ". "
            else:
                if chunk_text:
                    chunks.append({"text": chunk_text.strip(), "title": title})
                chunk_text = sentence + ". "
        if chunk_text:
            chunks.append({"text": chunk_text.strip(), "title": title})

    # Generate embeddings for all chunks
    texts = [c["text"] for c in chunks]
    embeddings = get_embeddings_batch(texts)

    # Store chunks with embeddings
    vector_store = []
    for chunk, embedding in zip(chunks, embeddings):
        vector_store.append({
            "chunk": chunk["text"],
            "title": chunk["title"],
            "embedding": embedding
        })

    with open(VECTOR_STORE_PATH, "w") as f:
        json.dump(vector_store, f)

    print(f"✅ Vector store built with {len(vector_store)} chunks.")
    return vector_store

def load_vector_store():
    """Load existing vector store or build it."""
    if not os.path.exists(VECTOR_STORE_PATH):
        print("Building vector store for the first time...")
        return build_vector_store()
    with open(VECTOR_STORE_PATH, "r") as f:
        return json.load(f)
