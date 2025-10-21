from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from .rag import answer
from .ingest import ingest_folder
from .settings import ALLOWED_ORIGINS

import os, shutil

app = FastAPI(title="RAG Local API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[ALLOWED_ORIGINS] if ALLOWED_ORIGINS != "*" else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/healthz")
def healthz():
    return {"ok": True}

@app.post("/query")
async def query(payload: dict):
    q = payload.get("question", "").strip()
    result = answer(q)
    return result

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    os.makedirs("data/new", exist_ok=True)
    path = f"data/new/{file.filename}"
    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    ingest_folder("data/new")
    return {"status": "indexed", "file": file.filename}
