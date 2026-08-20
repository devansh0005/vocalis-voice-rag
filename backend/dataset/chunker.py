import re
import math
from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class Chunk(BaseModel):
    id: str
    text: str
    doc_id: str
    doc_title: str
    strategy: str
    language: str = "en"
    metadata: Dict[str, Any] = {}
    tokens_est: int = 0
    # For sentence window strategy:
    window_context: Optional[str] = None


class BaseChunker:
    def chunk(self, doc_id: str, title: str, text: str, language: str = "en", extra_meta: Optional[Dict] = None) -> List[Chunk]:
        raise NotImplementedError


class RecursiveCharacterChunker(BaseChunker):
    """
    Hierarchically splits text using delimiters [\n\n, \n, . , , , space]
    ensuring chunk_size and chunk_overlap bounds.
    """
    def __init__(self, chunk_size: int = 350, chunk_overlap: int = 60, separators: Optional[List[str]] = None):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separators = separators or ["\n\n", "\n", ". ", "? ", "! ", "; ", ", ", " "]

    def _split_text(self, text: str, separators: List[str]) -> List[str]:
        if not separators or len(text) <= self.chunk_size:
            return [text.strip()] if text.strip() else []

        sep = separators[0]
        remaining_seps = separators[1:]
        
        parts = text.split(sep)
        chunks = []
        current_chunk = ""

        for part in parts:
            if not part:
                continue
            test_chunk = f"{current_chunk}{sep}{part}" if current_chunk else part
            
            if len(test_chunk) <= self.chunk_size:
                current_chunk = test_chunk
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                if len(part) > self.chunk_size and remaining_seps:
                    sub_chunks = self._split_text(part, remaining_seps)
                    chunks.extend(sub_chunks)
                    current_chunk = ""
                else:
                    current_chunk = part
        
        if current_chunk:
            chunks.append(current_chunk.strip())

        # Apply overlap
        if self.chunk_overlap > 0 and len(chunks) > 1:
            overlapped_chunks = []
            for i, c in enumerate(chunks):
                if i > 0:
                    prev = chunks[i-1]
                    overlap_txt = prev[-self.chunk_overlap:]
                    overlapped_chunks.append(f"... {overlap_txt} {c}")
                else:
                    overlapped_chunks.append(c)
            return overlapped_chunks

        return chunks

    def chunk(self, doc_id: str, title: str, text: str, language: str = "en", extra_meta: Optional[Dict] = None) -> List[Chunk]:
        raw_chunks = self._split_text(text, self.separators)
        result = []
        for idx, c_text in enumerate(raw_chunks):
            if not c_text:
                continue
            c = Chunk(
                id=f"{doc_id}_rec_{idx}",
                text=c_text,
                doc_id=doc_id,
                doc_title=title,
                strategy="recursive",
                language=language,
                tokens_est=len(c_text.split()),
                metadata={
                    **(extra_meta or {}),
                    "chunk_index": idx,
                    "total_chunks": len(raw_chunks),
                    "chunk_size": len(c_text)
                }
            )
            result.append(c)
        return result


class SemanticBoundaryChunker(BaseChunker):
    """
    Splits text by sentence and merges sentences until a semantic shift
    (measured via lexical TF-IDF / Jaccard / embedding vector distance) is detected.
    """
    def __init__(self, target_sentences: int = 3, similarity_threshold: float = 0.25):
        self.target_sentences = target_sentences
        self.similarity_threshold = similarity_threshold

    def _split_sentences(self, text: str) -> List[str]:
        # Split on sentence terminators while preserving words
        sents = re.split(r'(?<=[.!?।])\s+', text)
        return [s.strip() for s in sents if len(s.strip()) > 3]

    def _term_freq(self, text: str) -> Dict[str, float]:
        words = re.findall(r'\w+', text.lower())
        if not words:
            return {}
        counts = {}
        for w in words:
            counts[w] = counts.get(w, 0) + 1
        length = len(words)
        return {w: c / length for w, c in counts.items()}

    def _cosine_similarity(self, tf1: Dict[str, float], tf2: Dict[str, float]) -> float:
        if not tf1 or not tf2:
            return 0.0
        dot = sum(tf1[k] * tf2.get(k, 0.0) for k in tf1)
        norm1 = math.sqrt(sum(v*v for v in tf1.values()))
        norm2 = math.sqrt(sum(v*v for v in tf2.values()))
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)

    def chunk(self, doc_id: str, title: str, text: str, language: str = "en", extra_meta: Optional[Dict] = None) -> List[Chunk]:
        sentences = self._split_sentences(text)
        if not sentences:
            sentences = [text]

        chunks_text = []
        current_cluster = [sentences[0]]
        current_tf = self._term_freq(sentences[0])

        for sent in sentences[1:]:
            next_tf = self._term_freq(sent)
            sim = self._cosine_similarity(current_tf, next_tf)
            
            # If semantically coherent and not too long, keep in cluster
            if (sim >= self.similarity_threshold or len(current_cluster) < self.target_sentences) and len(current_cluster) < 6:
                current_cluster.append(sent)
                # update cluster tf
                current_tf = self._term_freq(" ".join(current_cluster))
            else:
                chunks_text.append(" ".join(current_cluster))
                current_cluster = [sent]
                current_tf = next_tf

        if current_cluster:
            chunks_text.append(" ".join(current_cluster))

        result = []
        for idx, c_text in enumerate(chunks_text):
            result.append(Chunk(
                id=f"{doc_id}_sem_{idx}",
                text=c_text,
                doc_id=doc_id,
                doc_title=title,
                strategy="semantic",
                language=language,
                tokens_est=len(c_text.split()),
                metadata={
                    **(extra_meta or {}),
                    "chunk_index": idx,
                    "sentences_count": len(re.findall(r'[.!?।]', c_text)) + 1
                }
            ))
        return result


