import os
from pathlib import Path
from pydantic import BaseModel
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

class Settings(BaseModel):
    # App Config
    APP_NAME: str = "Voice RAG - HH Goa Task 2"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() in ("true", "1")
    PORT: int = int(os.getenv("PORT", "8000"))
    
    # STT Settings (ElevenLabs or Sarvam AI)
    STT_PROVIDER: str = os.getenv("STT_PROVIDER", "elevenlabs") # "elevenlabs" or "sarvam"
    ELEVENLABS_API_KEY: str = os.getenv("ELEVENLABS_API_KEY", "")
    SARVAM_API_KEY: str = os.getenv("SARVAM_API_KEY", "")
    
    # LLM Settings (Groq / OpenAI / Fast Fallback)
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "auto")
    
    # RAG Latency Budget Target
    LATENCY_BUDGET_MS: float = 200.0 # Under 200ms target
    
    # Chunking & Retrieval Defaults
    DEFAULT_STRATEGY: str = "recursive" # "recursive", "semantic", "sentence_window", "metadata_hierarchical"
    TOP_K: int = 4
    SIMILARITY_THRESHOLD: float = 0.35
    GROUNDING_THRESHOLD: float = 0.40 # Below this, guardrail triggers refusal / ungrounded alert

settings = Settings()
