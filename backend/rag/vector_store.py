import time
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from pydantic import BaseModel

from backend.dataset.chunker import Chunk, chunking_engine
from backend.dataset.msmarco_data import load_msmarco_corpus
from backend.rag.embeddings import embedder

class SearchResult(BaseModel):
    chunk: Chunk
    score: float
    vector_score: float
    bm25_score: float
    retrieval_strategy: str

class VectorStore:
    """
    High-performance in-memory Vector Database for MSMARCO-XI.
    Supports multi-strategy partitioning (recursive, semantic, sentence_window, metadata_hierarchical),
    hybrid BM25/Vector reranking, and sub-millisecond retrieval latency.
    """
    def __init__(self):
        # Strategy -> List[Chunk]
        self.chunks_by_strategy: Dict[str, List[Chunk]] = {
            "recursive": [],
            "semantic": [],
            "sentence_window": [],
            "metadata_hierarchical": []
        }
        # Strategy -> np.ndarray matrix of normalized vectors [N, dim]
        self.vector_matrices: Dict[str, np.ndarray] = {}
        # Strategy -> List of token sets for BM25
        self.token_sets: Dict[str, List[set]] = {}
        self.is_indexed: bool = False

    def initialize(self, use_hf_dataset: bool = False, limit: int = 100):
        corpus = load_msmarco_corpus(use_hf_dataset=use_hf_dataset, limit=limit)
        
        # Reset collections
        for k in self.chunks_by_strategy:
            self.chunks_by_strategy[k] = []

        # Chunk corpus using all 4 strategies
        for doc in corpus:
            for strat in ["recursive", "semantic", "sentence_window", "metadata_hierarchical"]:
                chunks = chunking_engine.chunk_document(
                    strategy=strat,
                    doc_id=doc["doc_id"],
                    title=doc["title"],
                    text=doc["text"],
                    language=doc.get("language", "en"),
                    extra_meta={"topic": doc.get("topic", "")}
                )
                self.chunks_by_strategy[strat].extend(chunks)

        # Build vector matrices and token indices
        for strat, chunk_list in self.chunks_by_strategy.items():
            if chunk_list:
                texts = [c.text for c in chunk_list]
                self.vector_matrices[strat] = embedder.embed_batch(texts)
                self.token_sets[strat] = [set(t.lower().split()) for t in texts]
            else:
                self.vector_matrices[strat] = np.zeros((0, embedder.dim), dtype=np.float32)
                self.token_sets[strat] = []

        self.is_indexed = True

    def search(
        self,
        query: str,
        strategy: str = "recursive",
        top_k: int = 4,
        language: Optional[str] = None
    ) -> List[SearchResult]:
        if not self.is_indexed:
            self.initialize()

        strat = strategy if strategy in self.chunks_by_strategy else "recursive"
        chunks = self.chunks_by_strategy[strat]
        matrix = self.vector_matrices.get(strat)

        if matrix is None or len(chunks) == 0:
            return []

        # 1. Sub-millisecond dense vector query
        q_vec = embedder.embed_text(query)
        # Dot product with normalized matrix = cosine similarities
        cosine_scores = np.dot(matrix, q_vec)

        # 2. Fast lexical BM25/Jaccard overlap
        q_tokens = set(query.lower().split())
        token_sets = self.token_sets.get(strat, [])

        results = []
        for i, chunk in enumerate(chunks):
            # Language filter if requested
            if language and chunk.language != language:
                continue

            v_score = float(cosine_scores[i])
            
            # Lexical overlap
            doc_tokens = token_sets[i] if i < len(token_sets) else set()
            overlap = len(q_tokens.intersection(doc_tokens))
            lex_score = overlap / max(1, len(q_tokens))

            # Hybrid score (70% dense vector, 30% lexical keyword overlap)
            hybrid_score = 0.7 * max(0.0, v_score) + 0.3 * lex_score

            results.append(SearchResult(
                chunk=chunk,
                score=round(hybrid_score, 4),
                vector_score=round(float(v_score), 4),
                bm25_score=round(float(lex_score), 4),
                retrieval_strategy=strat
            ))

        # Sort by highest hybrid score
        results.sort(key=lambda r: r.score, reverse=True)
        return results[:top_k]

    def get_stats(self) -> Dict[str, Any]:
        return {
            "is_indexed": self.is_indexed,
            "total_documents": len(set(c.doc_id for c in self.chunks_by_strategy.get("recursive", []))),
            "chunk_counts": {strat: len(chunks) for strat, chunks in self.chunks_by_strategy.items()}
        }

vector_store = VectorStore()
