import os, fitz, hashlib
from sentence_transformers import SentenceTransformer
import psycopg2
#from .settings import PGHOST, PGPORT, PGDATABASE, PGUSER, PGPASSWORD, EMBEDDING_MODEL

EMB = SentenceTransformer(EMBEDDING_MODEL)  # 1024d for mxbai-embed-large-v1
CHUNK_TOKENS = 350
OVERLAP = 60

def chunk_text(text, size=CHUNK_TOKENS, overlap=OVERLAP):
    words = text.split()
    i = 0
    while i < len(words):
        j = min(len(words), i + size)
        yield " ".join(words[i:j]).strip()
        if j == len(words):
            break
        i = max(i + size - overlap, j)

def pdf_to_chunks(path):
    doc = fitz.open(path)
    for p in range(len(doc)):
        text = doc[p].get_text("text")
        if not text: 
            continue
        for ch in chunk_text(text):
            yield p+1, ch

def upsert(conn, doc_id, source, page, chunk, vec):
    chunk_id = hashlib.md5((doc_id+str(page)+chunk[:200]).encode()).hexdigest()
    with conn.cursor() as cur:
        cur.execute("""
        INSERT INTO documents (doc_id, source, page, chunk_id, content, embedding)
        VALUES (%s,%s,%s,%s,%s,%s)
        ON CONFLICT (chunk_id) DO UPDATE SET content=EXCLUDED.content, embedding=EXCLUDED.embedding;
        """, (doc_id, source, page, chunk_id, chunk, vec.tolist()))
        
    conn.commit()

def connect():
    return psycopg2.connect(
        host=PGHOST, port=PGPORT, dbname=PGDATABASE, user=PGUSER, password=PGPASSWORD
    )

def ingest_folder(folder="data/new"):
    conn = connect()
    for fname in os.listdir(folder):
        if not fname.lower().endswith(".pdf"):
            continue
        fpath = os.path.join(folder, fname)
        doc_id = os.path.splitext(fname)[0]
        for page, chunk in pdf_to_chunks(fpath):
            vec = EMB.encode([chunk])[0]
            upsert(conn, doc_id, fpath, page, chunk, vec)
        # archive to raw after success
        os.makedirs("data/raw", exist_ok=True)
        os.replace(fpath, os.path.join("data/raw", fname))
        print(f"Ingested: {fname}")
    conn.close()

if __name__ == "__main__":
    ingest_folder()
