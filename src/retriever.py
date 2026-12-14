"""Retrieve the most relevant chunks from ChromaDB."""
from . import config
from .ingest import ingest


def retrieve(question: str, top_k: int = config.TOP_K):
    col = ingest()
    res = col.query(query_texts=[question], n_results=top_k)
    return [
        {"id": i, "page": m["page"], "text": d}
        for i, m, d in zip(res["ids"][0], res["metadatas"][0], res["documents"][0])
    ]
