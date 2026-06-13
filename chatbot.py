"""
============================================================
University RAG Chatbot — Phase 4: Chatbot Core (Groq Edition)
============================================================
Switched from Google Gemini → Groq (llama-3.3-70b-versatile)
  - 14,400 free requests/day (vs Gemini's tiny free quota)
  - Much faster responses (Groq runs on custom LPU hardware)
  - Same API interface, drop-in replacement

Usage: imported by main.py — do not run directly.
============================================================
"""

import os
from dotenv import load_dotenv
from groq import Groq
from pinecone import Pinecone
from sentence_transformers import SentenceTransformer

load_dotenv()

# ─────────────────────────────────────────────
# 🔧 CONFIGURATION
# ─────────────────────────────────────────────
GROQ_API_KEY     = os.getenv("APP_GROQ_API_KEY")
PINECONE_API_KEY = os.getenv("APP_PINECONE_API_KEY")
PINECONE_INDEX   = os.getenv("APP_PINECONE_INDEX", "uni-chatbot")

EMBEDDING_MODEL  = "all-MiniLM-L6-v2"
GROQ_MODEL       = "llama-3.3-70b-versatile"   # 14,400 req/day free
TOP_K            = 5                             # chunks to retrieve
MIN_SCORE        = 0.30                          # min similarity threshold

# ─────────────────────────────────────────────
# 🚀 Initialise Models (loaded once at startup)
# ─────────────────────────────────────────────
print("⏳ Loading embedding model...")
embed_model = SentenceTransformer(EMBEDDING_MODEL)

print("⏳ Connecting to Pinecone...")
pc    = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index(PINECONE_INDEX)

print("⏳ Connecting to Groq...")
groq_client = Groq(api_key=GROQ_API_KEY)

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
        vector           = query_vec,
        top_k            = TOP_K,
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
def build_messages(question: str, context: str, history: list[dict]) -> list[dict]:
    """
    Builds the messages list for Groq's chat completions API.
    Includes system prompt, retrieved context, history, and question.
    """
    system_prompt = (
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
        "- Never make up fees, dates, or policies.\n\n"
        + (
            f"--- University Documents (Context) ---\n{context}\n---"
            if context
            else "[No relevant documents found in the knowledge base.]"
        )
    )

    messages = [{"role": "system", "content": system_prompt}]

    # Append last 4 turns of history
    if history:
        messages.extend(history[-4:])

    # Append current question
    messages.append({"role": "user", "content": question})

    return messages


# ─────────────────────────────────────────────
# 💬 Main Answer Function
# ─────────────────────────────────────────────
def get_answer(question: str, history: list[dict] = []) -> dict:
    """
    Full RAG pipeline for one question:
      1. Retrieve context from Pinecone
      2. Build messages for Groq
      3. Call Groq API
      4. Return answer + sources

    Args:
        question (str)  — the user's question
        history  (list) — list of {role, content} dicts

    Returns:
        dict with keys:
            answer        (str)
            sources       (list[str])
            context_found (bool)
    """
    if not question.strip():
        return {
            "answer":        "Please ask a question.",
            "sources":       [],
            "context_found": False
        }

    # Step 1: Retrieve context
    context, sources = retrieve_context(question)

    # Step 2: Build messages
    messages = build_messages(question, context, history)

    # Step 3: Call Groq
    try:
        response = groq_client.chat.completions.create(
            model       = GROQ_MODEL,
            messages    = messages,
            max_tokens  = 1024,
            temperature = 0.3,
        )
        answer = response.choices[0].message.content.strip()

    except Exception as e:
        answer = f"Sorry, I encountered an error generating a response: {e}"

    return {
        "answer":        answer,
        "sources":       sources,
        "context_found": bool(context)
    }