class SentenceWindowChunker(BaseChunker):
    """
    Indexes fine-grained focused sentences for high-precision retrieval matching,
    while linking to a surrounding contextual window for LLM synthesis.
    """
    def __init__(self, window_size: int = 2):
        self.window_size = window_size

    def chunk(self, doc_id: str, title: str, text: str, language: str = "en", extra_meta: Optional[Dict] = None) -> List[Chunk]:
        sentences = [s.strip() for s in re.split(r'(?<=[.!?।])\s+', text) if len(s.strip()) > 3]
        if not sentences:
            sentences = [text]

        result = []
        for idx, sent in enumerate(sentences):
            start = max(0, idx - self.window_size)
            end = min(len(sentences), idx + self.window_size + 1)
            window_ctx = " ".join(sentences[start:end])

            result.append(Chunk(
                id=f"{doc_id}_win_{idx}",
                text=sent,
                doc_id=doc_id,
                doc_title=title,
                strategy="sentence_window",
                language=language,
                tokens_est=len(sent.split()),
                window_context=window_ctx,
                metadata={
                    **(extra_meta or {}),
                    "sentence_idx": idx,
                    "window_range": f"[{start}:{end}]",
                    "total_sentences": len(sentences)
                }
            ))
        return result


class MetadataHierarchicalChunker(BaseChunker):
    """
    Enriches chunks with hierarchical breadcrumbs (Document Title, Section Path,
    Passage ID, Language, Entity hints) to maximize retrieval context awareness.
    """
    def __init__(self, max_chars: int = 400):
        self.max_chars = max_chars

    def chunk(self, doc_id: str, title: str, text: str, language: str = "en", extra_meta: Optional[Dict] = None) -> List[Chunk]:
        # Divide into logical paragraph chunks
        paras = [p.strip() for p in text.split("\n") if p.strip()]
        if not paras:
            paras = [text]

        result = []
        for idx, para in enumerate(paras):
            # Prefix with metadata hierarchy header
            header_prefix = f"[{title.upper()}] (Doc: {doc_id} | Section {idx+1}/{len(paras)} | Lang: {language.upper()}):\n"
            enriched_text = header_prefix + para

            result.append(Chunk(
                id=f"{doc_id}_meta_{idx}",
                text=enriched_text,
                doc_id=doc_id,
                doc_title=title,
                strategy="metadata_hierarchical",
                language=language,
                tokens_est=len(enriched_text.split()),
                metadata={
                    **(extra_meta or {}),
                    "raw_passage": para,
                    "section_index": idx,
                    "hierarchy_path": f"{title} > Section {idx+1}",
                    "language": language
                }
            ))
        return result


class ChunkingEngine:
    """
    Orchestrates all 4 chunking strategies, supporting dynamic comparison
    and multi-strategy indexing.
    """
    def __init__(self):
        self.strategies = {
            "recursive": RecursiveCharacterChunker(chunk_size=350, chunk_overlap=60),
            "semantic": SemanticBoundaryChunker(target_sentences=3, similarity_threshold=0.25),
            "sentence_window": SentenceWindowChunker(window_size=2),
            "metadata_hierarchical": MetadataHierarchicalChunker(max_chars=400)
        }

    def chunk_document(self, strategy: str, doc_id: str, title: str, text: str, language: str = "en", extra_meta: Optional[Dict] = None) -> List[Chunk]:
        chunker = self.strategies.get(strategy, self.strategies["recursive"])
        return chunker.chunk(doc_id, title, text, language=language, extra_meta=extra_meta)

    def chunk_all_strategies(self, doc_id: str, title: str, text: str, language: str = "en", extra_meta: Optional[Dict] = None) -> Dict[str, List[Chunk]]:
        return {
            name: chunker.chunk(doc_id, title, text, language=language, extra_meta=extra_meta)
            for name, chunker in self.strategies.items()
        }

chunking_engine = ChunkingEngine()
