"""RAG answer generation, strictly grounded in retrieved chunks."""
import json
import re
import os
from google import genai
from google.genai import types
from . import config
from .retriever import retrieve

NOT_FOUND = "[not found]"

SYSTEM_PROMPT = (
    "You answer questions strictly from the provided context excerpts. "
    "Do not use outside knowledge or assumptions. If the context does not contain "
    f"the answer, reply with exactly {NOT_FOUND}. "
    'Respond ONLY as JSON: {"answer": "...", "pages": [int, ...]} where pages lists '
    "only the pages that directly contain the answer (empty list if not found)."
)


def answer(question: str) -> dict:
    """Returns {"answer": <str>, "sources": [<page_or_chunk_id>, ...]}"""
    chunks = retrieve(question)
    context = "\n\n".join(f"[Page {c['page']}] {c['text']}" for c in chunks)

    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    resp = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"Context:\n{context}\n\nQuestion: {question}",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            max_output_tokens=400,
        ),
    )
    raw = re.sub(r"^```(?:json)?|```$", "", resp.text.strip()).strip()
    try:
        out = json.loads(raw)
        ans, pages = out.get("answer", NOT_FOUND), out.get("pages", [])
    except json.JSONDecodeError:
        ans, pages = raw, []

    if ans.strip() == NOT_FOUND:
        return {"answer": NOT_FOUND, "sources": []}
    return {"answer": ans, "sources": [f"page {p}" for p in pages]}
