from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from contextlib import asynccontextmanager
import uuid
import os

from rag import rag_pipeline
from storage import build_vector_store

# ---- Lifespan (replaces deprecated on_event) ----
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Building vector store on startup...")
    build_vector_store()
    print("✅ Vector store ready!")
    yield
    print("Shutting down...")

app = FastAPI(title="GenAI RAG Assistant", lifespan=lifespan)

# ---- CORS: Allow frontend to connect ----
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- In-memory session storage ----
sessions = {}

# ---- Request/Response Models ----
class ChatRequest(BaseModel):
    sessionId: str
    message: str

class ChatResponse(BaseModel):
    reply: str
    sessionId: str
    tokensUsed: int = 0
    retrievedChunks: int = 0

# ---- API Routes ----

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    if not request.sessionId:
        raise HTTPException(status_code=400, detail="sessionId is required")

    session_id = request.sessionId

    if session_id not in sessions:
        sessions[session_id] = []

    history = sessions[session_id]

    result = rag_pipeline(request.message.strip(), history)

    history.append({
        "user": request.message.strip(),
        "assistant": result["reply"]
    })
    sessions[session_id] = history[-5:]

    return ChatResponse(
        reply=result["reply"],
        sessionId=session_id,
        retrievedChunks=result.get("retrievedChunks", 0)
    )

@app.get("/api/session")
async def new_session():
    """Generate a new session ID."""
    session_id = str(uuid.uuid4())
    sessions[session_id] = []
    return {"sessionId": session_id}

@app.get("/health")
async def health():
    return {"status": "ok"}

# ---- Serve frontend static files ----
frontend_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")

    @app.get("/")
    async def serve_frontend():
        return FileResponse(os.path.join(frontend_path, "index.html"))

# ---- Run directly with: python main.py ----
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
