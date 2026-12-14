"""PDF ingestion -> chunking -> embeddings -> persistent ChromaDB."""
import re
import chromadb
from chromadb.utils import embedding_functions
from pypdf import PdfReader
from . import config


def get_collection():
    embed_fn = embedding_functions.DefaultEmbeddingFunction()  # local MiniLM
    client = chromadb.PersistentClient(path=config.DB_DIR)
    return client.get_or_create_collection(config.COLLECTION_NAME, embedding_function=embed_fn)


def chunk_text(text, size=config.CHUNK_SIZE, overlap=config.CHUNK_OVERLAP):
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += size - overlap
    return chunks


def load_pdf_pages(path=config.PDF_PATH):
    reader = PdfReader(str(path))
    for page_no, page in enumerate(reader.pages, start=1):
        text = re.sub(r"\s+", " ", page.extract_text() or "").strip()
        yield page_no, text


def ingest(force=False):
    """Build the vector DB once. Skipped if it already exists (persistence)."""
    col = get_collection()
    if col.count() > 0 and not force:
        return col
    ids, docs, metas = [], [], []
    for page_no, text in load_pdf_pages():
        for i, chunk in enumerate(chunk_text(text)):
            ids.append(f"p{page_no}_c{i}")
            docs.append(chunk)
            metas.append({"page": page_no})
    col.add(ids=ids, documents=docs, metadatas=metas)
    print(f"[ingest] Stored {len(ids)} chunks in ChromaDB.")
    return col


if __name__ == "__main__":
    ingest(force=False)
