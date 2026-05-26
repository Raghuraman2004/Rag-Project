import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from embeddings import get_embedding
from storage import load_vector_store

SIMILARITY_THRESHOLD = 0.3   # Lower threshold works better with MiniLM
TOP_K = 3

def retrieve_relevant_chunks(query: str) -> list:
    """
    Given a user query, retrieve the most relevant document chunks
    using cosine similarity.
    """
    vector_store = load_vector_store()

    if not vector_store:
        return []

    # Generate query embedding
    query_embedding = get_embedding(query)
    query_vec = np.array(query_embedding).reshape(1, -1)

    # Compare with all stored embeddings
    results = []
    for item in vector_store:
        doc_vec = np.array(item["embedding"]).reshape(1, -1)
        score = cosine_similarity(query_vec, doc_vec)[0][0]
        results.append({
            "chunk": item["chunk"],
            "title": item["title"],
            "score": float(score)
        })

    # Sort by similarity score descending
    results.sort(key=lambda x: x["score"], reverse=True)

    # Apply threshold and return top K
    top_results = [r for r in results[:TOP_K] if r["score"] >= SIMILARITY_THRESHOLD]

    return top_results
