"""
============================================================
University RAG Chatbot — Phase 4: FastAPI Backend
============================================================
REST API that wraps the RAG chatbot for the React frontend.

Endpoints:
    GET  /          — health check
    POST /chat      — ask a question, get an answer
    GET  /stats     — Pinecone index stats

Usage:
    uvicorn main:app --reload --port 8000

Swagger UI (interactive docs):
    http://localhost:8000/docs
============================================================
"""

import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from chatbot import get_answer

load_dotenv()

# ─────────────────────────────────────────────
# 🚀 FastAPI App
# ─────────────────────────────────────────────
app = FastAPI(
    title       = "University RAG Chatbot API",
    description = "Pinecone + Gemini powered university assistant",
    version     = "1.0.0"
)

# ─────────────────────────────────────────────
# 🌐 CORS — allow React frontend
# ─────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins  = ["*"],      # In production: set to your domain
    allow_methods  = ["*"],
    allow_headers  = ["*"],
)


# ─────────────────────────────────────────────
# 📦 Request / Response Models
# ─────────────────────────────────────────────
class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length  = 1,
        max_length  = 1000,
        description = "The user's question",
        example     = "What are the admission requirements?"
    )
    history: list[dict] = Field(
        default     = [],
        description = "Previous conversation turns [{role, content}]"
    )


class ChatResponse(BaseModel):
    answer:        str
    sources:       list[str]
    context_found: bool


class HealthResponse(BaseModel):
    status:  str
    version: str
    model:   str


# ─────────────────────────────────────────────
# 📡 Endpoints
# ─────────────────────────────────────────────

@app.get("/", response_model=HealthResponse, tags=["Health"])
def health_check():
    """Returns API status. Use this to confirm the server is running."""
    return {
        "status":  "running",
        "version": "1.0.0",
        "model":   "gemini-1.5-flash"
    }


@app.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(request: ChatRequest):
    """
    Main chat endpoint.

    Send a question (and optional chat history) — get back
    an answer from Gemini grounded in university documents.
    """
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    result = get_answer(
        question = request.question,
        history  = request.history
    )

    return ChatResponse(
        answer        = result["answer"],
        sources       = result["sources"],
        context_found = result["context_found"]
    )


@app.get("/stats", tags=["Info"])
def index_stats():
    """Returns Pinecone index statistics (vector count, dimensions)."""
    try:
        from pinecone import Pinecone
        pc    = Pinecone(api_key=os.getenv("APP_PINECONE_API_KEY"))
        index = pc.Index(os.getenv("APP_PINECONE_INDEX", "uni-chatbot"))
        stats = index.describe_index_stats()
        return {
            "index_name":   os.getenv("APP_PINECONE_INDEX", "uni-chatbot"),
            "vector_count": stats.total_vector_count,
            "dimension":    stats.dimension,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
