from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
import uuid, time, os, sqlite3
from pathlib import Path

from app.embedder import index_document
from app.models import init_db, Document, DB_PATH
from app.retriever import search_document

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv

load_dotenv()

model = init_chat_model(
    model="deepseek-chat",
    model_provider="openai",
    openai_api_key=os.environ["DEEPSEEK_API_KEY"],
    openai_api_base=os.environ["DEEPSEEK_BASE_URL"],
    temperature=0,
)

app = FastAPI(title="文档知识库问答系统")
DATA_DIR = Path(__file__).parent.parent / "data" / "documents"
DATA_DIR.mkdir(parents=True, exist_ok=True)

@app.on_event("startup")
def startup():
    init_db()

class ChatRequest(BaseModel):
    document_id: str
    question: str

class ChatResponse(BaseModel):
    answer: str
    sources: list = []

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """上传文档"""
    file_id = str(uuid.uuid4())[:8]
    save_path = DATA_DIR / f"{file_id}_{file.filename}"

    content = await file.read()
    save_path.write_bytes(content)

    conn = sqlite3.connect(str(DB_PATH))
    conn.execute(
        "INSERT INTO documents (id, filename, size, created_at) VALUES (?, ?, ?, ?)",
        (file_id, file.filename, len(content), time.time()),
    )
    conn.commit()
    conn.close()

    return {"id": file_id, "filename": file.filename, "size": len(content)}

@app.get("/documents")
def list_documents():
    conn = sqlite3.connect(str(DB_PATH))
    rows = conn.execute("SELECT id, filename, size, created_at, status FROM documents ORDER BY created_at DESC").fetchall()
    conn.close()
    result = []
    for r in rows:
        result.append(Document(
            id=r[0],
            filename=r[1],
            size=r[2],
            created_at=r[3],
            status=r[4],
        ))
    return result

@app.delete("/documents/{doc_id}")
def delete_document(doc_id: str):
    """删除文档"""
    conn = sqlite3.connect(str(DB_PATH))
    row = conn.execute("SELECT filename FROM documents where id = ?", (doc_id,)).fetchone()
    if row:
        # 删除文件
        for f in DATA_DIR.iterdir():
            if f.name.startswith(doc_id):
                f.unlink()
        conn.execute("DELETE FROM documents WHERE id =?", (doc_id,))
        conn.commit()
    conn.close()
    return {"status": "deleted"}

@app.post("/process/{doc_id}")
def process_document(doc_id: str):
    """解析并索引文档"""
    try:
        conn = sqlite3.connect(str(DB_PATH))
        row = conn.execute("SELECT filename FROM documents WHERE id =?", (doc_id,)).fetchone()
        if not row:
            return {"error": "文档不存在"}

        chunk_count = index_document(doc_id, row[0])

        conn.execute("UPDATE documents SET status = 'indexed' where id = ?", (doc_id,))
        conn.commit()
        conn.close()

        return {"status": "indexed", "chunks": chunk_count}
    
    except Exception as e:
        return {"error": str(e)}

@app.post("/chat")
def chat(req: ChatRequest) -> ChatResponse:
    """基于文档内容回答用户问题"""
    # 1. 检索相关片段
    chunks = search_document(req.document_id, req.question)
    if not chunks:
        return ChatResponse(answer="未找到相关文档内容")

    # 2. 拼接上下文
    context = "\n\n".join([c["content"] for c in chunks])

    # 3. 调用LLM回答
    prompt = f"""你是一个文档回答助手。请根据以下文档内容回答用户的问题。
    文档内容：
    {context}
    
    用户问题：{req.question}
    
    请基于文档内容回答，如果文档中没有相关信息，请如实说明。"""
    response = model.invoke([HumanMessage(content=prompt)])
    return ChatResponse(answer=response.content, sources=[c["content"][:100] for c in chunks])
