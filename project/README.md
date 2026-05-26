# GenAI RAG Assistant

A Retrieval-Augmented Generation (RAG) chatbot using FastAPI + OpenAI + SentenceTransformers.

---

## 📁 Project Structure

```
Rag_project/
├── project.env                  ← Your API keys go here
└── project/
    ├── requirements.txt
    ├── .vscode/
    │   └── launch.json          ← VS Code debug config
    ├── frontend/
    │   ├── index.html
    │   ├── script.js
    │   └── style.css
    └── backend/
        ├── main.py              ← FastAPI app entry point
        ├── rag.py               ← RAG pipeline
        ├── embeddings.py        ← SentenceTransformer embeddings
        ├── retrieval.py         ← Cosine similarity search
        ├── storage.py           ← Vector store build/load
        ├── llm.py               ← OpenAI GPT call
        └── docs.json            ← Your knowledge base
```

---

## ⚙️ Setup (First Time)

### Step 1: Add your OpenAI API Key
Open `project.env` and replace the placeholder:
```
OPENAI_API_KEY=sk-proj-your-real-key-here
```

### Step 2: Install dependencies
Open a terminal in the `project/` folder:
```bash
pip install -r requirements.txt
```

---

## ▶️ Running the App

### Option A: Terminal (Recommended)
```bash
# Navigate to the backend folder
cd project/backend

# Start the server
uvicorn main:app --reload --port 8000
```

Then open Chrome and go to: **http://localhost:8000**

### Option B: VS Code Debug
1. Open the project folder in VS Code
2. Press `F5` or go to Run > Start Debugging
3. Select **"Python: Run FastAPI Backend"**
4. Then select **"Launch Chrome against localhost"** to open the browser

---

## 🧠 How It Works

1. On startup, `docs.json` is chunked and embedded using `all-MiniLM-L6-v2`
2. Embeddings are saved to `vector_store.json`
3. When you ask a question, it's embedded and compared via cosine similarity
4. Top matching chunks are sent to GPT-3.5-turbo as context
5. GPT answers based only on that context

---

## ❓ Troubleshooting

| Problem | Fix |
|---------|-----|
| `FileNotFoundError: docs.json` | Make sure you run `uvicorn` from inside `backend/` folder |
| `Invalid API key` | Check your `project.env` file has the correct `OPENAI_API_KEY` |
| Chrome shows blank page | Make sure backend is running and go to `http://localhost:8000` (not 5000) |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` again |
| Status shows "Offline" | Backend is not running — start uvicorn first |
