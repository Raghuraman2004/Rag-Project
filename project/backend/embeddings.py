from sentence_transformers import SentenceTransformer
import numpy as np

# Load model once at module level (cached after first load)
model = SentenceTransformer("all-MiniLM-L6-v2")

def get_embedding(text: str) -> list:
    """Get embedding for a single text string."""
    embedding = model.encode(text)
    return embedding.tolist()

def get_embeddings_batch(texts: list) -> list:
    """Get embeddings for a list of texts."""
    embeddings = model.encode(texts)
    return [e.tolist() for e in embeddings]
