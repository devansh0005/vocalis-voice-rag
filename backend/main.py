import os
import time
import logging
from typing import Optional, Dict, Any
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from backend.config import settings
from backend.rag.vector_store import vector_store
from backend.rag.stt import stt_engine
from backend.rag.harness import model_harness, RAGResponsePayload
from backend.rag.benchmarking import benchmarker, BenchmarkReport
from backend.dataset.chunker import chunking_engine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VoiceRAG")

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Voice-Enabled RAG System with <200ms Latency on ai4bharat/MSMARCO-XI"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def on_startup():
    logger.info("Initializing in-memory Vector Store on MSMARCO-XI dataset...")
    vector_store.initialize(use_hf_dataset=False)
    logger.info("Vector Store initialized successfully.")

# Request models
class TextQueryRequest(BaseModel):
    query: str
    strategy: str = "recursive" # recursive, semantic, sentence_window, metadata_hierarchical
    language: str = "en"

@app.get("/api/health")
async def health_check():
    stats = vector_store.get_stats()
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "latency_budget_ms": settings.LATENCY_BUDGET_MS,
        "stt_provider": settings.STT_PROVIDER,
        "dataset": "ai4bharat/MSMARCO-XI",
        "strategies_available": list(chunking_engine.strategies.keys()),
        "vector_store_stats": stats
    }

@app.post("/api/rag/query", response_model=RAGResponsePayload)
async def query_text(req: TextQueryRequest):
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
    
    result = await model_harness.run_pipeline(
        query=req.query,
        strategy=req.strategy,
        language=req.language,
        stt_latency_ms=0.0
    )
    return result

@app.post("/api/rag/voice", response_model=RAGResponsePayload)
async def query_voice(
    file: Optional[UploadFile] = File(None),
    provider: Optional[str] = Form(None),
    strategy: str = Form("recursive"),
    language: str = Form("en"),
    client_transcript: Optional[str] = Form(None)
):
    audio_bytes = b""
    filename = "audio.wav"
    if file:
        audio_bytes = await file.read()
        filename = file.filename or "audio.wav"

    # Transcribe via ElevenLabs / Sarvam / WebAudio
    stt_res = await stt_engine.transcribe(
        audio_bytes=audio_bytes,
        provider=provider,
        language=language,
        client_transcript=client_transcript
    )

    # Run RAG Harness with transcribed query
    rag_res = await model_harness.run_pipeline(
        query=stt_res.text,
        strategy=strategy,
        language=stt_res.language,
        stt_latency_ms=stt_res.latency_ms,
        audio_stt_result=stt_res
    )
    return rag_res

@app.get("/api/rag/benchmark", response_model=BenchmarkReport)
async def get_benchmark(
    strategy: str = Query("recursive", enum=["recursive", "semantic", "sentence_window", "metadata_hierarchical"]),
    simulated_stt_ms: float = Query(20.0)
):
    report = await benchmarker.run_benchmark(strategy=strategy, simulated_stt_ms=simulated_stt_ms)
    return report

@app.get("/api/rag/strategies")
async def get_strategies_info():
    return {
        "strategies": [
            {
                "id": "recursive",
                "name": "Recursive Character Splitting",
                "description": "Splits on paragraph and sentence boundaries with dynamic character overlap. Ideal for balanced recall and general domain questions.",
                "chunk_size": 350,
                "overlap": 60
            },
            {
                "id": "semantic",
                "name": "Semantic Boundary Chunking",
                "description": "Computes semantic vector distance shifts between consecutive sentences to identify natural topic transitions.",
                "target_sentences": 3,
                "similarity_threshold": 0.25
            },
            {
                "id": "sentence_window",
                "name": "Sentence-Window Retrieval",
                "description": "Indexes fine-grained single sentences for high-precision retrieval matching, while returning broader surrounding context window to LLM.",
                "window_size": 2
            },
            {
                "id": "metadata_hierarchical",
                "name": "Metadata-Aware Hierarchical Chunking",
                "description": "Enriches chunks with document hierarchy, provenance tags, section paths, and language codes to maximize retrieval context.",
                "max_chars": 400
            }
        ]
    }

# Mount static files if frontend build exists
frontend_dist = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend", "dist")
if os.path.exists(frontend_dist):
    app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.PORT)
