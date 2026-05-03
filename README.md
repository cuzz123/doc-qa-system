# 📚 Document Q&A System (RAG)

> Upload documents, ask questions in natural language, get answers grounded in your data.
> A complete RAG pipeline: upload → chunk → embed → retrieve → generate.

## ✨ Features

- **Upload Documents** — Supports `.txt` and `.md` files
- **Smart Chunking** — Fixed-size chunks with configurable overlap
- **Vector Search** — ChromaDB + BGE Chinese embedding model
- **LLM Answering** — DeepSeek generates answers from retrieved context
- **Chat UI** — Streamlit web interface
- **Conversation History** — SQLite stores all Q&A

## 🏗️ Architecture

```
User Uploads Document
         ↓
    Chunking (300 chars, 50 overlap)
         ↓
    Vectorization (BGE-small-zh)
         ↓
    ChromaDB Storage
         ↓
User Asks Question → Vector Search → Top-3 Chunks
         ↓
    LLM (DeepSeek) → Grounded Answer
```

## 🚀 Quick Start

```bash
git clone https://github.com/cuzz123/doc-qa-system.git
cd doc-qa-system

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

echo "DEEPSEEK_API_KEY=sk-your-key" >> .env

# Start API
uvicorn app.api:app --reload --port 8000

# Start UI (separate terminal)
streamlit run app/ui.py --server.port 8501
```

## 🔧 API

```bash
# Upload document
curl -X POST -F "file=@doc.txt" http://localhost:8000/upload

# Process (chunk + index)
curl -X POST http://localhost:8000/process/{doc_id}

# Ask question
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"document_id": "xxx", "question": "What is this document about?"}'
```

## 📁 Project Structure

```
doc-qa-system/
├── app/
│   ├── api.py         # FastAPI endpoints
│   ├── ui.py          # Streamlit frontend
│   ├── embedder.py    # Chunking + vectorization
│   ├── retriever.py   # Vector search
│   └── models.py      # SQLite schema
├── data/
│   ├── documents/     # Uploaded files
│   ├── chroma_db/     # Vector database
│   └── chat_history.db
└── requirements.txt
```

## 📝 License

MIT
