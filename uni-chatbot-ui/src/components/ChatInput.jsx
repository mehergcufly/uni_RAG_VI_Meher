// src/components/ChatInput.jsx
// Text area + send button at the bottom of the chat

import { useRef } from "react";

export default function ChatInput({ value, onChange, onSend, loading }) {
  const ref = useRef(null);

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      onSend(value);
    }
  };

  return (
    <div className="px-4 pb-5 pt-3 border-t border-white/[0.06] bg-white/[0.01]">
      <div
        className="flex items-end gap-3 rounded-2xl
                   bg-white/[0.05] border border-white/10
                   px-4 py-3 focus-within:border-brand-500/40
                   transition-colors duration-200"
      >
        <textarea
          ref={ref}
          rows={1}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask about admissions, fees, courses…"
          className="flex-1 bg-transparent border-none outline-none resize-none
                     text-white text-sm leading-relaxed font-body
                     placeholder:text-white/25 max-h-28 overflow-y-auto"
        />

        {/* Send button */}
        <button
          onClick={() => onSend(value)}
          disabled={!value.trim() || loading}
          className="w-9 h-9 rounded-xl flex-shrink-0 flex items-center justify-center
                     bg-gradient-to-br from-brand-500 to-brand-700
                     text-white text-base font-bold
                     shadow-lg shadow-brand-600/30
                     hover:from-brand-400 hover:to-brand-600 hover:scale-105
                     disabled:opacity-30 disabled:cursor-not-allowed disabled:hover:scale-100
                     transition-all duration-150 active:scale-95"
          aria-label="Send"
        >
          ↑
        </button>
      </div>

      <p className="text-center mt-2.5 text-[10px] text-white/15 font-mono tracking-wider">
        Powered by Pinecone Vector DB · Google Gemini · FastAPI
      </p>
    </div>
  );
}
