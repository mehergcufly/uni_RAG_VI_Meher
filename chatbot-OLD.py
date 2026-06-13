"""
============================================================
University RAG Chatbot — Phase 4: Chatbot Core
============================================================
Handles the RAG logic:
  1. Embed the user question
  2. Retrieve top-5 relevant chunks from Pinecone
  3. Build a prompt with context
  4. Send to Google Gemini and return the answer

Usage: imported by main.py — do not run directly.
============================================================
"""

import os
from dotenv import load_dotenv
import google.generativeai as genai
from pinecone import Pinecone
from sentence_transformers import SentenceTransformer

load_dotenv()

# ─────────────────────────────────────────────
# 🔧 CONFIGURATION
# ─────────────────────────────────────────────
GEMINI_API_KEY   = os.getenv("APP_GEMINI_API_KEY")
PINECONE_API_KEY = os.getenv("APP_PINECONE_API_KEY")
PINECONE_INDEX   = os.getenv("APP_PINECONE_INDEX", "uni-chatbot")

EMBEDDING_MODEL  = "all-MiniLM-L6-v2"
GEMINI_MODEL     = "gemini-2.0-flash"        # free tier
TOP_K            = 5                          # chunks to retrieve
MIN_SCORE        = 0.30                       # min similarity threshold

# ─────────────────────────────────────────────
# 🚀 Initialise Models (loaded once at startup)
# ─────────────────────────────────────────────
print("⏳ Loading embedding model...")
embed_model = SentenceTransformer(EMBEDDING_MODEL)

print("⏳ Connecting to Pinecone...")
pc    = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index(PINECONE_INDEX)

print("⏳ Configuring Gemini...")
genai.configure(api_key=GEMINI_API_KEY)
gemini = genai.GenerativeModel(GEMINI_MODEL)

print("✅ Chatbot core ready!\n")


# ─────────────────────────────────────────────
# 🔍 Retriever
# ─────────────────────────────────────────────
def retrieve_context(question: str) -> tuple[str, list[str]]:
    """
    Embeds the question and retrieves the top-K most
    relevant chunks from Pinecone.

    Returns:
        context  (str)       — joined chunk texts for the prompt
        sources  (list[str]) — unique source file names
    """
    query_vec = embed_model.encode([question]).tolist()[0]

    results = index.query(
        vector       = query_vec,
        top_k        = TOP_K,
        include_metadata = True
    )

    # Filter by minimum similarity score
    matches = [m for m in results.matches if m.score >= MIN_SCORE]

    if not matches:
        return "", []

    context = "\n\n---\n\n".join(
        m.metadata.get("text", "") for m in matches
    )

    sources = list({
        m.metadata.get("source", "unknown") for m in matches
    })

    return context, sources


# ─────────────────────────────────────────────
# 🤖 Prompt Builder
# ─────────────────────────────────────────────
def build_prompt(question: str, context: str, history: list[dict]) -> str:
    """
    Builds the full prompt sent to Gemini.
    Includes system instructions, chat history, retrieved context,
    and the current question.
    """
    system = (
        "You are UniBot, an intelligent and friendly assistant for a Pakistani university.\n"
        "Your job is to answer student and staff questions accurately using ONLY "
        "the provided context from official university documents.\n\n"
        "Rules:\n"
        "- Answer only from the context below.\n"
        "- If the answer is not in the context, say: "
        "'I don't have that information in the university documents. "
        "Please contact the relevant department directly.'\n"
        "- Be concise, polite, and helpful.\n"
        "- You may respond in English or Roman Urdu based on how the user writes.\n"
        "- Never make up fees, dates, or policies.\n"
    )

    # Format recent history (last 4 turns)
    history_text = ""
    if history:
        recent = history[-4:]
        history_text = "\n--- Conversation History ---\n"
        for turn in recent:
            role = "Student" if turn.get("role") == "user" else "UniBot"
            history_text += f"{role}: {turn.get('content', '')}\n"
        history_text += "---\n"

    context_block = (
        f"\n--- University Documents (Context) ---\n{context}\n---\n"
        if context
        else "\n[No relevant documents found in the knowledge base.]\n"
    )

    return (
        f"{system}"
        f"{history_text}"
        f"{context_block}"
        f"\nStudent Question: {question}\n"
        f"UniBot Answer:"
    )


# ─────────────────────────────────────────────
# 💬 Main Answer Function
# ─────────────────────────────────────────────
def get_answer(question: str, history: list[dict] = []) -> dict:
    """
    Full RAG pipeline for one question:
      1. Retrieve context from Pinecone
      2. Build prompt
      3. Send to Gemini
      4. Return answer + sources

    Args:
        question (str)      — the user's question
        history  (list)     — list of {role, content} dicts

    Returns:
        dict with keys:
            answer  (str)       — Gemini's response
            sources (list[str]) — source document names
            context_found (bool)
    """
    if not question.strip():
        return {
            "answer": "Please ask a question.",
            "sources": [],
            "context_found": False
        }

    # Step 1: Retrieve
    context, sources = retrieve_context(question)

    # Step 2: Build prompt
    prompt = build_prompt(question, context, history)

    # Step 3: Generate with Gemini
    try:
        response = gemini.generate_content(prompt)
        answer   = response.text.strip()
    except Exception as e:
        answer = f"Sorry, I encountered an error generating a response: {e}"

    return {
        "answer":        answer,
        "sources":       sources,
        "context_found": bool(context)
    }
