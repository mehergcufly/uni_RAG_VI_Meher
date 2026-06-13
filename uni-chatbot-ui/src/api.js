/**
 * ============================================================
 * University RAG Chatbot — API Service
 * ============================================================
 * All communication with the FastAPI backend lives here.
 * Change BACKEND_URL to point at your deployed server.
 * ============================================================
 */

import axios from "axios";

// ── Change this to your server URL in production ──────────
// e.g. "https://chatbot.university.edu.pk"
// In development the proxy in package.json forwards to :8000
const BACKEND_URL =
  process.env.REACT_APP_BACKEND_URL || "http://localhost:8000";

const client = axios.create({
  baseURL: BACKEND_URL,
  timeout: 30000,
});

/**
 * Send a question to the chatbot.
 *
 * @param {string}   question - The user's question
 * @param {Array}    history  - [{role, content}] conversation history
 * @returns {Promise<{answer: string, sources: string[], context_found: boolean}>}
 */
export async function askQuestion(question, history = []) {
  const res = await client.post("/chat", { question, history });
  return res.data;
}

/**
 * Fetch Pinecone index statistics.
 * @returns {Promise<{index_name, vector_count, dimension}>}
 */
export async function fetchStats() {
  const res = await client.get("/stats");
  return res.data;
}

/**
 * Health-check the backend.
 * @returns {Promise<boolean>}
 */
export async function healthCheck() {
  try {
    const res = await client.get("/");
    return res.data?.status === "running";
  } catch {
    return false;
  }
}
