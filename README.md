# RAG Local (Ready-to-Run)

This is a minimal, end-to-end Retrieval Augmented Generation (RAG) starter you can run on your laptop with Docker.

## Quick Start

1) Install Docker Desktop and Git.
2) Duplicate `.env.example` to `.env` (optional: add your `OPENAI_API_KEY`).
3) Start stack:

```bash
cd infra
docker compose up --build
```

4) In another terminal, drop PDFs in `data/new/` and ingest:
```bash
docker exec -it infra-api-1 python app/ingest.py
```

5) Open the API docs: http://localhost:8000/docs

- `POST /upload` to index a PDF directly (uploads to `data/new/` then ingests).
- `POST /query` to ask a question. If no LLM key is set, you still get extractive answers from top snippets.

## Layout

```
app/            # FastAPI app + RAG pipeline
infra/          # Docker Compose + Dockerfile + SQL init
data/new        # Drop new PDFs here
data/raw        # Archived PDFs after ingestion
.env.example    # Copy to .env for local settings
requirements.txt
```

## Notes
- The embedding model will download on first run (internet required). Cache persists in Docker layer.
- The default reranker is a no-op (keeps top-k). You can wire a cross-encoder later.
- If you want pure-local (no LLM calls), leave `OPENAI_API_KEY` empty. The system returns an extractive summary from retrieved chunks.
