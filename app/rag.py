import re
import psycopg2, numpy as np
from sentence_transformers import SentenceTransformer

from .prompts import SYSTEM_PROMPT, ANSWER_PROMPT
from .guardrails import is_disallowed, redact
from .rerank import cross_encoder_rerank
from .llm import chat
from .settings import (
    PGHOST, PGPORT, PGDATABASE, PGUSER, PGPASSWORD,
    EMBEDDING_MODEL, OPENAI_API_KEY
)

# Load embeddings model once per process
EMB = SentenceTransformer(EMBEDDING_MODEL)

def connect():
    return psycopg2.connect(
        host=PGHOST, port=PGPORT, dbname=PGDATABASE, user=PGUSER, password=PGPASSWORD
    )

def retrieve(q, k=12):
    qv = EMB.encode([q])[0]
    conn = connect()
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT doc_id, source, page, content,
                   1 - (embedding <=> %s::vector) AS score
            FROM documents
            ORDER BY embedding <=> %s::vector
            LIMIT %s;
            """,
            (qv.tolist(), qv.tolist(), k),
        )
        rows = cur.fetchall()
    conn.close()
    return [
        {"doc_id": r[0], "source": r[1], "page": r[2], "content": r[3], "score": float(r[4])}
        for r in rows
    ]

def generate(q, ctxs):
    context = "\n\n".join([f"[{c['doc_id']} p.{c['page']}]\n{c['content']}" for c in ctxs])
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": ANSWER_PROMPT.format(question=q, context=context)},
    ]
    return chat(messages)

def extractive_answer(question, ctxs, max_sentences=3):
    """Local-only fallback: pick relevant sentences from retrieved chunks."""
    q_terms = [w.lower() for w in re.findall(r"\w+", question) if len(w) > 2]
    scored = []
    for c in ctxs:
        sents = re.split(r'(?<=[.!?])\s+', c["content"])
        for s in sents:
            text = s.strip()
            if not text:
                continue
            score = sum(text.lower().count(t) for t in q_terms)
            if re.search(r"\b(must|should|require|review|cycle|risk)\b", text, re.I):
                score += 1.5
            scored.append((score, text, c["doc_id"], c["page"]))
    if not scored:
        return "Not found in the provided documents.", []

    top = sorted(scored, key=lambda x: x[0], reverse=True)[:max_sentences]
    lines = [t[1] for t in top if t[0] > 0] or [top[0][1]]
    citations, seen = [], set()
    for _, _, doc, page in top:
        key = (doc, page)
        if key not in seen:
            seen.add(key)
            citations.append({"doc_id": doc, "page": page})
        if len(citations) >= 3:
            break
    return " ".join(lines), citations

def answer(question):
    if is_disallowed(question):
        return {"answer": "I can’t help with that request.", "citations": [], "confidence": 0.0}

    rq = redact(question)
    raw = retrieve(rq, k=20)
    if not raw:
        return {"answer": "No documents indexed yet. Please upload PDFs.", "citations": [], "confidence": 0.0}

    top = cross_encoder_rerank(rq, raw, k=6)

    # Offline/extractive mode when no LLM key is set
    if not OPENAI_API_KEY:
        ans, cits = extractive_answer(rq, top)
        confidence = float(np.mean([c["score"] for c in top[: min(6, len(top))]]))
        return {"answer": ans, "citations": cits, "confidence": round(confidence, 3)}

    # Normal path with LLM
    out = generate(rq, top)
    citations = [{"doc_id": c["doc_id"], "page": c["page"]} for c in top[:3]]
    confidence = float(np.mean([c["score"] for c in top[: min(6, len(top))]]))
    return {"answer": out, "citations": citations, "confidence": round(confidence, 3)}
