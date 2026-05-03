from pathlib import Path
import chromadb
from chromadb.utils import embedding_functions

DATA_DIR = Path(__file__).parent.parent / "data" / "documents"
CHROMA_DIR = Path(__file__).parent.parent / "data" / "chroma_db"

# 用中文 Embedding 模型
ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="BAAI/bge-small-zh-v1.5"
)

def load_document(filepath: Path) -> str:
    """读取文档内容，支持 txt 和 md"""
    return filepath.read_text(encoding="utf-8")

def chunk_text(text: str, chunk_size: int = 300, overlap: int = 50) -> list[str]:
    """将文本按固定长度分块，块间有重叠"""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        if chunk:
            chunks.append(chunk)
        start += chunk_size - overlap
    return chunks

def index_document(doc_id: str, filename: str) -> int:
    """解析文档 -> 分块 -> 存入 Chroma，返回块数"""
    # 找到文件
    filepath = None
    for f in DATA_DIR.iterdir():
        if f.name.startswith(doc_id):
            filepath = f
            break
    if not filepath:
        raise FileNotFoundError(f"文档 {doc_id} 未找到")

    # 读取内容
    text = load_document(filepath)

    # 分块
    chunks = chunk_text(text)
    if not chunks:
        raise ValueError("文档内容为空")
    
    # 存入 Chroma
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection_name = f"doc_{doc_id}"

    try:
        collection = client.get_collection(collection_name, embedding_function=ef)
        # 如果已存在，先删除重建
        client.delete_collection(collection_name)
    except Exception:
        pass

    collection = client.create_collection(collection_name, embedding_function=ef)
    collection.add(
        documents=chunks,
        ids=[f"{doc_id}chunk{i}" for i in range(len(chunks))],
        metadatas=[{"doc_id": doc_id, "filename": filename, "chunk_index": i} for i in range(len(chunks))],
    )

    return len(chunks)