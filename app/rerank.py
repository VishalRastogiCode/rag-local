from typing import List, Dict

def cross_encoder_rerank(query: str, docs: List[Dict], k: int = 6) -> List[Dict]:
    # No-op reranker: keep DB order (nearest by vector), slice top-k.
    # Swap with a real reranker (e.g., BAAI/bge-reranker-base) later.
    return docs[:k]
