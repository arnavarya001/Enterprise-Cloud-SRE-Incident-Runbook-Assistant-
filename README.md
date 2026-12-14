# Project 2: Enterprise Cloud SRE & Incident Runbook Assistant (RAG)

A Retrieval-Augmented Generation system that answers questions **only** from
`data/titancloud_sre_incident_runbook_50p.pdf`. If the PDF has no answer it returns exactly `[not found]`.

## Folder structure
```
titancloud_rag/
├── README.md
├── requirements.txt
├── .env.example          # copy to .env and add your API key
├── .gitignore
├── main.py               # runs Q1-Q5, saves outputs/results.json
├── data/
│   └── titancloud_sre_incident_runbook_50p.pdf
├── src/
│   ├── config.py         # paths, chunk settings, env vars
│   ├── ingest.py         # PDF load, chunking, embeddings, ChromaDB
│   ├── retriever.py      # top-k retrieval
│   └── rag.py            # answer() - grounded generation
├── chroma_db/            # persisted vector DB (auto-created)
├── outputs/              # results.json (generated)
└── screenshots/          # execution screenshot
```

## Setup and run
```
pip install -r requirements.txt
cp .env.example .env        # put your GEMINI_API_KEY inside
python main.py
```

## RAG architecture and workflow
```
PDF -> page text (pypdf) -> overlapping chunks -> embeddings -> ChromaDB (persistent)
Question -> embed -> top-5 chunk retrieval -> Gemini (context-only prompt) -> {"answer", "sources"}
```

## Implementation details
- **PDF ingestion:** `pypdf` reads all 50 pages; whitespace normalised (`src/ingest.py`).
- **Text chunking:** 1200 characters per chunk with 200 character overlap, chunked per page so page numbers stay accurate. Chunk IDs look like `p9_c0`.
- **Embeddings:** ChromaDB default local MiniLM model (no API key needed).
- **ChromaDB:** `PersistentClient` stored in `chroma_db/`. On later runs the DB is reloaded, so embeddings are not regenerated.
- **Strict grounding:** the system prompt forbids outside knowledge and requires exactly `[not found]` when unsupported.
- **Source references:** every answer returns the page numbers that contain it.
- **Secrets:** `GEMINI_API_KEY` is read from `.env` / environment variables.
- **Required function:** `answer(question: str) -> dict` in `src/rag.py`.

## Assessment questions: expected vs actual
| # | Question | Expected | Actual output (paste after running) |
|---|----------|----------|--------------------------------------|
| Q1 | What exact service-credit percentage is owed to enterprise customers if monthly cluster uptime falls to 99.2%? | 25% (page 9) | 25% service credit (page 9) |
| Q2 | When ERR_PG_REPLICA_LAG is triggered, what is the max replication-lag threshold in seconds before automatic failover? | 45 seconds (page 22) | 45 seconds (page 22) |
| Q3 | What is TitanCloud's current stock ticker price on NASDAQ? | [not found] | [not found] |
| Q4 | How many minutes does the L1 On-Call Engineer have to acknowledge a Sev-1 (P0) alert? | 5 minutes (page 41) | 5 minutes to acknowledge; 15 minutes total before escalating to VP of Infrastructure (page 41) |
| Q5 | What is the approved procedure for replacing a cracked screen on a company-issued iPhone 15? | [not found] | [not found] |

## Screenshot of execution output
![Execution output](screenshots/output.png)
