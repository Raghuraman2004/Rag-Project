from retrieval import retrieve_relevant_chunks
from llm import call_llm

def rag_pipeline(question: str, history: list) -> dict:
    """
    Full RAG pipeline:
    1. Retrieve relevant chunks using similarity search
    2. Build context from retrieved chunks
    3. Call LLM with context + question + history
    4. Return response with metadata
    """

    # Step 1: Retrieve relevant chunks
    chunks = retrieve_relevant_chunks(question)

    # Step 2: Check if we found relevant context
    if not chunks:
        return {
            "reply": "I do not have enough information to answer that question.",
            "retrievedChunks": 0,
            "sources": []
        }

    # Step 3: Build context string from top chunks
    context_parts = []
    sources = []
    for chunk in chunks:
        context_parts.append(f"[{chunk['title']}]: {chunk['chunk']}")
        if chunk['title'] not in sources:
            sources.append(chunk['title'])

    context = "\n\n".join(context_parts)

    # Step 4: Call LLM
    reply = call_llm(context, question, history)

    return {
        "reply": reply,
        "retrievedChunks": len(chunks),
        "sources": sources
    }
