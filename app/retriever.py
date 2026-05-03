from pathlib import Path
import chromadb
from chromadb.utils import embedding_functions

CHROMA_DIR = Path(__file__).parent.parent / "data" / "chroma_db"

ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="BAAI/bge-small-zh-v1.5"
)

def search_document(doc_id: str, query: str, top_k: int = 3) -> list[dict]:
    """在指定文档的向量库中搜索相关内容"""
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client.get_collection(f"doc_{doc_id}", embedding_function=ef)

    results = collection.query(
        query_texts=[query],
        n_results=top_k,
    )

    chunks = []
    for i in range(len(results["documents"][0])):
        chunks.append({
            "content": results["documents"][0][i],
            "score": results["distances"][0][i] if results["distances"] else 0,
        })
    return chunks
    