// src/App.jsx
// ============================================================
// University RAG Chatbot — Main App
// ============================================================
// Wires together all components and manages global state:
//   - messages[]        chat history shown in UI
//   - apiHistory[]      history sent to backend (role/content)
//   - loading           true while waiting for Gemini
//   - online / vectorCount  backend health indicators
// ============================================================

import { useState, useRef, useEffect, useCallback } from "react";
import { askQuestion, fetchStats, healthCheck } from "./api";

import StatusBar          from "./components/StatusBar";
import MessageBubble      from "./components/MessageBubble";
import TypingIndicator    from "./components/TypingIndicator";
import SuggestedQuestions from "./components/SuggestedQuestions";
import ChatInput          from "./components/ChatInput";

const WELCOME = {
  role: "bot",
  text:
    "Assalam o Alaikum! 👋 I'm UniBot, your university assistant.\n\n" +
    "I can help you with:\n" +
    "• Admissions & requirements\n" +
    "• Fee structure & financial aid\n" +
    "• Courses & academic calendar\n" +
    "• Hostel & campus facilities\n" +
    "• Exam policies & grading\n\n" +
    "What would you like to know?",
  sources:       [],
  context_found: true,
};

export default function App() {
  const [messages,    setMessages]    = useState([WELCOME]);
  const [apiHistory,  setApiHistory]  = useState([]);
  const [input,       setInput]       = useState("");
  const [loading,     setLoading]     = useState(false);
  const [online,      setOnline]      = useState(null);
  const [vectorCount, setVectorCount] = useState(null);

  const bottomRef = useRef(null);
  const inputRef  = useRef(null);

  // ── Scroll to bottom on new messages ─────────────────────
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  // ── Check backend health on mount ────────────────────────
  useEffect(() => {
    (async () => {
      const alive = await healthCheck();
      setOnline(alive);
      if (alive) {
        try {
          const stats = await fetchStats();
          setVectorCount(stats.vector_count ?? null);
        } catch {
          /* stats are optional */
        }
      }
    })();
  }, []);

  // ── Send a message ────────────────────────────────────────
  const sendMessage = useCallback(
    async (question) => {
      if (!question.trim() || loading) return;

      // Add user bubble
      setMessages((prev) => [...prev, { role: "user", text: question }]);
      setInput("");
      setLoading(true);

      const newHistory = [
        ...apiHistory,
        { role: "user", content: question },
      ];

      try {
        const data = await askQuestion(question, newHistory);

        const botMsg = {
          role:          "bot",
          text:          data.answer,
          sources:       data.sources       ?? [],
          context_found: data.context_found ?? true,
        };

        setMessages((prev) => [...prev, botMsg]);
        setApiHistory([
          ...newHistory,
          { role: "assistant", content: data.answer },
        ]);
      } catch (err) {
        const errMsg =
          err?.response?.status === 400
            ? "Please enter a valid question."
            : "Sorry, I couldn't reach the server. Make sure the backend is running.";

        setMessages((prev) => [
          ...prev,
          { role: "bot", text: errMsg, sources: [], context_found: false },
        ]);
      } finally {
        setLoading(false);
        // Re-focus input after response
        setTimeout(() => inputRef.current?.focus(), 50);
      }
    },
    [loading, apiHistory]
  );

  const showSuggestions = messages.length === 1; // only welcome message

  return (
    <div className="min-h-screen w-full flex items-center justify-center p-4
                    bg-[#0b1120] relative overflow-hidden">

      {/* Background glows */}
      <div className="absolute top-1/4 left-1/4 w-96 h-96 rounded-full
                      bg-brand-600/5 blur-3xl pointer-events-none" />
      <div className="absolute bottom-1/4 right-1/4 w-80 h-80 rounded-full
                      bg-violet-600/4 blur-3xl pointer-events-none" />

      {/* Chat window */}
      <div
        className="w-full max-w-2xl flex flex-col rounded-3xl overflow-hidden
                   border border-white/[0.07]
                   bg-white/[0.03] backdrop-blur-xl
                   shadow-2xl shadow-black/60"
        style={{ height: "min(720px, 92vh)" }}
      >
        {/* Header */}
        <StatusBar online={online} vectorCount={vectorCount} />

        {/* Messages */}
        <div className="flex-1 overflow-y-auto px-5 pt-5">
          {messages.map((msg, i) => (
            <MessageBubble key={i} msg={msg} />
          ))}

          {loading && (
            <div className="mb-5">
              <div className="flex items-center gap-2 mb-1.5">
                <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-brand-500
                                to-brand-700 flex items-center justify-center
                                text-sm font-bold text-white">
                  U
                </div>
                <span className="text-xs text-white/30 font-mono tracking-widest uppercase">
                  Searching knowledge base…
                </span>
              </div>
              <TypingIndicator />
            </div>
          )}

          <div ref={bottomRef} />
        </div>

        {/* Suggested questions (first visit only) */}
        {showSuggestions && (
          <SuggestedQuestions onSelect={(q) => sendMessage(q)} />
        )}

        {/* Input */}
        <ChatInput
          ref={inputRef}
          value={input}
          onChange={setInput}
          onSend={sendMessage}
          loading={loading}
        />
      </div>
    </div>
  );
}
