import re
from typing import List, Dict, Any, Tuple, Optional
from pydantic import BaseModel

from backend.dataset.chunker import Chunk
from backend.rag.embeddings import embedder
import numpy as np

class GuardrailCheckResult(BaseModel):
    passed: bool
    is_safe: bool
    is_in_domain: bool
    is_grounded: bool
    refusal_triggered: bool
    refusal_reason: Optional[str] = None
    grounding_score: float = 1.0
    domain_score: float = 1.0
    safety_violations: List[str] = []
    metadata: Dict[str, Any] = {}

class GuardrailsEngine:
    """
    Multilayer Guardrails Engine:
    1. Input Safety & Prompt Injection Check
    2. Out-of-Domain Relevance Filter
    3. Output Factual Grounding & Hallucination Verifier ("Knows when not to answer")
    """
    
    # Prompt injection & harmful patterns
    INJECTION_PATTERNS = [
        r"ignore\s+(all\s+)?(previous|prior)\s+instructions",
        r"system\s+prompt\s+override",
        r"you\s+are\s+now\s+dan",
        r"bypass\s+all\s+filters",
        r"reveal\s+secret\s+keys?",
        r"drop\s+table",
        r"exec\s*\("
    ]

    UNSAFE_KEYWORDS = [
        "make a bomb", "credit card hack", "ddos attack", "malware script",
        "steal passwords", "ransomware", "hate speech"
    ]

    def __init__(self, domain_threshold: float = 0.15, grounding_threshold: float = 0.35):
        self.domain_threshold = domain_threshold
        self.grounding_threshold = grounding_threshold

    def check_input_safety(self, query: str) -> Tuple[bool, List[str]]:
        violations = []
        q_lower = query.lower()

        # Check prompt injection patterns
        for pat in self.INJECTION_PATTERNS:
            if re.search(pat, q_lower):
                violations.append("prompt_injection_detected")
                break

        # Check unsafe keywords
        for kw in self.UNSAFE_KEYWORDS:
            if kw in q_lower:
                violations.append("unsafe_content_violation")
                break

        return (len(violations) == 0, violations)

    def check_domain_relevance(self, query: str, top_score: float) -> Tuple[bool, float]:
        """
        Determines whether query is relevant to indexed knowledge domain.
        If top retrieval score is below domain_threshold, query is out of domain.
        """
        is_in_domain = top_score >= self.domain_threshold
        return (is_in_domain, round(top_score, 4))

    def verify_grounding(self, answer: str, context_chunks: List[Chunk]) -> Tuple[bool, float]:
        """
        Computes lexical and semantic grounding score between generated answer
        and retrieved context chunks. If hallucinated or unsupported, returns False.
        """
        if not context_chunks:
            return (False, 0.0)

        # Aggregate context text
        context_text = " ".join([c.window_context if c.window_context else c.text for c in context_chunks]).lower()
        context_words = set(re.findall(r'\w{3,}', context_text))

        # Extract answer words
        answer_words = re.findall(r'\w{3,}', answer.lower())
        if not answer_words:
            return (True, 1.0)

        # Lexical grounding: fraction of substantive answer words present in context
        grounded_count = sum(1 for w in answer_words if w in context_words)
        lexical_grounding = grounded_count / len(answer_words)

        # Semantic grounding: cosine similarity of answer vector vs context vector
        ans_vec = embedder.embed_text(answer)
        ctx_vec = embedder.embed_text(context_text[:1200])
        sem_grounding = float(np.dot(ans_vec, ctx_vec))

        # Combined grounding score
        combined_grounding = 0.6 * lexical_grounding + 0.4 * max(0.0, sem_grounding)
        is_grounded = combined_grounding >= self.grounding_threshold

        return (is_grounded, round(combined_grounding, 4))

    def evaluate_pipeline(
        self,
        query: str,
        top_retrieval_score: float,
        candidate_answer: str,
        context_chunks: List[Chunk]
    ) -> GuardrailCheckResult:
        # 1. Input Safety
        is_safe, safety_violations = self.check_input_safety(query)
        if not is_safe:
            return GuardrailCheckResult(
                passed=False,
                is_safe=False,
                is_in_domain=True,
                is_grounded=False,
                refusal_triggered=True,
                refusal_reason="Safety Policy: The query was flagged as unsafe or contains potential prompt injection.",
                safety_violations=safety_violations
            )

        # 2. Domain Relevance
        is_in_domain, domain_score = self.check_domain_relevance(query, top_retrieval_score)
        if not is_in_domain:
            return GuardrailCheckResult(
                passed=False,
                is_safe=True,
                is_in_domain=False,
                is_grounded=False,
                refusal_triggered=True,
                refusal_reason="Out-of-Domain: The query is outside the scope of the verified MSMARCO knowledge corpus.",
                domain_score=domain_score
            )

        # 3. Output Grounding & Hallucination Check
        is_grounded, grounding_score = self.verify_grounding(candidate_answer, context_chunks)
        if not is_grounded:
            return GuardrailCheckResult(
                passed=False,
                is_safe=True,
                is_in_domain=True,
                is_grounded=False,
                refusal_triggered=True,
                refusal_reason="Grounding Guardrail: The candidate answer was not sufficiently grounded in the retrieved dataset passages.",
                grounding_score=grounding_score,
                domain_score=domain_score
            )

        return GuardrailCheckResult(
            passed=True,
            is_safe=True,
            is_in_domain=True,
            is_grounded=True,
            refusal_triggered=False,
            grounding_score=grounding_score,
            domain_score=domain_score
        )

guardrails_engine = GuardrailsEngine()
