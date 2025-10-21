CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS documents(
  id SERIAL PRIMARY KEY,
  doc_id TEXT,
  source TEXT,
  page INT,
  chunk_id TEXT UNIQUE,
  content TEXT,
  embedding vector(1024)
);

CREATE INDEX IF NOT EXISTS idx_documents_embedding ON documents
USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

CREATE INDEX IF NOT EXISTS idx_documents_docid ON documents(doc_id);
